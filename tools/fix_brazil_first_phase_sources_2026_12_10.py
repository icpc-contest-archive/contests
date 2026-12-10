#!/usr/bin/env python3
"""Three brazil-first-phase sources corrected from their copies (read 2026-12-10). Idempotent.
- 2016 info_aquecimento.pdf and info_maratona.pdf are one-page "Limites de tempo" (time limits) sheets:
  scope "time limits" (of the practice session for the warm-up one), not "information sheet".
- 2012 solucoes.pdf is "Caderno de Problemas e Soluções" (problem and solution booklet: each problem's full
  statement, samples and solution): a problem set containing statements and solutions, not an editorial.
- 2015 tests_warmup/A.zip, B.zip, C.zip each hold one practice problem's data: per-problem sources with the
  repo's practice letters A (jogodamemoria), B (triangulo), C (tomadas).
Usage: python3 tools/fix_brazil_first_phase_sources_2026_12_10.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "fix_brazil_first_phase_sources_2026_12_10.py"
B = "https://maratona.sbc.org.br/hist/"
series = cat.load_series()
C = {c["id"]: c for c in series["brazil-first-phase"]["contests"]}
n = 0


def prov(c, line):
    if line not in c.setdefault("provenance", []):
        c["provenance"].append(line)


c = C["brazil-first-phase-2016"]
for f, sc in (("info_aquecimento.pdf", "time limits of the practice session"), ("info_maratona.pdf", "time limits")):
    s = cat.find_source(c, B + "2016/primeira-fase/" + f)
    if s.get("scope") != sc:
        s["scope"] = sc; n += 1
        prov(c, f"{s['url']}: a one-page \"Limites de tempo\" (time limits) sheet, so scope \"{sc}\" (read 2026-12-10)")
c = C["brazil-first-phase-2012"]
s = cat.find_source(c, B + "2012/primeira-fase/solucoes.pdf")
if s["roles"] != ["problemset"]:
    s["roles"] = ["problemset"]; s["contains"] = ["statement", "solutions"]; n += 1
    prov(c, f"{s['url']} was filed as editorial; it is \"Caderno de Problemas e Soluções\" (problem and solution "
            "booklet), each problem's statement with its solution: problemset, statement and solutions (read 2026-12-10)")
c = C["brazil-first-phase-2015"]
for L in "ABC":
    s = cat.find_source(c, B + f"2015/primeira-fase/tests_warmup/{L}.zip")
    if s["roles"] != ["problem"]:
        s["roles"] = ["problem"]; s["problem"] = L; n += 1
        prov(c, f"{s['url']} holds the data of one practice problem ({L} in the repo): a per-problem source (2026-12-10)")
if n:
    for c in series["brazil-first-phase"]["contests"]:
        cat.normalise_contest(c)
    cat.dump_series("brazil-first-phase", series["brazil-first-phase"], TOOL)
print(n)
