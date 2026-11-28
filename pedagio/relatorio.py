"""Relatório HTML (um arquivo só, sem dependências) e backlog em Markdown."""

from __future__ import annotations

from html import escape

from .rota import PESO_PAPEL, PESOS, faixa

ROTULO_IND = {
    "exposicao": "Exposição (churn)",
    "complexidade": "Complexidade",
    "testes": "Falta de testes",
    "conhecimento": "Conhecimento concentrado",
    "satd": "Dívida admitida",
    "acoplamento": "Acoplamento de mudança",
}
COR_FAIXA = {"baixa": "var(--ok)", "moderada": "var(--warn)", "alta": "var(--hot)", "muito alta": "var(--crit)"}
SELO = {
    "verificado": ("✓ verificado", "selo-ok", "Todas as evidências e linhas citadas conferem com o código e o histórico."),
    "parcial": ("◐ parcial", "selo-warn", "Parte das citações não confere. Leia os alertas antes de agir."),
    "sem lastro": ("✕ sem lastro", "selo-bad", "Nenhuma evidência citada confere. Trate como hipótese."),
}

CSS = """
:root{--bg:#f6f4ef;--paper:#fffdf8;--ink:#1d1b16;--muted:#6b665b;--line:#e3ddd0;--accent:#b4531f;--accent-soft:#f7e6d9;
--ok:#2f7d4f;--warn:#b98a12;--hot:#d0641b;--crit:#b3261e;--code:#f1ede4;--chip:#efe9dc}
@media (prefers-color-scheme:dark){:root{--bg:#15140f;--paper:#1e1c17;--ink:#eeeae0;--muted:#a59f92;--line:#36322a;
--accent:#f08a4b;--accent-soft:#3a2618;--ok:#5cc28a;--warn:#e2b43c;--hot:#f08a4b;--crit:#f2665c;--code:#26241e;--chip:#2c2922}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:1080px;margin:0 auto;padding:28px 16px 64px}
h1,h2,h3{line-height:1.2;margin:0}h2{font-size:21px;margin:44px 0 6px}h2+p.sub{color:var(--muted);margin:0 0 16px}
code,.mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:12.5px}
a{color:var(--accent)}
.top{display:flex;gap:18px;align-items:center;flex-wrap:wrap}
.logo{width:54px;height:54px;flex:none}
.brand{font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);font-weight:700}
.title{font-size:28px;font-weight:750;margin-top:2px}
.meta{color:var(--muted);font-size:13px;margin-top:4px}
.pedido{margin-top:18px;background:var(--paper);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:10px;padding:14px 16px;white-space:pre-wrap;font-size:14px}
.grid{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:18px;margin-top:22px}
@media (max-width:820px){.grid{grid-template-columns:minmax(0,1fr)}}
.card{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:16px}
.cupom{position:relative;background:var(--paper);border:1px dashed var(--muted);border-radius:6px;padding:18px 18px 14px;font-family:ui-monospace,Menlo,monospace}
.cupom h3{font-family:inherit;font-size:13px;letter-spacing:.2em;text-align:center;color:var(--muted);font-weight:600}
.cupom .total{font-size:44px;font-weight:800;text-align:center;margin:6px 0 0;color:var(--accent)}
.cupom .total small{font-size:15px;color:var(--muted);font-weight:500}
.cupom .faixa{text-align:center;font-size:13px;color:var(--muted)}
.cupom table{width:100%;border-collapse:collapse;margin-top:12px;font-size:12.5px}
.cupom td{padding:3px 0;border-bottom:1px dotted var(--line)}.cupom td:last-child{text-align:right;white-space:nowrap}
.cupom .rodape{font-size:11px;color:var(--muted);text-align:center;margin-top:10px}
.kpis{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.kpi{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.kpi b{display:block;font-size:26px;line-height:1.1}.kpi span{color:var(--muted);font-size:12.5px}
.tbl{width:100%;border-collapse:collapse;font-size:13.5px}
.tbl th{font-size:11.5px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);text-align:left;font-weight:600;padding:8px 8px;border-bottom:1px solid var(--line)}
.tbl td{padding:9px 8px;border-bottom:1px solid var(--line);vertical-align:top}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
.nota{font-weight:750;font-variant-numeric:tabular-nums}
.chip{display:inline-block;background:var(--chip);border-radius:999px;padding:1px 9px;font-size:12px;color:var(--ink);white-space:nowrap}
.chip.papel-ponto{background:var(--accent-soft);color:var(--accent);font-weight:650}
.bars{display:grid;grid-template-columns:repeat(6,14px);gap:3px;align-items:end;height:30px}
.bars i{display:block;background:var(--accent);border-radius:2px;min-height:2px;opacity:.85}
.motivo{color:var(--muted);font-size:12.5px;margin-top:2px}
.item{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:14px 0}
.item-h{display:flex;gap:10px;align-items:flex-start;justify-content:space-between;flex-wrap:wrap}
.item h3{font-size:17px;max-width:720px}
.tags{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 2px}
.selo{font-size:12.5px;font-weight:700;border-radius:999px;padding:3px 10px;white-space:nowrap}
.selo-ok{background:color-mix(in srgb,var(--ok) 16%,transparent);color:var(--ok)}
.selo-warn{background:color-mix(in srgb,var(--warn) 18%,transparent);color:var(--warn)}
.selo-bad{background:color-mix(in srgb,var(--crit) 16%,transparent);color:var(--crit)}
.juros-alto{color:var(--crit);font-weight:700}.juros-médio{color:var(--hot);font-weight:700}.juros-baixo{color:var(--ok);font-weight:700}
.frase{font-size:15px;margin:10px 0;padding:10px 12px;background:var(--accent-soft);border-radius:8px}
.cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px;margin-top:10px}
@media (max-width:760px){.cols{grid-template-columns:minmax(0,1fr)}}
.lbl{font-size:11.5px;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);font-weight:650;margin:10px 0 4px}
pre.cit{background:var(--code);border-radius:8px;padding:8px 10px;margin:4px 0;overflow-x:auto;font-size:12.5px;white-space:pre}
pre.cit .ln{color:var(--muted);user-select:none}
ul.ev{margin:0;padding-left:18px;font-size:13px}ul.ev li{margin:2px 0}
.filtro{list-style:none;margin:0;padding:0;font-size:13px}.filtro li::before{content:"✓ ";color:var(--ok);font-weight:700}
.filtro li.nao::before{content:"✕ ";color:var(--crit)}
.alerta{font-size:13px;color:var(--crit);margin-top:8px}
.descartes li{margin:6px 0;font-size:13.5px}
.matrix text{font-size:11px;fill:var(--muted)}
.matrix .q{font-size:11.5px;font-weight:650;fill:var(--muted)}
.note{font-size:12.5px;color:var(--muted)}
.pill-row{display:flex;flex-wrap:wrap;gap:6px}
details{margin-top:8px}summary{cursor:pointer;color:var(--muted);font-size:13px}
footer{margin-top:48px;color:var(--muted);font-size:12.5px;border-top:1px solid var(--line);padding-top:14px}
"""

