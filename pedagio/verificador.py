"""Etapa 5: auditoria das respostas da IA. Nenhuma IA aqui.

Confere cada afirmação contra a base de evidências e o código real da revisão analisada:
- todo ID de evidência citado existe e pertence a um arquivo da rota?
- toda linha de código citada existe, no arquivo e na linha informados, com o texto copiado?
- a linha citada estava no dossiê, ou a IA a tirou da memória (o Trac é open source e pode
  estar no treino do modelo)?
- o item passa no próprio filtro de dívida técnica que a IA preencheu?

O selo de cada item vem daqui, não da confiança que a IA declarou.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .diagnostico import Diagnostico
from .evidencias import Base, ler_arquivos
from .rota import Rota


@dataclass
class Checagem:
    selo: str  # "verificado", "parcial", "sem lastro"
    evidencias_ok: list[str] = field(default_factory=list)
    evidencias_invalidas: list[str] = field(default_factory=list)
    citacoes_ok: int = 0
    citacoes_problemas: list[str] = field(default_factory=list)
    alertas: list[str] = field(default_factory=list)


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def verificar(base: Base, rota: Rota, diag: Diagnostico, dossie: str) -> dict:
    arquivos_rota = {t.arquivo for t in rota.trechos}
    citados = {c.arquivo for i in diag.itens for c in i.citacoes} | arquivos_rota
    fontes = ler_arquivos(Path(base.repo), base.rev, sorted(a for a in citados if a in base.modulos))
    linhas_dossie = {(m.group(2), int(m.group(1))) for m in re.finditer(r"^\s*(\d+)\| (.*)$", dossie, re.M)}
    linhas_dossie_norm = {(_norm(t), n) for t, n in linhas_dossie}

    def checar_ev(eid: str) -> str | None:
        ev = base.evidencias.get(eid)
        if ev is None:
            return "ID inexistente"
        if ev.arquivo not in arquivos_rota:
            return "evidência de arquivo fora da rota"
        return None

    descartados_ids = {d.evidencia for d in diag.descartados}
    resultados = []
    total_afirmacoes = ancoradas = 0
    for item in diag.itens:
        ch = Checagem(selo="")
        for eid in item.evidencias:
            total_afirmacoes += 1
            erro = checar_ev(eid)
            if erro:
                ch.evidencias_invalidas.append(f"{eid}: {erro}")
            else:
                ch.evidencias_ok.append(eid)
                ancoradas += 1
        for c in item.citacoes:
            total_afirmacoes += 1
            fonte = fontes.get(c.arquivo)
            if fonte is None:
                ch.citacoes_problemas.append(f"{c.arquivo}:{c.linha}: arquivo não existe nesta revisão")
                continue
            linhas = fonte.splitlines()
            alvo = _norm(c.texto)
            if 1 <= c.linha <= len(linhas) and _norm(linhas[c.linha - 1]) == alvo:
                if (alvo, c.linha) not in linhas_dossie_norm:
                    ch.alertas.append(f"{c.arquivo}:{c.linha} existe, mas não estava no dossiê (veio da memória do modelo?)")
                ch.citacoes_ok += 1
                ancoradas += 1
                continue
            perto = [n for n in range(max(1, c.linha - 5), min(len(linhas), c.linha + 5) + 1) if _norm(linhas[n - 1]) == alvo]
            if perto:
                ch.citacoes_problemas.append(f"{c.arquivo}:{c.linha}: texto confere, mas está na linha {perto[0]}")
                ancoradas += 0.5
            elif any(alvo and alvo in _norm(l) for l in linhas):
                ch.citacoes_problemas.append(f"{c.arquivo}:{c.linha}: texto existe no arquivo, em outra linha")
                ancoradas += 0.5
            else:
                ch.citacoes_problemas.append(f"{c.arquivo}:{c.linha}: texto citado não existe no arquivo")
        contraditorias = sorted(set(item.evidencias) & descartados_ids)
        for eid in contraditorias:
            ch.alertas.append(f"contradição: {eid} sustenta este item e também foi descartado pela própria IA")
        if item.arquivo not in arquivos_rota:
            ch.alertas.append(f"o item aponta para {item.arquivo}, que não está na rota")
        f = item.filtro
        if not (f.condicao_tecnica_concreta and f.torna_mudanca_mais_cara_ou_arriscada):
            ch.alertas.append("a própria IA marcou que o item não passa no filtro de dívida técnica")
        if not item.citacoes:
            ch.alertas.append("nenhuma linha de código citada")

        validas = len(ch.evidencias_ok) + ch.citacoes_ok
        problemas = len(ch.evidencias_invalidas) + len(ch.citacoes_problemas)
        problemas += len(contraditorias)
        ch.selo = "verificado" if validas and not problemas else "parcial" if validas else "sem lastro"
        resultados.append(ch.__dict__)

    descartes = []
    for d in diag.descartados:
        total_afirmacoes += 1
        erro = checar_ev(d.evidencia)
        if not erro:
            ancoradas += 1
        descartes.append({"evidencia": d.evidencia, "ok": erro is None, "erro": erro})
    perguntas = []
    for p in diag.perguntas_para_quem_conhece:
        total_afirmacoes += 1
        erro = checar_ev(p.evidencia)
        if not erro:
            ancoradas += 1
        perguntas.append({"evidencia": p.evidencia, "ok": erro is None, "erro": erro})

    return {
        "itens": resultados,
        "descartados": descartes,
        "perguntas": perguntas,
        "afirmacoes": total_afirmacoes,
        "ancoradas": ancoradas,
        "taxa_ancoragem": round(ancoradas / total_afirmacoes, 3) if total_afirmacoes else None,
    }
