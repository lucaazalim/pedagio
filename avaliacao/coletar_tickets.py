"""Monta o conjunto de avaliação: tickets reais do Trac e os arquivos que a correção mudou.

Para cada ticket fechado por um commit desde 2019 (Trac já em Python 3):
- texto do ticket (resumo + descrição), baixado do trac.edgewall.org em CSV;
- revisão analisada = pai do primeiro commit da correção (o código antes da mudança);
- verdade = arquivos .py de código (sem testes) que os commits da correção alteraram.

    uv run python avaliacao/coletar_tickets.py
"""

from __future__ import annotations

import csv
import io
import json
import re
import subprocess
import sys
import time
import urllib.request
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from pedagio.evidencias import MERGE_RE, eh_teste  # noqa: E402

REPO = RAIZ / ".cache" / "repos" / "trac"
SAIDA = RAIZ / "avaliacao" / "tickets.json"
FECHA = re.compile(r"\b(?:closes?|fix(?:es)?|fixed|refs?)\s+#(\d+)", re.I)


def git(*a: str) -> str:
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, check=True).stdout


def baixar_ticket(n: str) -> dict | None:
    req = urllib.request.Request(f"https://trac.edgewall.org/ticket/{n}?format=csv",
                                 headers={"User-Agent": "pedagio-avaliacao/0.1 (pesquisa academica)"})
    try:
        bruto = urllib.request.urlopen(req, timeout=30).read().decode("utf-8-sig")
    except Exception as e:  # noqa: BLE001
        print(f"  #{n}: falhou ({e})")
        return None
    linhas = list(csv.DictReader(io.StringIO(bruto)))
    return linhas[0] if linhas else None


def main() -> None:
    log = git("log", "--no-merges", "--since=2019-01-01", "--reverse", "--format=%x1e%H%x1f%P%x1f%s", "--name-only")
    por_ticket: dict[str, list[tuple[str, str, list[str]]]] = defaultdict(list)
    for bloco in log.split("\x1e")[1:]:
        cab, _, resto = bloco.partition("\n")
        h, pais, assunto = cab.split("\x1f", 2)
        if MERGE_RE.search(assunto):
            continue
        for n in set(FECHA.findall(assunto)):
            por_ticket[n].append((h, pais.split()[0], [l for l in resto.splitlines() if l.strip()]))

    candidatos = []
    for n, commits in por_ticket.items():
        arquivos = sorted({a for _, _, fs in commits for a in fs
                           if a.endswith(".py") and not eh_teste(a) and not a.startswith(("contrib/", "doc/"))})
        if not 1 <= len(arquivos) <= 8:
            continue
        candidatos.append({"ticket": n, "rev": commits[0][1], "commits": [c[0] for c in commits], "verdade": arquivos})
    print(f"{len(candidatos)} tickets com 1 a 8 arquivos de código alterados")

    existentes = {t["ticket"]: t for t in json.loads(SAIDA.read_text())} if SAIDA.exists() else {}
    saida = []
    for c in sorted(candidatos, key=lambda c: int(c["ticket"])):
        if c["ticket"] in existentes:
            saida.append(existentes[c["ticket"]])
            continue
        t = baixar_ticket(c["ticket"])
        time.sleep(1.0)
        if not t:
            continue
        c.update({"resumo": t["summary"], "descricao": t["description"], "tipo": t["type"],
                  "componente": t["component"], "url": f"https://trac.edgewall.org/ticket/{c['ticket']}"})
        print(f"  #{c['ticket']} [{c['tipo']}] {c['resumo'][:70]} -> {len(c['verdade'])} arquivos")
        saida.append(c)
    SAIDA.write_text(json.dumps(saida, ensure_ascii=False, indent=1))
    print(f"{len(saida)} tickets em {SAIDA}")


if __name__ == "__main__":
    main()
