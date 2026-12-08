#!/usr/bin/env python3
"""The 96 documents the hub sweep of 2026-12-04 added, read on 2026-12-08 (77 have a copy).

  - 17 came off brazil-first-phase-2015, -2016 and -2017: they sit under hist/<year>/resultados/, the
    Brazilian final's folder, and are test-set listings, run lists, statistics and clarification
    lists, not results of the first phase (the sweep's pattern was too wide).
  - 9 came off acpc-2004 to -2012: the scoreboard pages of acmacpc.org are empty in the only
    snapshots there are (a page frame with no content); empty sources are dropped (ruling 2026-12-06).
  - 9 got the role they have; the rest keep theirs. Every one that was read says so in its note.
Idempotent. Usage: python3 tools/apply_hub_read_2026_12_08.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_hub_read_2026_12_08.py"
ROLE = {  # url fragment -> (roles, scope or None, what the copy shows)
    "uploads/2014/07/results03.pdf": (["standings"], None, "rank, solved count, the letters solved, time and members; no per-problem times"),
    "uploads/2014/07/Results08.pdf": (["standings"], None, "rank, team, solved and time"),
    "uploads/2014/07/Results09.pdf": (["standings"], None, "a list of the teams with problems solved and minutes"),
    "acm_contest/SP_Results_2001.html": (["rankings"], "top 10", "the champions, the regional top 10 and links to the full standings"),
    "resultados18/resultadoslatam.pdf": (["scoreboard"], "Latin America", "the BOCA scoreboard 'ICPC LATAM 2018', printed 11/11/2018"),
    "chu/2003/results1.html": (["scoreboard"], "Day 1", "round 1 of the 7th Ural Championship, 23 April 2003, Chelyabinsk: per-problem table"),
    "chu/2003/results2.html": (["scoreboard"], "Day 2", "round 2 of the 7th Ural Championship: per-problem table"),
    "resultados/belohorizonte/PAGE/index_maratona.html": (["report"], "belohorizonte", "a short report of the site's contest, no scoreboard"),
    "resultados/ribeiraopreto/final.txt": (["rankings"], "ribeiraopreto", "one line: one team's result"),
}
NOTE = {
    "resultados/belohorizonte/score.doc": "a Word file, not opened",
    "resultados/campinas/Campinas_20092008.xls": "an Excel file, not opened",
    "icpc-dhaka-regional-site-2023/standings": "our copy is the judge's empty script shell; the board needs a browser",
}


def main() -> int:
    added = json.loads((ROOT / "data" / "hub-pages-2026-12-04.json").read_text())["added"]
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    rp = ROOT / "data" / "removed-sources.json"
    removed = json.loads(rp.read_text())
    touched, n = set(), {"removed": 0, "role": 0, "read": 0}
    for r in added:
        c = byid[r["contest"]]
        s = cat.find_source(c, r["url"])
        if s is None:
            continue
        cid, url = c["id"], s["url"]
        drop = None
        if re.match(r"brazil-first-phase-201[567]$", cid):
            drop = "a file of the Brazilian final's results folder (hist/<year>/resultados/), not a result of the first phase"
        elif re.match(r"acpc-20(0[4-9]|1[0-2])$", cid) and "/scoreboard" in url:
            drop = "the page is empty in the only snapshots there are (ruling 2026-12-06: empty sources are dropped)"
        if drop:
            c["sources"].remove(s)
            c.setdefault("provenance", []).append(f"removed {url} (added by the hub sweep of 2026-12-04): {drop} (read 2026-12-08)")
            removed.setdefault(cid, [])
            if url not in removed[cid]:
                removed[cid].append(url)
            touched.add(where[cid]); n["removed"] += 1
            continue
        if "not read yet" not in (s.get("note") or ""):
            continue
        has_copy = bool(s.get("archived")) or r.get("_crawl")
        frag = next((k for k in ROLE if k in url), None)
        extra = next((v for k, v in NOTE.items() if k in url), None)
        if frag:
            roles, scope, what = ROLE[frag]
            if s["roles"] != roles:
                c.setdefault("provenance", []).append(f"{url} was {'/'.join(s['roles'])}, now {'/'.join(roles)}: {what} (read 2026-12-08)")
                s["roles"] = roles; n["role"] += 1
            if scope:
                s["scope"] = scope
            s["note"] = s["note"].replace("not read yet (added 2026-12-04)", f"read 2026-12-08: {what}")
        elif extra:
            s["note"] = s["note"].replace("not read yet (added 2026-12-04)", f"added 2026-12-04; {extra}")
        elif url in READ:
            s["note"] = s["note"].replace("not read yet (added 2026-12-04)", "read 2026-12-08: the results it was added as")
        else:
            continue
        touched.add(where[cid]); n["read"] += 1
    rp.write_text(json.dumps(removed, indent=1, ensure_ascii=False) + "\n")
    for sid in sorted(touched):
        for c in series[sid]["contests"]:
            cat.normalise_contest(c)
        cat.dump_series(sid, series[sid], TOOL)
    print(n, len(touched), "series files")
    return 0


READ = set(json.loads((ROOT / "data" / "hub-pages-2026-12-08-read.json").read_text()))

if __name__ == "__main__":
    raise SystemExit(main())
