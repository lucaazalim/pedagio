"""Linha de comando do Pedágio.

    pedagio analisar --repo CAMINHO --rev REVISAO --pedido ticket.md --saida pasta/
    pedagio analisar ... --offline        # só reproduz respostas de IA já gravadas
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from .diagnostico import diagnosticar
from .evidencias import construir_base
from .ia import IA, MODELO_PADRAO, SemRespostaGravada
from .localizar import localizar_bm25, localizar_com_ia
from .rota import tracar_rota
from .verificador import verificar

RAIZ = Path(__file__).resolve().parent.parent


def analisar(repo: Path, rev: str, pedido: str, saida: Path, ia: IA, titulo: str = "", referencia: str = "") -> dict:
    t0 = time.time()
    print(f"[1/5] base de evidências de {repo.name} em {rev[:12]}…")
    base = construir_base(repo, rev, RAIZ / ".cache" / "bases")

    print("[2/5] IA: localizando os pontos de mudança…")
    loc = localizar_com_ia(ia, base, pedido)
    for c in loc.candidatos:
        print(f"      {c.papel:18} {c.arquivo}  ({c.confianca})")

    print("[3/5] traçando a rota e calculando a tarifa (sem IA)…")
    rota = tracar_rota(base, loc)
    for t in rota.trechos:
        print(f"      {t.nota:5.1f}  {t.papel:18} {t.arquivo}")

    print("[4/5] IA: diagnosticando as dívidas no caminho…")
    diag, dossie, satd_extra = diagnosticar(ia, base, pedido, loc, rota)

    print("[5/5] verificando cada afirmação da IA contra o código e o histórico…")
    checagem = verificar(base, rota, diag, dossie)
    selos = [c["selo"] for c in checagem["itens"]]
    print(f"      {len(diag.itens)} itens: {selos.count('verificado')} verificados, {selos.count('parcial')} parciais, "
          f"{selos.count('sem lastro')} sem lastro; {checagem['taxa_ancoragem']:.0%} das afirmações ancoradas")

    resultado = {
        "ferramenta": "Pedágio 0.1",
        "titulo": titulo,
        "referencia": referencia,
        "repo": repo.name,
        "rev": base.rev,
        "rev_data": time.strftime("%Y-%m-%d", time.gmtime(base.rev_data)),
        "pedido": pedido.strip(),
        "base": {"modulos": len(base.modulos), "modulos_codigo": len(base.codigo()), "evidencias": len(base.evidencias)},
        "baseline_bm25": localizar_bm25(base, pedido),
        "localizacao": loc.model_dump(),
        "rota": rota.to_dict(),
        "evidencias": {e: base.evidencias[e].__dict__ for t in rota.trechos for e in t.evidencias},
        "satd_idade": satd_extra,
        "diagnostico": diag.model_dump(),
        "verificacao": checagem,
        "ia": ia.resumo(),
        "segundos": round(time.time() - t0, 1),
    }
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "resultado.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=1))
    (saida / "dossie.md").write_text(dossie)
    from .relatorio import gerar_html, gerar_backlog

    (saida / "relatorio.html").write_text(gerar_html(resultado))
    (saida / "backlog.md").write_text(gerar_backlog(resultado))
    print(f"pronto em {resultado['segundos']}s. Relatório: {saida / 'relatorio.html'}")
    return resultado


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="pedagio", description="Quanto a dívida técnica vai cobrar desta mudança?")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analisar", help="analisa um pedido de mudança")
    a.add_argument("--repo", type=Path, required=True, help="repositório git do sistema legado")
    a.add_argument("--rev", default="HEAD", help="revisão analisada (padrão: HEAD)")
    a.add_argument("--pedido", required=True, help="arquivo com o pedido de mudança (ou o próprio texto)")
    a.add_argument("--saida", type=Path, required=True, help="pasta onde gravar o relatório")
    a.add_argument("--titulo", default="")
    a.add_argument("--referencia", default="", help="link do ticket, para o relatório")
    a.add_argument("--modelo", default=MODELO_PADRAO)
    a.add_argument("--offline", action="store_true", help="não chama a API; reproduz respostas gravadas")
    a.add_argument("--cache-ia", type=Path, default=None, help="pasta das respostas gravadas (padrão: <saida>/ia)")
    r = sub.add_parser("relatorio", help="refaz o HTML a partir de um resultado.json")
    r.add_argument("resultado", type=Path)
    args = p.parse_args(argv)

    if args.cmd == "relatorio":
        from .relatorio import gerar_backlog, gerar_html

        res = json.loads(args.resultado.read_text())
        args.resultado.with_name("relatorio.html").write_text(gerar_html(res))
        args.resultado.with_name("backlog.md").write_text(gerar_backlog(res))
        return 0

    caminho = Path(args.pedido)
    pedido = caminho.read_text() if caminho.exists() else args.pedido
    ia = IA(args.cache_ia or args.saida / "ia", modelo=args.modelo, offline=args.offline)
    try:
        analisar(args.repo, args.rev, pedido, args.saida, ia, args.titulo, args.referencia)
    except SemRespostaGravada as e:
        print(e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
