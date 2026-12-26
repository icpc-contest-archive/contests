#!/usr/bin/env python3
"""The 53 pairs of data/possible-same-problems-2026-12-25.json, ruled on by Fredrik on 2026-12-25: 50 are one problem, 2 are not, and Classy is kept apart for its formats.

  - 7 are shared by regionals of the same day: one problem id on every row (the row with a UUID keeps its id);
  - 29 are contest problems used again as practice problems, 10 were used again in the South Central USA scripting contest
    and 4 in a contest years later: the later rows get the earliest set's id (the old id an alias) and `reused_from`;
  - Model Rocket Height (gny-2005 / gny-2007) and Simple Collatz Sequence (gny-2019 / gny-2021) are different tasks.
Each pair gets its `ruling` in the data file; tools/apply_repo_packages_2026_12_25.py waits only for pairs without one, so
run it after this to give the problems their short names and UUIDs. Rows of one id are made to agree (judge links, other
titles, aliases), as tools/unify_shared_problems.py does. A second run changes nothing.

    python3 tools/apply_same_problems_2026_12_25.py [--write]
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import merge_problemsets as M  # noqa: E402
from catalogue import load_non_mainline, load_series, load_sets  # noqa: E402

LIST = ROOT / "data" / "possible-same-problems-2026-12-25.json"
DIFFERENT = {
    "modelrocketheight": "different: gny-2005 finds the height by the geodesic method, gny-2007 by the vertical line method",
    "classy": "separate: the same task, but rmc-2015 has another input and output format than pacnw-2015 and seusa-2015 (first merged, split again the same day)",
    "simplecollatzsequence": "different: gny-2019 asks for the steps from n, gny-2021 how many numbers take m steps",
}
NOTE = "the same problem in several sets has one id (53 pairs ruled on 2026-12-25; tools/apply_same_problems_2026_12_25.py)"
SECS = ("problems", "unused", "practice")


def main() -> int:
    write = "--write" in sys.argv
    sets = load_sets()
    contests = {c["id"]: c for d in load_series().values() for c in d["contests"]}
    for c in load_non_mainline():
        contests.setdefault(c["id"], c)

    def first(sid: str) -> str:
        ds = [str(contests[e["contest"]].get("date") or "") for e in sets[sid]["contests"] if e["contest"] in contests]
        return min([d for d in ds if d] or [sid.rsplit("-", 1)[-1] + "-99"])

    def rows(ids):
        return [(s, sec, p) for s, d in sets.items() for sec in SECS for p in d.get(sec) or [] if p["id"] in ids]

    doc = json.loads(LIST.read_text())
    changed, kinds = set(), Counter()
    for q in doc["pairs"]:
        w = q["short_name"]
        if w in DIFFERENT:
            q["ruling"] = DIFFERENT[w]
            kinds["different"] += 1
            continue
        if str(q.get("ruling") or "").startswith("same"):   # done; later rulings may have moved the origin on
            kinds["done"] += 1
            continue
        rs = rows(set(q["ids"]))
        if not rs:
            sys.exit(f"{w}: no rows")
        contest_rows = sorted((r for r in rs if r[1] == "problems"), key=lambda r: (first(r[0]), r[0]))
        origin = contest_rows[0]
        same_day = {r[0] for r in rs if first(r[0]) == first(origin[0]) and r[1] == "problems"}
        kind = "same day" if len(same_day) == len({r[0] for r in rs}) else "practice" if all(r[1] == "practice" for r in rs if r[0] not in same_day) else "later contest"
        kinds[kind] += 1
        q["ruling"] = "same: " + kind
        keep = next((r[2]["id"] for r in contest_rows if r[0] in same_day and r[2].get("uuid")), origin[2]["id"])
        old = {i for i in q["ids"] if i != keep}
        alias = sorted((old | {a for r in rs for a in r[2].get("aliases") or []}) - {keep})
        judges = []
        for _s, _c, p in sorted(rs, key=lambda r: (first(r[0]), r[0])):
            for j in p.get("judges") or []:
                x = next((y for y in judges if (y["judge"], y["url"]) == (j["judge"], j["url"])), None)
                if x is None:
                    judges.append(dict(j))
                else:
                    x.update({k: v for k, v in j.items() if k not in x})
        names = {r[2]["name"] for r in rs} | {n for r in rs for n in r[2].get("other_names") or []}
        uuids = {r[2]["uuid"] for r in rs if r[2].get("uuid")}
        shorts = {r[2]["short_name"] for r in rs if r[2].get("short_name")}
        if len(uuids) > 1 or len(shorts) > 1:
            sys.exit(f"{w}: {uuids} {shorts}")
        for s, _sec, p in rs:
            new = dict(p, id=keep)
            if alias:
                new["aliases"] = alias
            if judges:
                new["judges"] = [dict(j) for j in judges]
            if names - {p["name"]}:
                new["other_names"] = sorted(names - {p["name"]})
            if uuids:
                new["uuid"] = next(iter(uuids))
            if shorts:
                new["short_name"] = next(iter(shorts))
            if s not in same_day:
                new["reused_from"] = {"set": origin[0]}
            if new != p:
                p.clear()
                p.update(new)
                changed.add(s)
            for c in sets[s]["contests"]:
                for lm in [c.get("letters")] + list((c.get("divisions") or {}).values()):
                    if isinstance(lm, dict):
                        for k, v in lm.items():
                            if v in old:
                                lm[k] = keep
                                changed.add(s)
    for s in changed:
        prov = sets[s].setdefault("provenance", [])
        if NOTE not in prov:
            prov.append(NOTE)
    print(dict(kinds), len(changed), "sets changed")
    if write:
        for s in sorted(changed):
            (ROOT / "problemsets" / f"{s}.yaml").write_text(M.dump_set(sets[s]), encoding="utf-8")
        doc["about"] = doc["about"].replace("Not merged and not numbered until ruled on.", "`ruling`: Fredrik, 2026-12-25; a pair without one is not merged and not numbered.")
        LIST.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
