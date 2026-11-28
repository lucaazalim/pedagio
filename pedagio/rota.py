"""Etapas 2 e 3: a rota da mudança e a tarifa de cada trecho. Nenhuma IA aqui.

Rota (análise de impacto): parte dos pontos de mudança que a IA apontou e acrescenta
- vizinhos históricos: arquivos que costumam mudar junto (co-change, acoplamento lógico);
- dependentes estruturais: módulos que importam exatamente os símbolos que serão tocados.
O resultado é um *candidate impact set*: uma estimativa, não uma prova de propagação.

Tarifa: para cada arquivo da rota, seis indicadores normalizados (0 a 1) e uma nota de 0 a
100. Os pesos estão explícitos em PESOS e podem ser mudados: a nota é uma lente para
organizar a atenção, não uma medida exata da dívida.
"""

from __future__ import annotations

import ast
import warnings
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .evidencias import Base, eh_teste, ler_arquivos, nome_modulo
from .localizar import Localizacao

PESOS = {
    "exposicao": 0.25,      # probabilidade de juros: quanto o arquivo muda (churn recente)
    "complexidade": 0.20,   # complexidade ciclomática dos trechos que serão tocados
    "testes": 0.20,         # falta de testes que exercitem o módulo
    "conhecimento": 0.15,   # conhecimento concentrado em uma pessoa ou parado há anos
    "satd": 0.10,           # dívida que a própria equipe admitiu em comentários
    "acoplamento": 0.10,    # quantos outros arquivos costumam mudar junto (shotgun surgery)
}
PESO_PAPEL = {"ponto de mudança": 1.0, "provável impacto": 0.6, "dependência usada": 0.5, "vizinho histórico": 0.4, "dependente": 0.4}
MAX_ROTA = 14


@dataclass
class Trecho:
    arquivo: str
    papel: str
    motivo: str
    evidencias_motivo: list[str]
    simbolos: list[str] = field(default_factory=list)
    indicadores: dict[str, float] = field(default_factory=dict)
    nota: float = 0.0
    quadrante: str = ""
    evidencias: list[str] = field(default_factory=list)


@dataclass
class Rota:
    trechos: list[Trecho]
    descartados_pela_validacao: list[dict]

    def por_arquivo(self) -> dict[str, Trecho]:
        return {t.arquivo: t for t in self.trechos}

    def pedagio_total(self) -> float:
        return round(sum(t.nota * PESO_PAPEL[t.papel] for t in self.trechos), 1)

    def to_dict(self) -> dict:
        return {"trechos": [asdict(t) for t in self.trechos], "descartados_pela_validacao": self.descartados_pela_validacao,
                "pedagio_total": self.pedagio_total(), "pesos": PESOS}


def _simbolo_base(s: str) -> str:
    return s.split(".")[0].split("(")[0].strip()


