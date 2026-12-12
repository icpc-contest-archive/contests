#!/usr/bin/env python3
"""Problem lists of the Caribbean National Contests 2011, 2012 and 2013 (Fredrik, 2026-12-12: "continue").

Read the same way as the Local Contests (tools/apply_caribbean_local_problems_2026_12_10.py): the column
headers of the contests' standings on the Caribbean Online Judge (COJ, closed), from the Wayback Machine's copies
(data/coj-caribbean-national-2026-12-12.json). Each header cell carries the letter, the title and COJ's problem id.

- 2011 and 2012: COJ 1118 and 1186, titled "(CUB)": the Cuban contest. The other countries' contests are not
  in the Wayback Machine, and the 2012 Local Contests show that sites could letter the same problems in their
  own order, so the letters carry a note that they are the Cuban contest's. The standings become scoreboard
  sources with as_of.
- 2013: COJ 1290, "(Real contest)", already the contest's scoreboard source.
- COJ judge links where the Wayback Machine holds the problem page (4 of 27).
- Same titles elsewhere, kept as different problems: Invasion (2012; COJ names its author, Ray Williams Robinson
  Valiente, added 2012-10-12, so not ctuo-2011's), Bridge and Connecting Cities (2013; no statement held).

Idempotent: a second run changes nothing.

    python3 tools/apply_caribbean_national_problems_2026_12_12.py
"""
from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_gran_premio_lists_2026_12_09 import pid, short  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_caribbean_national_problems_2026_12_12.py"
PS = ROOT / "problemsets"
DATA = json.loads((ROOT / "data" / "coj-caribbean-national-2026-12-12.json").read_text())
WB = "https://web.archive.org/web/{ts}/{u}"


def main() -> int:
    series = load_series()
    nat = {c["id"]: c for c in series["caribbean-national"]["contests"]}
    done, changed = [], False
    for c in DATA["coj"]:
        cid = c["contest"]
        cuban = "(CUB)" in c["coj_title"]
        if not (PS / f"{cid}.yaml").exists():
            rows, letters = [], {}
            for p in c["problems"]:
                u = str(uuid.uuid4())
                row = {"id": pid(u), "uuid": u, "name": p["title"], "short_name": short(p["title"])}
                if "page" in p:
                    row["judges"] = [{"judge": "coj", "url": p["page"]["url"], "id": p["pid"], "as_of": p["page"]["as_of"]}]
                rows.append(row)
                letters[p["letter"]] = row["id"]
            assert len({r["short_name"] for r in rows}) == len(rows), cid
            entry = {"contest": cid, "letters": letters}
            if cuban:
                entry["note"] = (f"the letters of the Cuban contest, COJ {c['cid']} ('{c['coj_title']}'); the other "
                                 f"countries' contests are not known")
            (PS / f"{cid}.yaml").write_text(dump_set({
                "id": cid, "count": len(rows), "statement": "none", "data": "none", "solutions": "none", "package": "none",
                "contests": [entry], "problems": rows, "provenance": [
                    f"problems, letters and titles from the column headers of COJ's standings of contest {c['cid']} "
                    f"('{c['coj_title']}', {WB.format(ts=c['snapshot'], u=c['url'])}), read 2026-12-12; COJ judge links where "
                    f"the Wayback Machine holds the problem's page; short names made from the titles; new UUIDs ({TOOL})"]}))
            done.append(cid)
        e = nat[cid]
        if (e.get("problems") or {}).get("set") != cid:
            e["problems"] = {"set": cid}
            changed = True
        if not any(s["url"] == c["url"] for s in e.get("sources") or []):
            e.setdefault("sources", []).append({
                "url": c["url"], "roles": ["scoreboard"], "as_of": c["snapshot"],
                "note": f"COJ's standings of '{c['coj_title']}' (COJ contest {c['cid']}), Wayback Machine copy; read 2026-12-12"})
            changed = True
        line = f"problem list added 2026-12-12 ({TOOL})"
        if line not in (e.get("provenance") or []):
            e.setdefault("provenance", []).append(line)
            changed = True
    if changed:
        dump_series("caribbean-national", series["caribbean-national"], TOOL)
        done.append("series/caribbean-national")
    print("changed:", ", ".join(done) or "nothing")
    return 0


if __name__ == "__main__":
    sys.exit(main())
