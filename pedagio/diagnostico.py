"""Etapa 4: a IA lê o dossiê da rota e diz quais dívidas vão cobrar juros nesta mudança.

O dossiê tem só fatos que a etapa sem IA levantou, cada um com um ID, e trechos de código
com número de linha. A IA precisa citar esses IDs e copiar as linhas em que se apoia; o
verificador confere tudo depois. A IA também precisa dizer quais sinais *não* são dívida:
um TODO pode ser só trabalho pendente, e um arquivo complexo que ninguém vai tocar não cobra
juros desta mudança.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from .evidencias import Base, idade_satd, ler_arquivos, trecho
from .ia import IA
from .localizar import Localizacao
from .rota import Rota, faixa

TIPOS = Literal["Requisitos", "Arquitetura", "Implementação", "Testes", "Documentação", "Implantação", "Social/Conhecimento"]


class Citacao(BaseModel):
    arquivo: str
    linha: int
    texto: str = Field(description="Cópia exata (sem o número) de uma linha mostrada no dossiê")


class Filtro(BaseModel):
    condicao_tecnica_concreta: bool
    torna_mudanca_mais_cara_ou_arriscada: bool
    existe_alternativa_melhor: bool
    pensar_como_divida_ajuda_a_decidir: bool


class ItemDivida(BaseModel):
    titulo: str
    arquivo: str
    tipo: TIPOS
    condicao: str = Field(description="A condição técnica concreta, em uma ou duas frases")
    frase_juros: str = Field(description="'Isso é uma dívida porque, quando precisamos ___, somos obrigados a gastar esforço adicional com ___.'")
    evidencias: list[str] = Field(description="IDs de evidência do dossiê que sustentam o item")
    citacoes: list[Citacao] = Field(description="De 1 a 3 linhas de código do dossiê que mostram a condição")
    filtro: Filtro
    juros_nesta_mudanca: Literal["baixo", "médio", "alto"]
    estrategia: Literal["Eliminar", "Reduzir", "Mitigar", "Aceitar", "Postergar"]
    momento: Literal[
        "refatoração preparatória (antes da mudança)",
        "oportunística (durante a mudança)",
        "registrar e tratar depois",
        "não tratar agora",
    ]
    acao_recomendada: str
    como_verificar: str = Field(description="Como uma pessoa confirma ou derruba este diagnóstico")
    confianca: Literal["alta", "média", "baixa"]


class SinalDescartado(BaseModel):
    evidencia: str
    motivo: str


class TesteCaracterizacao(BaseModel):
    arquivo_alvo: str
    comportamento_a_fixar: str
    motivo: str


class Pergunta(BaseModel):
    pergunta: str
    para_quem: str = Field(description="Pessoa ou papel, segundo as evidências de autoria")
    evidencia: str


class Diagnostico(BaseModel):
    leitura_geral: str = Field(description="Três a cinco frases: o que esta mudança vai encontrar no caminho")
    itens: list[ItemDivida] = Field(description="De 1 a 6 itens de dívida técnica, do maior para o menor juro nesta mudança")
    descartados: list[SinalDescartado] = Field(description="Sinais do dossiê que você avaliou e que NÃO são dívida relevante aqui")
    testes_de_caracterizacao: list[TesteCaracterizacao] = Field(description="Até 4 testes para fixar o comportamento atual antes de mexer")
    perguntas_para_quem_conhece: list[Pergunta] = Field(description="Até 4 perguntas que o código não responde")
    riscos_da_mudanca: list[str]


SISTEMA = """Você é um engenheiro de software experiente em manutenção de sistemas legados e em
gestão de dívida técnica. Alguém vai fazer a mudança descrita no pedido. A ferramenta já
traçou a rota dessa mudança pelo código (os arquivos que provavelmente serão tocados ou
afetados) e montou um dossiê de evidências objetivas sobre cada arquivo.

Sua tarefa é dizer quais dívidas técnicas vão cobrar juros NESTA mudança: que condição
técnica vai tornar este trabalho específico mais caro, lento ou arriscado, e o que fazer.

Conceitos que você deve aplicar:
- Dívida técnica é uma condição técnica que compromete a capacidade de evolução. Não é bug,
  não é trabalho pendente e não é qualquer code smell. Juros são o esforço adicional para
  entender, modificar ou evoluir o sistema enquanto a dívida permanece.
- Passe cada item pelo filtro: existe uma condição técnica concreta? Ela torna alguma mudança
  futura mais difícil, cara ou arriscada? Existe alternativa tecnicamente melhor? Pensar nisso
  como dívida ajuda a decidir? Itens que não passam vão para "descartados".
- Tipos: Requisitos, Arquitetura, Implementação, Testes, Documentação, Implantação,
  Social/Conhecimento.
- Estratégias: Eliminar, Reduzir, Mitigar, Aceitar, Postergar. Momento: refatoração
  preparatória antes da mudança, oportunística durante, registrar e tratar depois, ou não
  tratar agora. Seja proporcional: não proponha reescrever o sistema para atender um ticket.
- Uma métrica é uma lente, não um diagnóstico. Complexidade alta num trecho que esta mudança
  não toca não cobra juros agora.

Regras de evidência (obrigatórias):
- Em "evidencias", use apenas IDs que aparecem no dossiê, copiados exatamente.
- Em "citacoes", copie exatamente linhas de código mostradas no dossiê, com o arquivo e o
  número da linha que aparece antes do "|". Não cite linhas que não estão no dossiê.
