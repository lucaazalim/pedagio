"""Base de evidências: tudo o que o Pedágio sabe sobre o sistema sem usar IA.

Lê o repositório git numa revisão fixa (sem checkout, via `git cat-file`), então a mesma
análise pode ser refeita sobre qualquer ponto do passado. Junta três fontes:

- estrutura: módulos Python, funções, complexidade ciclomática, imports (quem depende de quem);
- histórico: churn, co-change (acoplamento lógico), autores e idade do conhecimento;
- texto: comentários de dívida autoadmitida (SATD: TODO, FIXME, XXX, HACK, workaround...).

Cada fato vira uma evidência com um ID estável (ex.: ``CHURN:trac/web/auth.py``). A IA só
pode citar esses IDs, e o verificador confere cada citação depois.
"""

from __future__ import annotations

import ast
import io
import json
import re
import subprocess
import time
import tokenize
import warnings
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from itertools import combinations
from pathlib import Path

# Commits com muitos arquivos (renomeações em massa, troca de licença, port para Python 3)
# não dizem nada sobre quem muda com quem. Mesmo corte usado por Zimmermann et al. (ROSE).
MAX_ARQUIVOS_POR_COMMIT = 30
JANELA_CHURN_DIAS = 3 * 365
JANELA_AUTORES_DIAS = 5 * 365

SATD_RE = re.compile(
    r"\b(TODO|FIXME|XXX|HACK|KLUDGE|workaround|work around|for now|temporar(?:y|ily)|"
    r"backward[s]? compat\w*|deprecated|ugly|dirty)\b",
    re.IGNORECASE,
)
# Commits do Trac que só replicam no trunk uma correção já feita num branch estável.
MERGE_RE = re.compile(r"^\S*dev: merge \[|^Merged? \[", re.IGNORECASE)


def git(repo: Path, *args: str, entrada: bytes | None = None) -> bytes:
    return subprocess.run(
        ["git", "-C", str(repo), *args], input=entrada, capture_output=True, check=True
    ).stdout


def eh_teste(caminho: str) -> bool:
    partes = caminho.split("/")
    return "tests" in partes or partes[-1].startswith("test_") or partes[-1] == "tests.py"


def nome_modulo(caminho: str) -> str:
    sem = caminho[:-3] if caminho.endswith(".py") else caminho
    if sem.endswith("/__init__"):
        sem = sem[: -len("/__init__")]
    return sem.replace("/", ".")


# ---------------------------------------------------------------------------- estrutura


@dataclass
class Funcao:
    nome: str
    inicio: int
    fim: int
    complexidade: int


@dataclass
class Satd:
    linha: int
    texto: str
    marcador: str


@dataclass
class Modulo:
    caminho: str
    loc: int
    docstring: str
    classes: list[str]
    funcoes: list[Funcao]
    imports: list[str]  # caminhos de outros módulos do próprio sistema
    simbolos_importados: dict[str, list[str]]  # caminho -> nomes importados dele
    satd: list[Satd]
    teste: bool
    parse_ok: bool = True

    @property
    def max_cc(self) -> int:
        return max((f.complexidade for f in self.funcoes), default=0)


class _Complexidade(ast.NodeVisitor):
    """Complexidade ciclomática de McCabe: 1 + pontos de decisão."""

    def __init__(self) -> None:
        self.total = 1

    def generic_visit(self, node: ast.AST) -> None:
        if isinstance(node, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.IfExp, ast.Assert)):
            self.total += 1
        elif isinstance(node, ast.ExceptHandler):
            self.total += 1
        elif isinstance(node, ast.BoolOp):
            self.total += len(node.values) - 1
        elif isinstance(node, ast.comprehension):
            self.total += 1 + len(node.ifs)
        elif isinstance(node, ast.match_case):
            self.total += 1
        # funções aninhadas contam para a função de fora, como no radon
        super().generic_visit(node)