def _dependencias_usadas(base: Base, arquivo: str, fonte: str, simbolos: list[str]) -> dict[str, list[str]]:
    """Módulos internos cujos nomes importados aparecem no corpo dos símbolos que serão tocados."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        try:
            arvore = ast.parse(fonte)
        except SyntaxError:
            return {}
    conhecidos = {nome_modulo(c): c for c in base.modulos}
    origem: dict[str, str] = {}  # nome local -> arquivo de onde veio
    for no in arvore.body:
        if isinstance(no, ast.ImportFrom) and no.module and not no.level:
            alvo = conhecidos.get(no.module)
            if alvo and not eh_teste(alvo):
                for a in no.names:
                    origem[a.asname or a.name] = alvo
        elif isinstance(no, ast.Try):  # try: from x import y / except ImportError: ...
            for sub in ast.walk(no):
                if isinstance(sub, ast.ImportFrom) and sub.module and conhecidos.get(sub.module):
                    for a in sub.names:
                        origem[a.asname or a.name] = conhecidos[sub.module]
    alvos = {_simbolo_base(s) for s in simbolos} | set(simbolos)
    usados: dict[str, set[str]] = {}

    def visitar(no: ast.AST, prefixo: str) -> None:
        for filho in ast.iter_child_nodes(no):
            if isinstance(filho, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                nome = prefixo + filho.name
                if nome in alvos or filho.name in alvos:
                    for sub in ast.walk(filho):
                        if isinstance(sub, ast.Name) and sub.id in origem and origem[sub.id] != arquivo:
                            usados.setdefault(origem[sub.id], set()).add(sub.id)
                elif isinstance(filho, ast.ClassDef):
                    visitar(filho, nome + ".")

    visitar(arvore, "")
    return {k: sorted(v) for k, v in usados.items()}


def tracar_rota(base: Base, loc: Localizacao) -> Rota:
    trechos: list[Trecho] = []
    descartados: list[dict] = []
    vistos: set[str] = set()

    for cand in loc.candidatos:
        if cand.arquivo not in base.modulos:
            descartados.append({"arquivo": cand.arquivo, "motivo": "arquivo não existe nesta revisão (alucinação)"})
            continue
        if eh_teste(cand.arquivo):
            descartados.append({"arquivo": cand.arquivo, "motivo": "arquivo de teste (tratado à parte)"})
            continue
        if cand.arquivo in vistos:
            continue
        m = base.modulos[cand.arquivo]
        conhecidos = set(m.classes) | {f.nome for f in m.funcoes} | {f.nome.split(".")[0] for f in m.funcoes}
        validos = [s for s in cand.simbolos if s in conhecidos or _simbolo_base(s) in conhecidos]
        for s in cand.simbolos:
            if s not in validos:
                descartados.append({"arquivo": cand.arquivo, "motivo": f"símbolo '{s}' não existe no arquivo"})
        vistos.add(cand.arquivo)
        trechos.append(Trecho(cand.arquivo, cand.papel, f"apontado pela IA: {cand.justificativa}", [], validos))

    sementes = [t for t in trechos if t.papel == "ponto de mudança"] or trechos[:1]
    extras: list[Trecho] = []
    fontes = ler_arquivos(Path(base.repo), base.rev, [t.arquivo for t in sementes])
    for t in sementes:
        usos = _dependencias_usadas(base, t.arquivo, fontes.get(t.arquivo, ""), t.simbolos)
        for dep, nomes in sorted(usos.items(), key=lambda kv: -len(kv[1]))[:3]:
            if dep in vistos:
                continue
            extras.append(Trecho(dep, "dependência usada",
                                 f"o código que será tocado em {t.arquivo} usa {', '.join(nomes)}, que vem daqui",
                                 [f"DEP:{dep}"], nomes))
            vistos.add(dep)
        for parceiro, n, conf in base.cochange.get(t.arquivo, []):
            if len([e for e in extras if e.papel == "vizinho histórico" and t.arquivo in e.motivo]) >= 3:
                break
            if conf < 0.25 or eh_teste(parceiro) or parceiro in vistos or parceiro not in base.modulos:
                continue
            a, b = sorted((t.arquivo, parceiro))
            extras.append(Trecho(parceiro, "vizinho histórico",
                                 f"mudou junto com {t.arquivo} em {n} commits ({conf:.0%} das mudanças de {t.arquivo})",
                                 [f"COCH:{a}<->{b}"]))
            vistos.add(parceiro)
        alvos = {_simbolo_base(s) for s in t.simbolos}
        deps = []
        for d in base.dependentes.get(t.arquivo, []):
            usados = set(base.modulos[d].simbolos_importados.get(t.arquivo, []))
            comuns = sorted(usados & alvos)
            if comuns and d not in vistos:
                deps.append((base.churn_recente.get(d, 0), d, comuns))
        for _, d, comuns in sorted(deps, reverse=True)[:3]:
            extras.append(Trecho(d, "dependente", f"importa {', '.join(comuns)} de {t.arquivo}", [f"DEP:{t.arquivo}"]))
            vistos.add(d)

    trechos = (trechos + extras)[:MAX_ROTA]
    for t in trechos:
        _tarifar(base, t)
    return Rota(trechos, descartados)


def _tarifar(base: Base, t: Trecho) -> None:
    m = base.modulos[t.arquivo]
    c = t.arquivo
    exposicao = base.percentil("churn_recente", base.churn_recente.get(c, 0))
    ccs = [f.complexidade for f in m.funcoes
           if any(f.nome == s or f.nome.startswith(_simbolo_base(s) + ".") or f.nome == _simbolo_base(s) for s in t.simbolos)]
    cc = max(ccs) if ccs else m.max_cc
    complexidade = base.percentil("max_cc", cc)
    n_testes = len(base.testes_de.get(c, []))
    testes = 1.0 if n_testes == 0 else 0.5 if n_testes == 1 else 0.0
    dono, frac, n_aut = base.dono(c)
    if dono is None:
        conhecimento = 1.0  # ninguém mexe há 5 anos: conhecimento vaporizado
    elif n_aut == 1:
        conhecimento = 0.9
    else:
        conhecimento = max(0.0, (frac - 0.5) / 0.5) * 0.8
    satd = min(1.0, len(m.satd) / 3)
    acoplamento = base.percentil("cochange_fortes", sum(1 for p, n, conf in base.cochange.get(c, []) if conf >= 0.25 and not eh_teste(p)))
    t.indicadores = {k: round(v, 2) for k, v in {
        "exposicao": exposicao, "complexidade": complexidade, "testes": testes,
        "conhecimento": conhecimento, "satd": satd, "acoplamento": acoplamento}.items()}
    t.nota = round(100 * sum(PESOS[k] * v for k, v in t.indicadores.items()), 1)

    # Matriz Exposição × Impacto (página 4.8 da disciplina)
    impacto = (complexidade + testes + conhecimento + satd) / 4
    alto_exp, alto_imp = exposicao >= 0.6, impacto >= 0.45
    t.quadrante = (
        "Forte candidato à ação" if alto_exp and alto_imp else
        "Reduzir oportunisticamente" if alto_exp else
        "Analisar contexto" if alto_imp else
        "Observar"
    )
    t.indicadores["impacto"] = round(impacto, 2)
    t.evidencias = sorted(e for e, ev in base.evidencias.items() if ev.arquivo == c)


def faixa(nota: float) -> str:
    return "muito alta" if nota >= 65 else "alta" if nota >= 50 else "moderada" if nota >= 35 else "baixa"
