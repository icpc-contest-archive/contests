#!/usr/bin/env python3
"""Mistakes in existing sources found by the census-remainder round of 2026-12-12 (groups g2, g3, g4, g5, g8).
- ukiepc-2014: the cited set https://ukiepc.info/2014/2014/ncpc2014problems.pdf is the census spelling of a page
  with <base href="/"> (it serves the site's HTML page); the file is https://ukiepc.info/2014/ncpc2014problems.pdf.
- ncna-2005: contst06/stand06.html is headed "OFFICIAL STANDINGS AND PROBLEMS"; the standings it links,
  contst06/final.html, become a source.
- ncna-2013: letters D, F, H from the repo's status.yaml (Four-Tower Towers of Hanoi, Full Board, Strings with Same
  Letters), as the set had only A, B, C, E, G.
- central-america-2003: letters 1-7 (the organisers number the problems Prog1-Prog7 in the set's order).
- swerc-2001: Baylor's copy of swerc2001_html.tgz is held in the repo swerc-2001, as the organisers' copy is.
- mausa-1998: cover.pdf ("cover page") and notes.pdf ("notes to teams") are reports (ruling of 2026-12-11).
- rmc-2003: prob1/statement.pdf is problem 1.
- tehran-2003: icpc.ir/2003/problems.html is the problems page (the same page at icpc.sharif.edu is the set source).
Idempotent. Usage: python3 tools/apply_census_fixes_2026_12_12.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
import merge_problemsets as mp  # noqa: E402
TOOL = "apply_census_fixes_2026_12_12.py"
series = cat.load_series()
where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
byc = {c["id"]: c for d in series.values() for c in d["contests"]}
touched, n = set(), 0


def src(cid, url):
    return cat.find_source(byc[cid], url)


s = src("ukiepc-2014", "https://ukiepc.info/2014/2014/ncpc2014problems.pdf")
if s:
    s["url"] = "https://ukiepc.info/2014/ncpc2014problems.pdf"
    s["contains"] = ["statement"]
    for k in ("url_state", "url_checked", "as_of", "archived"):
        s.pop(k, None)
    s["note"] = ((s.get("note") or "") + "; " if s.get("note") else "") + \
        "address corrected 2026-12-12 (was .../2014/2014/ncpc2014problems.pdf, the census spelling, which serves an HTML page); not read yet"
    touched.add("ukiepc-2014"); n += 1
u = "http://cs.unomaha.edu/~acmregn/contst06/final.html"
if not src("ncna-2005", u):
    cat.add_source(byc["ncna-2005"], u, "standings",
                   note="the final standings, linked from contst06/stand06.html (\"OFFICIAL STANDINGS AND PROBLEMS\") (added 2026-12-12); not read yet")
    touched.add("ncna-2005"); n += 1
s = src("swerc-2001", "http://icpc.baylor.edu/past/icpc2002/Regionals/SWERC01/swerc2001_html.tgz")
if s and not s.get("held_in"):
    s["held_in"] = "icpc-problem-archive/swerc-2001"; touched.add("swerc-2001"); n += 1
for f, scope in (("cover.pdf", "cover page"), ("notes.pdf", "notes to teams")):
    s = src("mausa-1998", "http://icpc.baylor.edu/past/icpc99/Regionals/MAUSA98/" + f)
    if s and s["roles"] == ["problemset"]:
        s["roles"] = ["report"]; s.pop("contains", None); s["scope"] = scope; touched.add("mausa-1998"); n += 1
s = src("rmc-2003", "https://org.coloradomesa.edu/~wmacevoy/rmrc/2003/problems/prob1/statement.pdf")
if s and not s.get("problem"):
    s["problem"] = "1"; touched.add("rmc-2003"); n += 1
s = src("tehran-2003", "https://icpc.ir/2003/problems.html")
if s and s["roles"] == ["web"]:
    s["roles"] = ["problemset"]; s["contains"] = ["statement"]; touched.add("tehran-2003"); n += 1
for sid in sorted({where[c] for c in touched}):
    cat.dump_series(sid, series[sid], TOOL)
sets = cat.load_sets()
for sid, add, why in (
        ("ncna-2013", {"D": "p-8cf7a536", "F": "p-b54c6107", "H": "p-802d542c"},
         "letters D, F and H from the repo's status.yaml (2026-12-12)"),
        ("central-america-2003", None, "letters 1-7: the organisers' files Prog1.doc to Prog7.doc, in the set's order (2026-12-12)")):
    d = sets[sid]; e = d["contests"][0]
    lt = e.setdefault("letters", {})
    if add is None:
        add = {str(i + 1): p["id"] for i, p in enumerate(d["problems"])}
    new = {k: v for k, v in add.items() if k not in lt and v not in lt.values()}
    if new:
        lt.update(new); e["letters"] = dict(sorted(lt.items(), key=lambda kv: (len(kv[0]), kv[0])))
        d.setdefault("provenance", []).append(why)
        (ROOT / "problemsets" / f"{sid}.yaml").write_text(mp.dump_set(d)); n += len(new)
print(n, "changes;", sorted(touched))