def _funcoes(arvore: ast.Module) -> list[Funcao]:
    saida: list[Funcao] = []

    def visitar(no: ast.AST, prefixo: str) -> None:
        for filho in ast.iter_child_nodes(no):
            if isinstance(filho, (ast.FunctionDef, ast.AsyncFunctionDef)):
                c = _Complexidade()
                c.visit(filho)
                saida.append(Funcao(prefixo + filho.name, filho.lineno, filho.end_lineno or filho.lineno, c.total))
            elif isinstance(filho, ast.ClassDef):
                visitar(filho, prefixo + filho.name + ".")

    visitar(arvore, "")
    return saida


def _satd(fonte: str) -> list[Satd]:
    achados: list[Satd] = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(fonte).readline):
            if tok.type == tokenize.COMMENT:
                m = SATD_RE.search(tok.string)
                if m:
                    achados.append(Satd(tok.start[0], tok.string.lstrip("#").strip()[:200], m.group(1).upper()))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        for i, linha in enumerate(fonte.splitlines(), 1):
            if "#" in linha:
                comentario = linha.split("#", 1)[1]
                m = SATD_RE.search(comentario)
                if m:
                    achados.append(Satd(i, comentario.strip()[:200], m.group(1).upper()))
    return achados


def analisar_modulo(caminho: str, fonte: str, modulos_conhecidos: dict[str, str]) -> Modulo:
    linhas = fonte.splitlines()
    loc = sum(1 for l in linhas if l.strip() and not l.strip().startswith("#"))
    satd = _satd(fonte)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            arvore = ast.parse(fonte)
    except SyntaxError:
        return Modulo(caminho, loc, "", [], [], [], {}, satd, eh_teste(caminho), parse_ok=False)

    doc = (ast.get_docstring(arvore) or "").strip().split("\n")[0][:140]
    classes = [n.name for n in arvore.body if isinstance(n, ast.ClassDef)]
    imports: set[str] = set()
    simbolos: dict[str, set[str]] = defaultdict(set)
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            for a in no.names:
                alvo = modulos_conhecidos.get(a.name)
                if alvo:
                    imports.add(alvo)
        elif isinstance(no, ast.ImportFrom):
            base = no.module or ""
            if no.level:
                partes = nome_modulo(caminho).split(".")
                if not caminho.endswith("__init__.py"):
                    partes = partes[:-1]
                partes = partes[: len(partes) - (no.level - 1)] if no.level > 1 else partes
                base = ".".join(partes + ([base] if base else []))
            for a in no.names:
                completo = f"{base}.{a.name}" if base else a.name
                if completo in modulos_conhecidos:  # from trac.ticket import model
                    imports.add(modulos_conhecidos[completo])
                elif base in modulos_conhecidos:
                    alvo = modulos_conhecidos[base]
                    imports.add(alvo)
                    simbolos[alvo].add(a.name)
    imports.discard(caminho)
    return Modulo(
        caminho=caminho,
        loc=loc,
        docstring=doc,
        classes=classes,
        funcoes=_funcoes(arvore),
        imports=sorted(imports),
        simbolos_importados={k: sorted(v) for k, v in simbolos.items()},
        satd=satd,
        teste=eh_teste(caminho),
    )


def ler_arquivos(repo: Path, rev: str, caminhos: list[str]) -> dict[str, str]:
    """Lê vários arquivos de uma revisão numa só chamada (`git cat-file --batch`)."""
    entrada = "".join(f"{rev}:{c}\n" for c in caminhos).encode()
    bruto = git(repo, "cat-file", "--batch", entrada=entrada)
    saida: dict[str, str] = {}
    pos = 0
    for c in caminhos:
        fim_cab = bruto.index(b"\n", pos)
        cab = bruto[pos:fim_cab].split()
        if cab[-1] == b"missing":
            pos = fim_cab + 1
            continue
        tamanho = int(cab[2])
        conteudo = bruto[fim_cab + 1 : fim_cab + 1 + tamanho]
        saida[c] = conteudo.decode("utf-8", errors="replace")
        pos = fim_cab + 1 + tamanho + 1
    return saida


# ---------------------------------------------------------------------------- histórico


@dataclass
class Commit:
    hash: str
    autor: str
    quando: int
    assunto: str
    arquivos: list[str]