LOGO = """<svg class="logo" viewBox="0 0 64 64" aria-hidden="true"><rect x="4" y="18" width="56" height="40" rx="6" fill="none" stroke="currentColor" stroke-width="3" style="color:var(--accent)"/>
<rect x="10" y="6" width="44" height="12" rx="3" fill="var(--accent)"/><path d="M14 36h36" stroke="var(--accent)" stroke-width="4" stroke-dasharray="7 5"/>
<circle cx="18" cy="48" r="3" fill="var(--accent)"/><circle cx="46" cy="48" r="3" fill="var(--accent)"/></svg>"""


def _n(x: int) -> str:
    return f"{x:,}".replace(",", ".")


def e(s) -> str:
    return escape(str(s), quote=True)


def _barras(ind: dict) -> str:
    return "<div class='bars' title='" + e(" · ".join(f"{ROTULO_IND[k]}: {ind[k]:.2f}" for k in PESOS)) + "'>" + "".join(
        f"<i style='height:{max(2, ind[k] * 30):.0f}px'></i>" for k in PESOS) + "</div>"


def _matriz(trechos: list[dict]) -> str:
    w, h, p = 460, 300, 34
    out = [f"<svg class='matrix' viewBox='0 0 {w} {h}' width='100%' role='img' aria-label='Matriz exposição por impacto'>"]
    x0, y0, x1, y1 = p, 10, w - 10, h - p
    xm, ym = x0 + (x1 - x0) * 0.6, y0 + (y1 - y0) * (1 - 0.45)
    out.append(f"<rect x='{xm}' y='{y0}' width='{x1 - xm}' height='{ym - y0}' fill='var(--accent-soft)'/>")
    out.append(f"<rect x='{x0}' y='{y0}' width='{x1 - x0}' height='{y1 - y0}' fill='none' stroke='var(--line)'/>")
    out.append(f"<line x1='{xm}' y1='{y0}' x2='{xm}' y2='{y1}' stroke='var(--line)' stroke-dasharray='4 3'/>")
    out.append(f"<line x1='{x0}' y1='{ym}' x2='{x1}' y2='{ym}' stroke='var(--line)' stroke-dasharray='4 3'/>")
    for tx, ty, t, anc in [(x0 + 6, y0 + 14, "Analisar contexto", "start"), (x1 - 6, y0 + 14, "Forte candidato à ação", "end"),
                           (x0 + 6, y1 - 6, "Observar", "start"), (x1 - 6, y1 - 6, "Reduzir oportunisticamente", "end")]:
        out.append(f"<text class='q' x='{tx}' y='{ty}' text-anchor='{anc}'>{t}</text>")
    out.append(f"<text x='{(x0 + x1) / 2}' y='{h - 8}' text-anchor='middle'>exposição (probabilidade de juros: churn recente) →</text>")
    out.append(f"<text x='12' y='{(y0 + y1) / 2}' text-anchor='middle' transform='rotate(-90 12 {(y0 + y1) / 2})'>impacto (complexidade, testes, conhecimento, SATD) →</text>")
    usados: list[tuple[float, float]] = []
    for i, t in enumerate(trechos):
        ex, im = t["indicadores"]["exposicao"], t["indicadores"]["impacto"]
        cx, cy = x0 + ex * (x1 - x0), y1 - im * (y1 - y0)
        while any(abs(cx - a) < 12 and abs(cy - b) < 12 for a, b in usados):
            cy -= 13
        usados.append((cx, cy))
        cor = "var(--accent)" if t["papel"] == "ponto de mudança" else "var(--muted)"
        out.append(f"<circle cx='{cx:.1f}' cy='{cy:.1f}' r='9' fill='{cor}' opacity='.9'><title>{e(t['arquivo'])}</title></circle>"
                   f"<text x='{cx:.1f}' y='{cy + 3.5:.1f}' text-anchor='middle' style='fill:var(--paper);font-size:10px;font-weight:700'>{i + 1}</text>")
    out.append("</svg>")
    return "".join(out)


