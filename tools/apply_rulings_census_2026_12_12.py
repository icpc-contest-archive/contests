#!/usr/bin/env python3
"""Fredrik's rulings of 2026-12-12 on the census remainder. Idempotent.
2. Per Austrin's World Finals "solution sketches" (2011, 2015-2019) are editorials ("Agreed, add them"): an unofficial
   analysis by a World Finals judge, on his personal page (csc.kth.se/~austrin, now per.austrin.se/icpc/).
4. ("Agreed to all") Posters are reports: japan-2013's poster (the census spelled it under r_result.php/). seusa-2015 gets
   the participation report of the Southeast regionals 2003-2015 as a report. Contest-system archives that hold the
   teams' submissions are not sources: brazil-first-phase-2007's bocadb.rar (BOCA database) leaves its contest (the
   bcpc.eu 2012 PC² archive was never added). The SEERC 2020/2021 files on olimp.vntu.edu.ua stay out.
Usage: python3 tools/apply_rulings_census_2026_12_12.py"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "apply_rulings_census_2026_12_12.py"
series = cat.load_series()
where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
byc = {c["id"]: c for d in series.values() for c in d["contests"]}
touched, n = set(), 0
GYM = {"2011": "101175", "2015": "101239", "2016": "101242", "2017": "101471", "2018": "102482", "2019": "102511"}
for y, gym in GYM.items():
    u = f"http{'' if y == '2017' else 's'}://www.csc.kth.se/~austrin/icpc/finals{y}solutions.pdf"
    c = byc[f"wf-{y}"]
    if not cat.find_source(c, u):
        cat.add_source(c, u, "editorial", note="Per Austrin's solution sketches, \"an unofficial analysis\" by a World Finals judge, "
                       f"on his personal page (now per.austrin.se/icpc/); linked from the set's Codeforces gym {gym} "
                       "(Fredrik 2026-12-12: add them) (added 2026-12-12); not read yet")
        touched.add(f"wf-{y}"); n += 1
for cid, u, role, scope, note in (
        ("japan-2013", "http://sparth.u-aizu.ac.jp/icpc2013/images/poster1.pdf", "report", "poster",
         "the poster of ICPC 2013 in Japan (domestic and regional contests), \"Poster\" in the site's menu "
         "(Fredrik 2026-12-12: posters are reports) (added 2026-12-12); not read yet"),
        ("seusa-2015", "http://ser.cs.fit.edu/ser_participation_2003-2015.pdf", "report", "participation 2003-2015",
         "the institutions' participation in the Southeast regionals 2003 to 2015, linked from http://ser.cs.fit.edu/ "
         "(Fredrik 2026-12-12) (added 2026-12-12); not read yet")):
    c = byc[cid]
    if not cat.find_source(c, u):
        cat.add_source(c, u, role, scope=scope, note=note); touched.add(cid); n += 1
BOCA = "https://maratona.sbc.org.br/hist/2007/primeira-fase/res/ftec/bocadb.rar"
c = byc["brazil-first-phase-2007"]
s = cat.find_source(c, BOCA)
if s:
    c["sources"].remove(s)
    c.setdefault("provenance", []).append(f"source removed: {BOCA}: the BOCA database of the contest, with the teams' "
                                          "submissions; contest-system archives with submissions are not sources (Fredrik 2026-12-12)")
    touched.add(c["id"]); n += 1
    rp = ROOT / "data" / "removed-sources.json"
    rs = json.loads(rp.read_text())
    if BOCA not in rs.setdefault(c["id"], []):
        rs[c["id"]].append(BOCA)
        rp.write_text(json.dumps(rs, indent=1, ensure_ascii=False) + "\n")
for sid in sorted({where[x] for x in touched}):
    cat.dump_series(sid, series[sid], TOOL)
print(n, "changes", sorted(touched))