def ler_historico(repo: Path, rev: str) -> list[Commit]:
    bruto = git(repo, "log", "--no-merges", "--format=%x1e%H%x1f%an%x1f%at%x1f%s", "--name-only", rev)
    commits: list[Commit] = []
    for bloco in bruto.decode("utf-8", errors="replace").split("\x1e")[1:]:
        cab, _, resto = bloco.partition("\n")
        h, autor, quando, assunto = cab.split("\x1f", 3)
        if MERGE_RE.search(assunto):
            continue
        arquivos = [l for l in resto.splitlines() if l.strip()]
        commits.append(Commit(h, autor, int(quando), assunto, arquivos))
    return commits


# ---------------------------------------------------------------------------- base


@dataclass
class Evidencia:
    id: str
    tipo: str
    arquivo: str
    descricao: str
    valor: float | int | str | None = None
    fonte: str = ""


@dataclass
class Base:
    repo: str
    rev: str
    rev_data: int
    modulos: dict[str, Modulo]
    churn_total: dict[str, int]
    churn_recente: dict[str, int]
    ultimo_toque: dict[str, int]
    autores_recentes: dict[str, dict[str, int]]
    cochange: dict[str, list[tuple[str, int, float]]]  # arquivo -> [(parceiro, suporte, confiança)]
    dependentes: dict[str, list[str]]  # arquivo -> quem importa ele
    testes_de: dict[str, list[str]]  # módulo -> arquivos de teste que o importam
    evidencias: dict[str, Evidencia] = field(default_factory=dict)
    percentis: dict[str, list[float]] = field(default_factory=dict)

    # ------------------------------------------------------------------ consultas
    def codigo(self) -> list[str]:
        return sorted(c for c, m in self.modulos.items() if not m.teste)

    def percentil(self, metrica: str, valor: float) -> float:
        dist = self.percentis[metrica]
        if not dist:
            return 0.0
        from bisect import bisect_right

        return bisect_right(dist, valor) / len(dist)

    def dono(self, arquivo: str) -> tuple[str | None, float, int]:
        autores = self.autores_recentes.get(arquivo, {})
        total = sum(autores.values())
        if not total:
            return None, 0.0, 0
        nome, n = max(autores.items(), key=lambda kv: kv[1])
        return nome, n / total, len(autores)

    def salvar(self, destino: Path) -> None:
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(json.dumps(asdict(self), ensure_ascii=False))

    @staticmethod
    def carregar(origem: Path) -> "Base":
        d = json.loads(origem.read_text())
        modulos = {}
        for k, m in d["modulos"].items():
            m["funcoes"] = [Funcao(**f) for f in m["funcoes"]]
            m["satd"] = [Satd(**s) for s in m["satd"]]
            modulos[k] = Modulo(**m)
        d["modulos"] = modulos
        d["cochange"] = {k: [tuple(x) for x in v] for k, v in d["cochange"].items()}
        d["evidencias"] = {k: Evidencia(**e) for k, e in d["evidencias"].items()}
        return Base(**d)