- Um mesmo ID de evidência não pode sustentar um item e, ao mesmo tempo, estar em "descartados".
- Se uma conclusão depende de algo que o dossiê não mostra, diga isso e baixe a confiança.
- Escreva em português do Brasil, de forma direta."""


def _trechos_de_codigo(base: Base, rota: Rota, fontes: dict[str, str], orcamento: int = 900) -> list[str]:
    blocos: list[str] = []
    usadas = 0
    for t in rota.trechos:
        if t.papel != "ponto de mudança" or not t.simbolos:
            continue
        m = base.modulos[t.arquivo]
        for s in t.simbolos:
            alvo = [f for f in m.funcoes if f.nome == s]
            if not alvo:  # classe inteira: mostra só os métodos mais complexos dela
                alvo = sorted((f for f in m.funcoes if f.nome.startswith(s.split(".")[0] + ".")),
                              key=lambda f: -f.complexidade)[:3]
            for f in alvo:
                fim = min(f.fim, f.inicio + 119)
                if usadas + (fim - f.inicio + 1) > orcamento:
                    break
                usadas += fim - f.inicio + 1
                corte = "" if fim == f.fim else f" (cortado: a função vai até a linha {f.fim})"
                blocos.append(f"### {t.arquivo} :: {f.nome} (complexidade {f.complexidade}){corte}\n"
                              + trecho(base, t.arquivo, f.inicio, fim, fontes[t.arquivo]))
    return blocos


def _cabecalho_imports(fonte: str) -> tuple[int, int] | None:
    linhas = fonte.splitlines()
    nums = [i for i, l in enumerate(linhas, 1) if l.startswith(("import ", "from ")) or l.startswith("    from ") and i < 120]
    if not nums:
        return None
    return nums[0], min(nums[-1], nums[0] + 40)


def _linha_definicao(fonte: str, nome: str) -> int | None:
    for i, l in enumerate(fonte.splitlines(), 1):
        if l.lstrip().startswith((f"{nome} =", f"{nome}=", f"def {nome}(", f"class {nome}")) or f"import {nome}" in l or f" as {nome}" in l:
            return i
    return None


def montar_dossie(base: Base, pedido: str, loc: Localizacao, rota: Rota) -> tuple[str, dict]:
    fontes = ler_arquivos(Path(base.repo), base.rev, [t.arquivo for t in rota.trechos])
    satd_extra: dict[str, dict] = {}
    partes = [f"<pedido_de_mudanca>\n{pedido.strip()}\n</pedido_de_mudanca>",
              f"<leitura_da_etapa_1>\nResumo: {loc.resumo_do_pedido}\nTipo de manutenção: {loc.tipo_de_manutencao}\n"
              f"Incertezas: {'; '.join(loc.incertezas) or 'nenhuma'}\n</leitura_da_etapa_1>"]
    for t in rota.trechos:
        linhas = [f"## {t.arquivo}", f"papel na rota: {t.papel} ({t.motivo})"]
        if t.simbolos:
            rotulo = "nomes usados pela mudança" if t.papel == "dependência usada" else "símbolos que serão tocados"
            linhas.append(f"{rotulo}: {', '.join(t.simbolos)}")
        ind = ", ".join(f"{k}={v}" for k, v in t.indicadores.items())
        linhas.append(f"tarifa: {t.nota}/100 ({faixa(t.nota)}); indicadores 0-1: {ind}; quadrante: {t.quadrante}")
        linhas.append("evidências:")
        for eid in t.evidencias:
            ev = base.evidencias[eid]
            linhas.append(f"- [{eid}] {ev.descricao}")
        m = base.modulos[t.arquivo]
        for s in m.satd[:6]:
            dias, autor, h = idade_satd(base, t.arquivo, s.linha)
            satd_extra[f"SATD:{t.arquivo}:{s.linha}"] = {"dias": dias, "autor": autor, "commit": h}
            idade = f"escrito há {dias} dias por {autor}" if dias is not None else "idade desconhecida"
            linhas.append(f"contexto de SATD:{t.arquivo}:{s.linha} ({idade}):")
            linhas.append(trecho(base, t.arquivo, s.linha - 3, s.linha + 3, fontes[t.arquivo]))
        if t.papel == "ponto de mudança":
            cab = _cabecalho_imports(fontes[t.arquivo])
            if cab:
                linhas.append("imports do módulo:")
                linhas.append(trecho(base, t.arquivo, cab[0], cab[1], fontes[t.arquivo]))
        if t.papel == "dependência usada":
            for f in base.modulos[t.arquivo].funcoes:
                if f.nome in t.simbolos:
                    linhas.append(f"definição de {f.nome}:")
                    linhas.append(trecho(base, t.arquivo, f.inicio, min(f.fim, f.inicio + 40), fontes[t.arquivo]))
            for alvo in t.simbolos:
                if not any(f.nome == alvo for f in base.modulos[t.arquivo].funcoes):
                    n = _linha_definicao(fontes[t.arquivo], alvo)
                    if n:
                        linhas.append(f"onde {alvo} é definido:")
                        linhas.append(trecho(base, t.arquivo, max(1, n - 6), n + 6, fontes[t.arquivo]))
        partes.append("\n".join(linhas))
    codigo = _trechos_de_codigo(base, rota, fontes)
    if codigo:
        partes.append("<codigo_dos_pontos_de_mudanca>\n" + "\n\n".join(codigo) + "\n</codigo_dos_pontos_de_mudanca>")
    return "\n\n".join(partes), satd_extra


def diagnosticar(ia: IA, base: Base, pedido: str, loc: Localizacao, rota: Rota) -> tuple[Diagnostico, str, dict]:
    dossie, satd_extra = montar_dossie(base, pedido, loc, rota)
    diag = ia.perguntar("diagnosticar", SISTEMA, dossie, Diagnostico)
    return diag, dossie, satd_extra