def _rota_svg(trechos: list[dict]) -> str:
    sementes = [t for t in trechos if t["papel"] == "ponto de mudança"]
    outros = [t for t in trechos if t["papel"] != "ponto de mudança"]
    w, lh = 640, 34
    h = max(len(sementes), len(outros), 1) * lh + 30
    pos = {}
    out = [f"<svg viewBox='0 0 {w} {h}' width='100%' role='img' aria-label='Rota da mudança'>"]
    for col, grupo, x in ((0, sementes, 14), (1, outros, 340)):
        top = (h - len(grupo) * lh) / 2 + 4
        for i, t in enumerate(grupo):
            y = top + i * lh
            pos[t["arquivo"]] = (x, y)
    for t in outros:
        x2, y2 = pos[t["arquivo"]]
        for s in sementes:
            if s["arquivo"] in t["motivo"] or len(sementes) == 1:
                x1, y1 = pos[s["arquivo"]]
                tracejado = {"dependência usada": "", "dependente": "", "provável impacto": " stroke-dasharray='2 4'"}.get(t["papel"], " stroke-dasharray='8 4'")
                out.append(f"<path d='M{x1 + 286},{y1 + 13} C{x1 + 316},{y1 + 13} {x2 - 30},{y2 + 13} {x2},{y2 + 13}' fill='none' stroke='var(--muted)' stroke-width='1.3'{tracejado}/>")
                break
    for t in trechos:
        x, y = pos[t["arquivo"]]
        cor = COR_FAIXA[faixa(t["nota"])]
        nome = t["arquivo"] if len(t["arquivo"]) <= 34 else "…" + t["arquivo"][-33:]
        out.append(f"<g><rect x='{x}' y='{y}' width='286' height='26' rx='6' fill='var(--paper)' stroke='var(--line)'/>"
                   f"<rect x='{x}' y='{y}' width='6' height='26' rx='3' fill='{cor}'/>"
                   f"<text x='{x + 14}' y='{y + 17}' style='font:12px ui-monospace,Menlo,monospace;fill:var(--ink)'>{e(nome)}</text>"
                   f"<text x='{x + 278}' y='{y + 17}' text-anchor='end' style='font:700 12px ui-sans-serif,system-ui;fill:{cor}'>{t['nota']:.0f}</text>"
                   f"<title>{e(t['papel'] + ': ' + t['motivo'])}</title></g>")
    out.append("</svg>")
    return "".join(out)