def construir_base(repo: Path, rev: str, cache: Path | None = None) -> Base:
    repo = repo.resolve()
    rev_hash = git(repo, "rev-parse", rev).decode().strip()
    if cache:
        arq_cache = cache / f"base-{repo.name}-{rev_hash[:12]}.json"
        if arq_cache.exists():
            return Base.carregar(arq_cache)

    t0 = time.time()
    rev_data = int(git(repo, "show", "-s", "--format=%ct", rev_hash).decode().strip())
    arquivos = git(repo, "ls-tree", "-r", "--name-only", rev_hash).decode().splitlines()
    py = [a for a in arquivos if a.endswith(".py") and not a.startswith(("contrib/", "doc/"))]
    conhecidos = {nome_modulo(c): c for c in py}
    fontes = ler_arquivos(repo, rev_hash, py)
    modulos = {c: analisar_modulo(c, fontes[c], conhecidos) for c in py if c in fontes}

    # histórico ------------------------------------------------------------
    commits = ler_historico(repo, rev_hash)
    existentes = set(modulos)
    churn_total: Counter[str] = Counter()
    churn_recente: Counter[str] = Counter()
    ultimo: dict[str, int] = {}
    autores: dict[str, Counter[str]] = defaultdict(Counter)
    pares: Counter[tuple[str, str]] = Counter()
    for c in commits:
        tocados = sorted({a for a in c.arquivos if a in existentes})
        for a in tocados:
            churn_total[a] += 1
            ultimo[a] = max(ultimo.get(a, 0), c.quando)
            if rev_data - c.quando <= JANELA_CHURN_DIAS * 86400:
                churn_recente[a] += 1
            if rev_data - c.quando <= JANELA_AUTORES_DIAS * 86400:
                autores[a][c.autor] += 1
        if 2 <= len(tocados) <= MAX_ARQUIVOS_POR_COMMIT:
            for a, b in combinations(tocados, 2):
                pares[(a, b)] += 1

    cochange: dict[str, list[tuple[str, int, float]]] = defaultdict(list)
    for (a, b), n in pares.items():
        if n < 3:
            continue
        cochange[a].append((b, n, round(n / churn_total[a], 3)))
        cochange[b].append((a, n, round(n / churn_total[b], 3)))
    for k in cochange:
        cochange[k].sort(key=lambda x: (-x[2], -x[1]))

    dependentes: dict[str, list[str]] = defaultdict(list)
    testes_de: dict[str, list[str]] = defaultdict(list)
    for m in modulos.values():
        for alvo in m.imports:
            (testes_de if m.teste else dependentes)[alvo].append(m.caminho)

    base = Base(
        repo=str(repo),
        rev=rev_hash,
        rev_data=rev_data,
        modulos=modulos,
        churn_total=dict(churn_total),
        churn_recente=dict(churn_recente),
        ultimo_toque=ultimo,
        autores_recentes={k: dict(v) for k, v in autores.items()},
        cochange=dict(cochange),
        dependentes={k: sorted(v) for k, v in dependentes.items()},
        testes_de={k: sorted(v) for k, v in testes_de.items()},
    )
    _percentis(base)
    _registrar_evidencias(base)
    if cache:
        base.salvar(arq_cache)
    print(f"[base] {len(modulos)} módulos, {len(commits)} commits, {len(base.evidencias)} evidências em {time.time() - t0:.1f}s")
    return base


def _percentis(base: Base) -> None:
    codigo = base.codigo()
    base.percentis = {
        "churn_recente": sorted(base.churn_recente.get(c, 0) for c in codigo),
        "max_cc": sorted(base.modulos[c].max_cc for c in codigo),
        "loc": sorted(base.modulos[c].loc for c in codigo),
        "fan_in": sorted(len(base.dependentes.get(c, [])) for c in codigo),
        "cochange_fortes": sorted(_n_cochange_fortes(base, c) for c in codigo),
    }


def _n_cochange_fortes(base: Base, arquivo: str) -> int:
    return sum(1 for p, n, conf in base.cochange.get(arquivo, []) if conf >= 0.25 and not eh_teste(p))


def _dias(base: Base, ts: int) -> int:
    return int((base.rev_data - ts) / 86400)


