"""Avaliação retrospectiva (backtest) do Pedágio com tickets reais do Trac.

Para cada ticket de avaliacao/tickets.json, o Pedágio olha o código como ele estava ANTES da
correção (pai do primeiro commit) e só recebe o texto do ticket. Depois comparamos o que ele
apontou com os arquivos de código que os mantenedores de fato alteraram.

Três formas de apontar arquivos são comparadas:
  bm25      baseline sem IA: busca textual no mapa de módulos (6 arquivos)
  ia        só os candidatos da IA (etapa 1)
  pedagio   a rota completa: candidatos da IA + dependências usadas + vizinhos históricos + dependentes

Na segunda parte, roda o diagnóstico completo num subconjunto e mede o que o verificador encontra.

    uv run python avaliacao/avaliar.py              # localização em todos os tickets
    uv run python avaliacao/avaliar.py --amostra 2 --diagnostico 6   # o que está em RESULTADOS.md
    uv run python avaliacao/avaliar.py --desde 2026-06-01 --nome resultados-pos-corte
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from pedagio.diagnostico import diagnosticar  # noqa: E402
from pedagio.evidencias import construir_base  # noqa: E402
from pedagio.ia import IA  # noqa: E402
from pedagio.localizar import localizar_bm25, localizar_com_ia  # noqa: E402
from pedagio.rota import tracar_rota  # noqa: E402
from pedagio.verificador import verificar  # noqa: E402

REPO = RAIZ / ".cache" / "repos" / "trac"
AQUI = RAIZ / "avaliacao"


def pedido_de(t: dict) -> str:
    return f"Ticket #{t['ticket']} do Trac ({t['tipo']}, componente {t['componente']})\n\nResumo: {t['resumo']}\n\n{t['descricao'].strip()}\n"


def metricas(previstos: list[str], verdade: list[str]) -> dict:
    p, v = set(previstos), set(verdade)
    acertos = p & v
    return {
        "n": len(p),
        "recall": len(acertos) / len(v),
        "precisao": len(acertos) / len(p) if p else 0.0,
        "acerto": 1.0 if acertos else 0.0,
        "top1": 1.0 if previstos and previstos[0] in v else 0.0,
    }


def avaliar_ticket(t: dict, ia: IA) -> dict:
    base = construir_base(REPO, t["rev"], None)
    verdade = [a for a in t["verdade"] if a in base.modulos]  # arquivos criados pela correção não contam
    pedido = pedido_de(t)
    menciona = any(re.search(re.escape(a.rsplit("/", 1)[-1]), pedido) for a in verdade)
    loc = localizar_com_ia(ia, base, pedido)
    rota = tracar_rota(base, loc)
    ia_arqs = [c.arquivo for c in loc.candidatos]
    rota_arqs = [tr.arquivo for tr in rota.trechos]
    return {
        "ticket": t["ticket"], "tipo": t["tipo"], "resumo": t["resumo"], "verdade": verdade,
        "menciona_arquivo": menciona,
        "previsto": {"bm25": localizar_bm25(base, pedido), "ia": ia_arqs, "pedagio": rota_arqs},
        "alucinacoes": [d for d in rota.descartados_pela_validacao if "alucinação" in d["motivo"] or "símbolo" in d["motivo"]],
        "papel_dos_acertos": {tr.arquivo: tr.papel for tr in rota.trechos if tr.arquivo in verdade},
    }


def resumir(linhas: list[dict]) -> dict:
    out = {}
    for metodo in ("bm25", "ia", "pedagio"):
        ms = [metricas(l["previsto"][metodo], l["verdade"]) for l in linhas]
        out[metodo] = {k: round(sum(m[k] for m in ms) / len(ms), 3) for k in ("n", "recall", "precisao", "acerto", "top1")}
    return out


def tabela_md(res: dict, titulo: str, n: int) -> str:
    nomes = {"bm25": "BM25 (sem IA)", "ia": "IA (só etapa 1)", "pedagio": "Pedágio (IA + rota)"}
    linhas = [f"**{titulo}** ({n} tickets)", "",
              "| Método | Arquivos apontados (média) | Acerto (≥1 arquivo certo) | Acerto no 1º | Recall | Precisão |",
              "|---|---|---|---|---|---|"]
    for m, r in res.items():
        linhas.append(f"| {nomes[m]} | {r['n']:.1f}".replace(".", ",") + f" | {r['acerto']:.0%} | {r['top1']:.0%} | {r['recall']:.0%} | {r['precisao']:.0%} |")
    return "\n".join(linhas)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limite", type=int, default=0)
    ap.add_argument("--amostra", type=int, default=1, help="usa um a cada N tickets (2 = metade, para economizar)")
    ap.add_argument("--diagnostico", type=int, default=0, help="roda o diagnóstico completo em N tickets")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--desde", default="", help="só tickets corrigidos a partir desta data (AAAA-MM-DD)")
    ap.add_argument("--nome", default="resultados", help="prefixo dos arquivos de saída")
    args = ap.parse_args()

    tickets = json.loads((AQUI / "tickets.json").read_text())
    if args.desde:
        def data(t: dict) -> str:
            return subprocess.run(["git", "-C", str(REPO), "show", "-s", "--format=%cs", t["commits"][0]],
                                  capture_output=True, text=True, check=True).stdout.strip()
        tickets = [t for t in tickets if data(t) >= args.desde]
    tickets = tickets[:: args.amostra]
    if args.limite:
        tickets = tickets[: args.limite]
    ia = IA(AQUI / "ia", offline=args.offline)

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=6) as pool:
        linhas = list(pool.map(lambda t: avaliar_ticket(t, ia), tickets))
    linhas = [l for l in linhas if l["verdade"]]
    geral = resumir(linhas)
    sem_vazamento = [l for l in linhas if not l["menciona_arquivo"]]
    res_sem = resumir(sem_vazamento)
    alucinacoes = sum(len(l["alucinacoes"]) for l in linhas)
    papeis: dict[str, int] = {}
    for l in linhas:
        for p in l["papel_dos_acertos"].values():
            papeis[p] = papeis.get(p, 0) + 1

    relatorio = {"tickets": len(linhas), "geral": geral, "sem_nome_de_arquivo_no_ticket": {"tickets": len(sem_vazamento), **res_sem},
                 "alucinacoes_barradas": alucinacoes, "acertos_por_papel": papeis, "ia": ia.resumo(),
                 "segundos": round(time.time() - t0, 1), "linhas": linhas}

    if args.diagnostico:
        # Tickets em que o texto não entrega o nome do arquivo e a rota acertou algo: os casos
        # em que o diagnóstico importa. Ordem fixa (número do ticket) para ser reprodutível.
        alvo = [l for l in sem_vazamento if l["papel_dos_acertos"]][: args.diagnostico]
        por_num = {t["ticket"]: t for t in tickets}

        def diag(l: dict) -> dict:
            t = por_num[l["ticket"]]
            base = construir_base(REPO, t["rev"], None)
            pedido = pedido_de(t)
            loc = localizar_com_ia(ia, base, pedido)
            rota = tracar_rota(base, loc)
            d, dossie, _ = diagnosticar(ia, base, pedido, loc, rota)
            v = verificar(base, rota, d, dossie)
            return {"ticket": t["ticket"], "itens": len(d.itens), "descartados": len(d.descartados),
                    "selos": [c["selo"] for c in v["itens"]], "taxa_ancoragem": v["taxa_ancoragem"],
                    "alertas": [a for c in v["itens"] for a in c["alertas"] + c["citacoes_problemas"] + c["evidencias_invalidas"]],
                    "tipos": [i.tipo for i in d.itens], "estrategias": [i.estrategia for i in d.itens]}

        with ThreadPoolExecutor(max_workers=4) as pool:
            diags = list(pool.map(diag, alvo))
        selos = [s for d in diags for s in d["selos"]]
        relatorio["diagnostico"] = {
            "tickets": len(diags),
            "itens": len(selos),
            "verificados": selos.count("verificado"),
            "parciais": selos.count("parcial"),
            "sem_lastro": selos.count("sem lastro"),
            "ancoragem_media": round(sum(d["taxa_ancoragem"] or 0 for d in diags) / max(1, len(diags)), 3),
            "descartados_por_ticket": round(sum(d["descartados"] for d in diags) / max(1, len(diags)), 1),
            "por_ticket": diags,
        }
        relatorio["ia"] = ia.resumo()

    (AQUI / f"{args.nome}.json").write_text(json.dumps(relatorio, ensure_ascii=False, indent=1))
    md = ["# Resultados da avaliação retrospectiva", "",
          f"Gerado por `avaliacao/avaliar.py` em {time.strftime('%Y-%m-%d')}. Modelo: `{ia.modelo}`. "
          + "Custo total das chamadas de IA: US$ " + f"{relatorio['ia']['custo_usd']:.2f}".replace(".", ",") + "."
          + (f" Só tickets corrigidos a partir de {args.desde}." if args.desde else ""), "",
          tabela_md(geral, "Todos os tickets", len(linhas)), "",
          tabela_md(res_sem, "Só tickets cujo texto não cita o nome de nenhum arquivo alterado", len(sem_vazamento)), "",
          f"Caminhos ou símbolos inventados pela IA e barrados pela validação: {alucinacoes}.", "",
          "Arquivos certos encontrados pela rota, por papel: " + ", ".join(f"{k}: {v}" for k, v in sorted(papeis.items(), key=lambda kv: -kv[1])) + "."]
    if "diagnostico" in relatorio:
        d = relatorio["diagnostico"]
        md += ["", f"**Diagnóstico completo em {d['tickets']} tickets:** {d['itens']} itens de dívida; "
               f"{d['verificados']} verificados, {d['parciais']} parciais, {d['sem_lastro']} sem lastro; "
               f"ancoragem média de {d['ancoragem_media']:.0%}; {str(d['descartados_por_ticket']).replace('.', ',')} sinais descartados por ticket."]
    (AQUI / f"{args.nome.upper()}.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
