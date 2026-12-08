#!/usr/bin/env python3
"""Problem lists for sets the catalogue listed no problems for, read off the problem repos' status.yaml
(2026-12-08; reports/catalogue-vs-problem-repos-scan-2026-12-08.md). Labels, names, short names and
UUIDs are in data/repo-problem-lists-2026-12-08.yaml. The member contest's `labels` give way to a letter
map. A set that has problems by now is left alone, so a second run changes nothing.

    python3 tools/apply_repo_problem_lists_2026_12_08.py
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402


def pid(u: str) -> str:
    return "p-" + hashlib.sha1(u.lower().encode()).hexdigest()[:8]


def main() -> int:
    data = yaml.safe_load((ROOT / "data" / "repo-problem-lists-2026-12-08.yaml").read_text())
    n = 0
    for sid, rows in data.items():
        f = ROOT / "problemsets" / f"{sid}.yaml"
        doc = yaml.safe_load(f.read_text())
        if doc.get("problems"):
            continue
        if len(doc["contests"]) != 1:
            print(f"{sid}: more than one member contest, left alone")
            continue
        doc["problems"] = [{"id": pid(r["uuid"]), "uuid": r["uuid"], "name": r["name"], "short_name": r["short_name"]} for r in rows]
        e = doc["contests"][0]
        e.pop("labels", None)
        e["letters"] = {r["label"]: pid(r["uuid"]) for r in rows}
        if doc.get("count") and len(rows) < doc["count"]:
            doc["complete"] = False
        if doc.get("letters") == "unknown":
            doc.pop("letters")
        line = f"problem list (labels, titles, short names) read off icpc-problem-archive/{sid}/status.yaml; new UUIDs (2026-12-08)"
        if line not in doc.setdefault("provenance", []):
            doc["provenance"].append(line)
        f.write_text(dump_set(doc))
        n += 1
    print(f"{n} sets got their problem list")
    return 0


if __name__ == "__main__":
    sys.exit(main())