def _registrar_evidencias(base: Base) -> None:
    ev = base.evidencias

    def add(e: Evidencia) -> None:
        ev[e.id] = e

    for c in base.codigo():
        m = base.modulos[c]
        rec, tot = base.churn_recente.get(c, 0), base.churn_total.get(c, 0)
        p = base.percentil("churn_recente", rec)
        add(Evidencia(f"CHURN:{c}", "churn", c,
                      f"{rec} commits nos últimos 3 anos ({tot} no total); mais alterado que {p:.0%} dos módulos",
                      rec, "git log"))
        if m.funcoes:
            for f in sorted(m.funcoes, key=lambda f: -f.complexidade)[:5]:
                if f.complexidade >= 10:
                    add(Evidencia(f"CC:{c}::{f.nome}", "complexidade", c,
                                  f"{f.nome} (linhas {f.inicio}-{f.fim}, {f.fim - f.inicio + 1} linhas) tem complexidade ciclomática {f.complexidade}",
                                  f.complexidade, "ast (McCabe)"))
        dono, frac, n_aut = base.dono(c)
        ultimo = base.ultimo_toque.get(c)
        if dono is not None:
            add(Evidencia(f"AUT:{c}", "conhecimento", c,
                          f"{n_aut} autor(es) nos últimos 5 anos; {dono} fez {frac:.0%} dos commits",
                          round(frac, 2), "git log"))
        elif ultimo is not None:
            add(Evidencia(f"AUT:{c}", "conhecimento", c,
                          f"nenhum commit nos últimos 5 anos; último em {time.strftime('%Y-%m-%d', time.gmtime(ultimo))}",
                          0, "git log"))
        if ultimo is not None:
            add(Evidencia(f"IDADE:{c}", "conhecimento", c,
                          f"última alteração há {_dias(base, ultimo)} dias", _dias(base, ultimo), "git log"))
        testes = base.testes_de.get(c, [])
        add(Evidencia(f"TESTE:{c}", "testes", c,
                      (f"{len(testes)} arquivo(s) de teste importam este módulo: " + ", ".join(testes[:4]))
                      if testes else "nenhum arquivo de teste importa este módulo diretamente",
                      len(testes), "ast (imports dos testes)"))
        deps = base.dependentes.get(c, [])
        add(Evidencia(f"DEP:{c}", "acoplamento estrutural", c,
                      f"importado por {len(deps)} módulo(s) do sistema" + (": " + ", ".join(deps[:5]) if deps else ""),
                      len(deps), "ast (imports)"))
        fortes = [(p, n, conf) for p, n, conf in base.cochange.get(c, []) if not eh_teste(p)][:6]
        for p, n, conf in fortes:
            if conf >= 0.2:
                a, b = sorted((c, p))
                add(Evidencia(f"COCH:{a}<->{b}", "acoplamento de mudança", c,
                              f"{a} e {b} mudaram juntos em {n} commits", n, "git log (co-change)"))
        for s in m.satd:
            add(Evidencia(f"SATD:{c}:{s.linha}", "dívida autoadmitida", c,
                          f"comentário {s.marcador} na linha {s.linha}: \"{s.texto}\"", s.marcador, "comentário no código"))
        if m.loc >= 1000:
            add(Evidencia(f"TAM:{c}", "tamanho", c, f"{m.loc} linhas de código (sem comentários e linhas em branco)",
                          m.loc, "contagem de linhas"))


def idade_satd(base: Base, arquivo: str, linha: int) -> tuple[int | None, str | None, str | None]:
    """Quando o comentário SATD entrou (git blame). Calculado sob demanda: blame é caro."""
    try:
        bruto = git(Path(base.repo), "blame", "--porcelain", "-L", f"{linha},{linha}", base.rev, "--", arquivo)
    except subprocess.CalledProcessError:
        return None, None, None
    texto = bruto.decode("utf-8", errors="replace")
    h = texto.split()[0]
    autor = re.search(r"^author (.+)$", texto, re.M)
    quando = re.search(r"^author-time (\d+)$", texto, re.M)
    if not quando:
        return None, None, h
    return _dias(base, int(quando.group(1))), autor.group(1) if autor else None, h


def mapa_de_modulos(base: Base, max_nomes: int = 18) -> str:
    """Resumo compacto de cada módulo de código, para a IA localizar onde mexer."""
    linhas = []
    for c in base.codigo():
        m = base.modulos[c]
        if c.endswith("__init__.py") and m.loc < 20:
            continue
        nomes = m.classes + [f.nome for f in m.funcoes if "." not in f.nome and not f.nome.startswith("_")]
        if len(nomes) > max_nomes:
            nomes = nomes[:max_nomes] + ["…"]
        doc = f" — {m.docstring}" if m.docstring else ""
        linhas.append(f"{c} ({m.loc} loc){doc} :: {', '.join(nomes)}")
    return "\n".join(linhas)


def trecho(base: Base, arquivo: str, inicio: int, fim: int, fonte: str | None = None) -> str:
    if fonte is None:
        fonte = ler_arquivos(Path(base.repo), base.rev, [arquivo]).get(arquivo, "")
    linhas = fonte.splitlines()
    inicio, fim = max(1, inicio), min(len(linhas), fim)
    largura = len(str(fim))
    return "\n".join(f"{i:>{largura}}| {linhas[i - 1]}" for i in range(inicio, fim + 1))
