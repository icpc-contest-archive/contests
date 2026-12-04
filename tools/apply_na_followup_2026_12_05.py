#!/usr/bin/env python3
"""North America import, follow-up: the mcpc-1992 set (seven problems, scans in the repo) and the
Kattis short names of two mcpc-2015 problems (acm, lineup). Safe to run twice."""
import hashlib, sys
from pathlib import Path
import yaml
sys.path.insert(0, str(Path(__file__).parent))
from merge_problemsets import dump_set
from catalogue import load_series, dump_series

ROOT = Path(__file__).resolve().parent.parent
SETS = ROOT / "problemsets"



def pid(u): return "p-" + hashlib.sha1(u.encode()).hexdigest()[:8]


def main():
    rows = yaml.safe_load((ROOT / "data" / "mcpc-1992-2026-12-05.yaml").read_text())
    f = SETS / "mcpc-1992.yaml"
    doc = {"id": "mcpc-1992", "repo": "icpc-problem-archive/mcpc-1992", "count": 7, "complete": True,
           "statement": "full", "data": "full", "solutions": "full", "package": "none",
           "contests": [{"contest": "mcpc-1992", "letters": {str(r["label"]): pid(r["uuid"]) for r in rows}}],
           "problems": [{"id": pid(r["uuid"]), "uuid": r["uuid"], "name": r["name"], "short_name": r["short_name"]}
                        for r in rows],
           "notes": "Problems were numbered 1 to 7. Statements, judges' data and solutions are held as scans "
                    "of paper only (icpc/mcna, archive/1992); there is no input scan for problem 1."}
    f.write_text(dump_set(doc))

    f = SETS / "mcpc-2015.yaml"
    doc = yaml.safe_load(f.read_text())
    for p in doc["problems"]:
        sn = {"602de786-a291-478d-bd28-59ce3ece4dfb": "acm", "07ad0f96-cafa-478b-b36e-51cb58426b65": "lineup"}.get(p.get("uuid"))
        if sn: p["short_name"] = sn
    f.write_text(dump_set(doc))

    s = load_series()["mcpc"]
    for c in s["contests"]:
        if c["id"] == "mcpc-1992": c["problems"] = {"set": "mcpc-1992"}
    dump_series("mcpc", s, "apply_na_followup_2026_12_05.py")


if __name__ == "__main__":
    main()
