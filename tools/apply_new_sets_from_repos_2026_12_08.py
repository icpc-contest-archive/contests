#!/usr/bin/env python3
"""Problem sets for 50 contests that had none in the catalogue although the problem archive holds their
material, 2026-12-08 (reports/catalogue-vs-problem-repos-scan-2026-12-08.md;
data/new-sets-from-repos-2026-12-08.yaml).

Each contest gets a set of its own id and `problems: {set: <id>}`. Where the archive has a repo of that id,
the set's problems, letters and count are read off the repo's status.yaml; where it has only a file in
statement-only, the set is made without a problem list. `repo:` and the holdings are then set by
tools/apply_repo_holdings_2026_12_08.py, which this tool runs at the end. A set that exists is left alone.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_new_sets_from_repos_2026_12_08.py
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_new_sets_from_repos_2026_12_08.py"


def pid(u: str) -> str:
    return "p-" + hashlib.sha1(u.lower().encode()).hexdigest()[:8]


def main() -> int:
    data = yaml.safe_load((ROOT / "data" / "new-sets-from-repos-2026-12-08.yaml").read_text())
    series = load_series()
    touched = set()
    n = 0
    for sid, e in data.items():
        f = ROOT / "problemsets" / f"{sid}.yaml"
        if not f.exists():
            doc = {"id": sid, "contests": [{"contest": sid}]}
            rows = e.get("problems") or []
            if rows:
                doc["count"] = len(rows)
                doc["contests"][0]["letters"] = {r["label"]: pid(r["uuid"]) for r in rows}
                doc["problems"] = [{"id": pid(r["uuid"]), "uuid": r["uuid"], "name": r["name"], "short_name": r["short_name"]} for r in rows]
                doc["provenance"] = [f"set made 2026-12-08: problems, letters and count read off icpc-problem-archive/{sid}/status.yaml; new UUIDs"]
            elif e["held"] == "repo":
                doc["provenance"] = [f"set made 2026-12-08: the archive has the repo icpc-problem-archive/{sid}, whose status.yaml lists no problems yet"]
            else:
                doc["provenance"] = [f"set made 2026-12-08: the archive holds the statement as icpc-problem-archive/statement-only/{sid}; problems not read yet"]
            f.write_text(dump_set(doc))
            n += 1
        for c in series[e["series"]]["contests"]:
            if c["id"] == sid and not c.get("problems"):
                c["problems"] = {"set": sid}
                touched.add(e["series"])
    for s in sorted(touched):
        dump_series(s, series[s], TOOL)
    print(f"{n} sets made; {len(touched)} series files changed")
    import apply_repo_holdings_2026_12_08 as holdings
    sys.argv = sys.argv[:1]
    return holdings.main()


if __name__ == "__main__":
    sys.exit(main())
