#!/usr/bin/env python3
"""contest.felk.cvut.cz: the run lists are not the teams' home directories (found 2026-12-10).

Plan b of decision 56 (data/published-documents-2026-12-08b.json, `team_homes`) cited `<edition>/submits.html`
as `web` with the note that it lists the teams' home directories. It does not: submits.html is the run list
(every submission with time, team, problem, language and verdict; no `home/` link), and the home directories
are linked only from `rank.html`. (The plan's `page` for ctuo-2008 is set to null, so its apply tool does not
put the 404 address back.) Here each submits.html source becomes `report` with a note saying what it
is, and the home-directories note moves onto the edition's rank.html source. ctuo-2008's submits.html answers
404 (live and in the site capture of 2026-09-04): it is replaced by the run list at 08prg/submits/index.html
("Seznam odevzdaných řešení", list of submitted solutions); ctuo-2009 and ctuo-2010 get their run lists at
the same kind of address. Idempotent. Usage: python3 tools/fix_felk_run_lists_2026_12_10.py"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "fix_felk_run_lists_2026_12_10.py"
RUNS = "the run list: every submission with its time, team, problem, language and verdict (read 2026-12-10)"
homes = json.loads((ROOT / "data" / "published-documents-2026-12-08b.json").read_text())["team_homes"]
series = cat.load_series()
where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
byid = {c["id"]: c for d in series.values() for c in d["contests"]}
touched, n = set(), {"report": 0, "moved": 0, "replaced": 0, "added": 0}


def home_note(h):
    return (f"the page also lists the teams' home directories with their submissions: {h['archives']} archives "
            f"under {h['folder']} (one per team); the archives are not captured")


for h in homes:
    c = byid[h["contest"]]
    rank = next((x for x in cat.sources(c) if x["url"].rstrip("/").endswith("/rank.html")), None)
    if rank is not None and "home directories" not in (rank.get("note") or ""):
        rank["note"] = ((rank["note"] + "; ") if rank.get("note") else "") + home_note(h)
        n["moved"] += 1; touched.add(where[c["id"]])
    if not h.get("page"):
        continue
    s = cat.find_source(c, h["page"])
    if s is None:
        continue
    if h["contest"] == "ctuo-2008":
        c["sources"] = [x for x in c["sources"] if x is not s]
        c.setdefault("provenance", []).append(
            f"{h['page']} was cited (2026-12-08) as the page of the teams' home directories; it answers 404 live and "
            "in the site capture of 2026-09-04, and was removed; the run list is at 08prg/submits/index.html (2026-12-10)")
        n["replaced"] += 1; touched.add(where[c["id"]])
        continue
    if s["roles"] != ["report"]:
        s["roles"] = ["report"]
        s["note"] = RUNS
        c.setdefault("provenance", []).append(
            f"{h['page']} was cited (2026-12-08) as the page of the teams' home directories; it is the run list "
            "(report); the home directories are linked from rank.html (2026-12-10)")
        n["report"] += 1; touched.add(where[c["id"]])
for cid, ed in (("ctuo-2008", "08prg"), ("ctuo-2009", "09prg"), ("ctuo-2010", "10prg")):
    url = f"https://contest.felk.cvut.cz/{ed}/submits/index.html"
    c = byid[cid]
    if not cat.find_source(c, url):
        cat.add_source(c, url, "report", note=RUNS + "; published on the contest's site, linked from "
                       f"https://contest.felk.cvut.cz/{ed}/ (added 2026-12-10)")
        n["added"] += 1; touched.add(where[cid])
for sid in sorted(touched):
    for c in series[sid]["contests"]:
        cat.normalise_contest(c)
    cat.dump_series(sid, series[sid], TOOL)
print(n)