def _citacao(c: dict) -> str:
    return f"<pre class='cit'><span class='ln'>{e(c['arquivo'])}:{c['linha']}  </span>\n{e(c['texto'])}</pre>"


def gerar_html(r: dict) -> str:
    rota, diag, ver, loc = r["rota"], r["diagnostico"], r["verificacao"], r["localizacao"]
    trechos = rota["trechos"]
    ev = r["evidencias"]
    selos = [c["selo"] for c in ver["itens"]]
    total = rota["pedagio_total"]
    maximo = sum(100 * PESO_PAPEL[t["papel"]] for t in trechos) or 1
    pct = 100 * total / maximo
    titulo = r.get("titulo") or loc["resumo_do_pedido"]
    ref = f" · <a href='{e(r['referencia'])}'>{e(r['referencia'])}</a>" if r.get("referencia") else ""

    h: list[str] = [f"<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
                    f"<title>Pedágio · {e(titulo)}</title><style>{CSS}</style></head><body><main>"]
    h.append(f"<div class='top'>{LOGO}<div><div class='brand'>Pedágio · quanto a dívida técnica vai cobrar desta mudança</div>"
             f"<div class='title'>{e(titulo)}</div><div class='meta'>{e(r['repo'])} @ <span class='mono'>{e(r['rev'][:10])}</span> ({e(r['rev_data'])}) · "
             f"manutenção {e(loc['tipo_de_manutencao'])}{ref}</div></div></div>")
    h.append(f"<div class='pedido'>{e(r['pedido'])}</div>")

    # cupom + kpis
    linhas_cupom = "".join(
        f"<tr><td>{i + 1}. {e(t['arquivo'])}<br><span class='note'>{e(t['papel'])} × {PESO_PAPEL[t['papel']]:.1f}</span></td>"
        f"<td>{t['nota'] * PESO_PAPEL[t['papel']]:.1f}</td></tr>" for i, t in enumerate(trechos))
    h.append("<div class='grid'><div class='cupom'><h3>— CUPOM DE PEDÁGIO —</h3>"
             f"<div class='total'>{total:.0f} <small>pontos</small></div>"
             f"<div class='faixa'>{pct:.0f}% do máximo possível para esta rota · {len(trechos)} trechos</div>"
             f"<table>{linhas_cupom}</table>"
             "<div class='rodape'>tarifa de cada trecho = nota 0-100 × peso do papel na rota<br>uma lente para organizar a atenção, não uma medida exata</div></div>")
    h.append("<div><div class='kpis'>"
             f"<div class='kpi'><b>{len(diag['itens'])}</b><span>dívidas que cobram juros nesta mudança</span></div>"
             f"<div class='kpi'><b>{selos.count('verificado')}/{len(selos)}</b><span>itens com todas as evidências conferidas</span></div>"
             f"<div class='kpi'><b>{(ver['taxa_ancoragem'] or 0):.0%}</b><span>das afirmações da IA ancoradas em fatos</span></div>"
             f"<div class='kpi'><b>{len(diag['descartados'])}</b><span>sinais avaliados e descartados</span></div></div>"
             f"<div class='card' style='margin-top:10px'><div class='lbl' style='margin-top:0'>Leitura geral (IA)</div>{e(diag['leitura_geral'])}</div></div></div>")

    # rota
    h.append("<h2>A rota da mudança</h2><p class='sub'>Pontos de mudança apontados pela IA (esquerda) e o que a análise de impacto acrescentou sem IA (direita): "
             "dependências que o código tocado usa e quem importa o que será tocado (linha cheia), arquivos que historicamente mudam junto (tracejado longo) "
             "e prováveis impactos que a própria IA apontou (pontilhado). A cor é a faixa da tarifa.</p>")
    h.append(f"<div class='card scroll'>{_rota_svg(trechos)}</div>")
    linhas = []
    for i, t in enumerate(trechos):
        papel_cls = "chip papel-ponto" if t["papel"] == "ponto de mudança" else "chip"
        simb = f"<div class='motivo mono'>{e(', '.join(t['simbolos']))}</div>" if t["simbolos"] else ""
        linhas.append(f"<tr><td>{i + 1}</td><td><span class='mono'>{e(t['arquivo'])}</span>{simb}<div class='motivo'>{e(t['motivo'])}</div></td>"
                      f"<td><span class='{papel_cls}'>{e(t['papel'])}</span></td><td>{_barras(t['indicadores'])}</td>"
                      f"<td class='nota' style='color:{COR_FAIXA[faixa(t['nota'])]}'>{t['nota']:.0f}<div class='note'>{faixa(t['nota'])}</div></td>"
                      f"<td>{e(t['quadrante'])}</td></tr>")
    legenda = " · ".join(f"{ROTULO_IND[k]} ({PESOS[k]:.0%})" for k in PESOS)
    h.append("<div class='card scroll' style='margin-top:12px'><table class='tbl'><thead><tr><th>#</th><th>Arquivo</th><th>Papel</th><th>Indicadores</th><th>Tarifa</th><th>Quadrante</th></tr></thead>"
             f"<tbody>{''.join(linhas)}</tbody></table><p class='note'>Barras, da esquerda para a direita (peso na nota): {e(legenda)}.</p></div>")

    h.append("<h2>Onde pagar primeiro</h2><p class='sub'>Matriz exposição × impacto. Cada número é um arquivo da tabela acima; laranja = ponto de mudança.</p>")
    h.append(f"<div class='grid'><div class='card'>{_matriz(trechos)}</div><div class='card'><div class='lbl' style='margin-top:0'>Como ler</div>"
             "<p style='margin:0 0 8px'>Exposição alta quer dizer que o arquivo muda muito: os juros não são pagos uma vez, são pagos a cada mudança. "
             "Impacto alto quer dizer que mexer ali custa caro (código complexo, poucos testes, conhecimento concentrado, dívida já admitida).</p>"
             "<p style='margin:0' class='note'>O canto superior direito é onde uma refatoração preparatória tende a se pagar. Os limites (60% de exposição, 45% de impacto) são escolhas "
             "explícitas da ferramenta e podem ser ajustados.</p></div></div>")

    # itens
    h.append("<h2>Dívidas no caminho</h2><p class='sub'>Diagnóstico da IA, item a item. O selo vem do verificador, que confere cada evidência e cada linha citada contra o repositório.</p>")
    for item, ch in zip(diag["itens"], ver["itens"]):
        rot, cls, dica = SELO[ch["selo"]]
        f = item["filtro"]
        filtro = "".join(f"<li class='{'' if ok else 'nao'}'>{e(txt)}</li>" for ok, txt in [
            (f["condicao_tecnica_concreta"], "Existe uma condição técnica concreta"),
            (f["torna_mudanca_mais_cara_ou_arriscada"], "Torna a mudança mais cara ou arriscada"),
            (f["existe_alternativa_melhor"], "Existe alternativa tecnicamente melhor"),
            (f["pensar_como_divida_ajuda_a_decidir"], "Tratar como dívida ajuda a decidir")])
        evs = "".join(f"<li><span class='mono'>{e(x)}</span> — {e(ev[x]['descricao']) if x in ev else '<i>não existe</i>'}</li>" for x in item["evidencias"])
        alertas = "".join(f"<div class='alerta'>⚠ {e(a)}</div>" for a in ch["alertas"] + ch["citacoes_problemas"] + ch["evidencias_invalidas"])
        h.append(f"<div class='item'><div class='item-h'><h3>{e(item['titulo'])}</h3><span class='selo {cls}' title='{e(dica)}'>{rot}</span></div>"
                 f"<div class='tags'><span class='chip mono'>{e(item['arquivo'])}</span><span class='chip'>dívida de {e(item['tipo']).lower()}</span>"
                 f"<span class='chip'>juros nesta mudança: <span class='juros-{e(item['juros_nesta_mudanca'])}'>{e(item['juros_nesta_mudanca'])}</span></span>"
                 f"<span class='chip'>{e(item['estrategia'])} · {e(item['momento'])}</span><span class='chip'>confiança da IA: {e(item['confianca'])}</span></div>"
                 f"<div class='frase'>{e(item['frase_juros'])}</div><div>{e(item['condicao'])}</div>"
                 f"<div class='cols'><div><div class='lbl'>Linhas citadas</div>{''.join(_citacao(c) for c in item['citacoes'])}"
                 f"<div class='lbl'>Evidências</div><ul class='ev'>{evs}</ul></div>"
                 f"<div><div class='lbl'>O que fazer</div><div>{e(item['acao_recomendada'])}</div>"
                 f"<div class='lbl'>Como verificar</div><div>{e(item['como_verificar'])}</div>"
                 f"<div class='lbl'>Filtro de dívida técnica</div><ul class='filtro'>{filtro}</ul></div></div>{alertas}</div>")

    h.append("<h2>Sinais descartados</h2><p class='sub'>Indícios que a base de evidências levantou e que a IA avaliou como irrelevantes para esta mudança. "
             "Uma métrica é uma lente, não um diagnóstico.</p><div class='card'><ul class='descartes'>")
    for d in diag["descartados"]:
        desc = ev.get(d["evidencia"], {}).get("descricao", "")
        h.append(f"<li><span class='mono'>{e(d['evidencia'])}</span> <span class='note'>({e(desc)})</span><br>{e(d['motivo'])}</li>")
    h.append("</ul></div>")

    h.append("<h2>Antes de mexer</h2><div class='grid'><div class='card'><div class='lbl' style='margin-top:0'>Testes de caracterização sugeridos</div><ul class='descartes'>")
    for t in diag["testes_de_caracterizacao"]:
        h.append(f"<li><b>{e(t['comportamento_a_fixar'])}</b><br><span class='note'><span class='mono'>{e(t['arquivo_alvo'])}</span> · {e(t['motivo'])}</span></li>")
    h.append("</ul></div><div class='card'><div class='lbl' style='margin-top:0'>Perguntas que o código não responde</div><ul class='descartes'>")
    for p in diag["perguntas_para_quem_conhece"]:
        h.append(f"<li>{e(p['pergunta'])}<br><span class='note'>para: {e(p['para_quem'])} · <span class='mono'>{e(p['evidencia'])}</span></span></li>")
    h.append("</ul><div class='lbl'>Riscos da mudança</div><ul class='descartes'>" + "".join(f"<li>{e(x)}</li>" for x in diag["riscos_da_mudanca"]) + "</ul></div></div>")

    # bastidores
    ia = r["ia"]
    custo = f"{ia['custo_usd']:.2f}".replace(".", ",")
    desc = "".join(f"<li><span class='mono'>{e(d['arquivo'])}</span>: {e(d['motivo'])}</li>" for d in rota["descartados_pela_validacao"]) or "<li>nenhum</li>"
    inc = "".join(f"<li>{e(x)}</li>" for x in loc["incertezas"]) or "<li>nenhuma</li>"
    h.append("<h2>Bastidores</h2><div class='grid'><div class='card'><div class='lbl' style='margin-top:0'>O que foi IA e o que não foi</div>"
             "<ul class='descartes'><li><b>IA</b>: localizar os pontos de mudança a partir do texto do pedido; diagnosticar quais sinais são dívida que cobra juros nesta mudança.</li>"
             "<li><b>Sem IA</b>: métricas, histórico, co-change, autoria, SATD, rota de impacto, tarifa, matriz e toda a verificação.</li></ul>"
             f"<div class='lbl'>Incertezas declaradas pela IA</div><ul class='descartes'>{inc}</ul>"
             f"<div class='lbl'>Barrado pela validação</div><ul class='descartes'>{desc}</ul></div>"
             "<div class='card'><div class='lbl' style='margin-top:0'>Execução</div>"
             f"<ul class='descartes'><li>Modelo: <span class='mono'>{e(ia['modelo'])}</span> (Anthropic), {ia['chamadas']} chamadas"
             f"{', ' + str(ia['reproduzidas_do_cache']) + ' reproduzidas do cache' if ia['reproduzidas_do_cache'] else ''}</li>"
             f"<li>{_n(ia['tokens_entrada'])} tokens de entrada, {_n(ia['tokens_saida'])} de saída · ≈ US$ {custo}</li>"
             f"<li>Base: {r['base']['modulos_codigo']} módulos de código, {_n(r['base']['evidencias'])} evidências</li>"
             f"<li>Baseline sem IA (BM25) teria apontado: <span class='mono'>{e(', '.join(r['baseline_bm25'][:4]))}</span></li></ul>"
             "<p class='note'>O diagnóstico é uma hipótese a ser confirmada por quem conhece o sistema. O selo de verificação garante que as evidências citadas existem; "
             "não garante que a interpretação esteja certa.</p></div></div>")
    h.append("<footer>Gerado pelo Pedágio 0.1, prova de conceito do trabalho LegacyTech (Tópicos em Engenharia de Software, PUC Minas, 2026/2). "
             "Os dados vêm do repositório git analisado; o diagnóstico vem de um modelo de IA e deve ser revisado.</footer></main></body></html>")
    return "".join(h)


