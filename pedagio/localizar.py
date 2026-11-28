"""Etapa 1: onde este pedido de mudança vai mexer? (feature location)

A IA lê o pedido em linguagem natural e o mapa de módulos do sistema e aponta os pontos de
mudança. Um baseline sem IA (BM25 sobre caminho, docstring e nomes) serve de comparação na
avaliação.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Literal

from pydantic import BaseModel, Field

from .evidencias import Base, mapa_de_modulos
from .ia import IA


class Candidato(BaseModel):
    arquivo: str = Field(description="Caminho exatamente como aparece no mapa de módulos")
    papel: Literal["ponto de mudança", "provável impacto"]
    simbolos: list[str] = Field(description="Classes ou funções do mapa que provavelmente serão tocadas")
    justificativa: str = Field(description="Por que este arquivo, em uma ou duas frases")
    confianca: Literal["alta", "média", "baixa"]


class Localizacao(BaseModel):
    resumo_do_pedido: str = Field(description="O pedido reescrito em uma frase, em português")
    tipo_de_manutencao: Literal["corretiva", "adaptativa", "aditiva", "perfectiva", "preventiva"]
    candidatos: list[Candidato] = Field(description="De 1 a 6 arquivos, do mais para o menos provável")
    incertezas: list[str] = Field(description="O que não dá para saber só pelo mapa")


SISTEMA = """Você apoia a análise de impacto de mudanças em um sistema legado.
Recebe um pedido de mudança (um ticket) e um mapa dos módulos Python do sistema: caminho,
linhas de código, primeira linha da docstring e nomes públicos (classes e funções).

Sua tarefa é a localização de funcionalidade (feature location): apontar os arquivos que um
desenvolvedor teria de abrir e alterar para atender o pedido.

Regras:
- Use apenas caminhos que existem no mapa, copiados exatamente. Nunca invente arquivos.
- "ponto de mudança" é onde a alteração quase certamente acontece; "provável impacto" é um
  arquivo que talvez precise acompanhar a mudança.
- Prefira poucos arquivos bem justificados (no máximo 6). Ordene do mais para o menos provável.
- Em simbolos, cite só nomes que aparecem no mapa para aquele arquivo.
- Ignore arquivos de teste: a ferramenta trata testes em outra etapa.
- Se o pedido for vago, diga isso em incertezas em vez de chutar com confiança alta.
- Escreva em português do Brasil."""


def localizar_com_ia(ia: IA, base: Base, pedido: str) -> Localizacao:
    usuario = (
        f"<mapa_de_modulos>\n{mapa_de_modulos(base)}\n</mapa_de_modulos>\n\n"
        f"<pedido_de_mudanca>\n{pedido.strip()}\n</pedido_de_mudanca>"
    )
    loc = ia.perguntar("localizar", SISTEMA, usuario, Localizacao)
    return loc


# ---------------------------------------------------------------------------- baseline sem IA

_PALAVRA = re.compile(r"[A-Za-z][a-z]+|[A-Z]+(?![a-z])|\d+")
_PARADAS = set(
    "the a an to of in on for and or is it be with by as at this that from not are was when if "
    "py trac self get set none true false".split()
)


def _tokens(texto: str) -> list[str]:
    return [t.lower() for t in _PALAVRA.findall(texto.replace("_", " ")) if t.lower() not in _PARADAS and len(t) > 2]


def localizar_bm25(base: Base, pedido: str, k: int = 6, k1: float = 1.2, b: float = 0.75) -> list[str]:
    docs: dict[str, list[str]] = {}
    for c in base.codigo():
        m = base.modulos[c]
        texto = " ".join([c.replace("/", " ") * 2, m.docstring, " ".join(m.classes), " ".join(f.nome for f in m.funcoes)])
        docs[c] = _tokens(texto)
    n = len(docs)
    media = sum(len(d) for d in docs.values()) / n
    df: Counter[str] = Counter()
    for d in docs.values():
        df.update(set(d))
    consulta = _tokens(pedido)
    notas = {}
    for c, d in docs.items():
        tf = Counter(d)
        s = 0.0
        for t in consulta:
            if t not in tf:
                continue
            idf = math.log(1 + (n - df[t] + 0.5) / (df[t] + 0.5))
            s += idf * tf[t] * (k1 + 1) / (tf[t] + k1 * (1 - b + b * len(d) / media))
        notas[c] = s
    return [c for c, s in sorted(notas.items(), key=lambda kv: -kv[1])[:k] if s > 0]