def gerar_backlog(r: dict) -> str:
    """Itens de dívida no formato de registro da disciplina (TDI), prontos para virar issue."""
    diag, ver = r["diagnostico"], r["verificacao"]
    ev = r["evidencias"]
    ref = r.get("referencia") or r.get("titulo") or "pedido analisado"
    out = [f"# Itens de dívida técnica encontrados na rota de: {r.get('titulo') or r['localizacao']['resumo_do_pedido']}",
           "", f"Gerado pelo Pedágio a partir de {ref} ({r['repo']} @ {r['rev'][:10]}). Revise antes de registrar.", ""]
    for n, (item, ch) in enumerate(zip(diag["itens"], ver["itens"]), 1):
        out += [
            f"## TDI-{n}: {item['titulo']}", "",
            f"- **Escopo:** `{item['arquivo']}`",
            f"- **Tipo:** dívida de {item['tipo'].lower()}",
            f"- **Descrição:** {item['condicao']}",
            f"- **Consequência:** {item['frase_juros']}",
            "- **Evidências:**",
            *[f"  - `{x}`: {ev[x]['descricao'] if x in ev else '(não existe)'}" for x in item["evidencias"]],
            *[f"  - `{c['arquivo']}:{c['linha']}`: `{c['texto'].strip()}`" for c in item["citacoes"]],
            f"- **Contexto/origem:** apontado na análise de impacto do pedido ({ref}); juros nesta mudança: {item['juros_nesta_mudanca']}",
            f"- **Decisão proposta:** {item['estrategia']} ({item['momento']}). {item['acao_recomendada']}",
            f"- **Como verificar:** {item['como_verificar']}",
            "- **Owner:** a definir",
            "- **Estado:** proposto",
            f"- **Verificação automática:** {ch['selo']}" + (f" ({'; '.join(ch['alertas'] + ch['citacoes_problemas'])})" if ch['alertas'] or ch['citacoes_problemas'] else ""),
            "- **Próxima revisão:** junto com a revisão de código da mudança",
            "",
        ]
    return "\n".join(out)
