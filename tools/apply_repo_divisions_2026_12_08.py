#!/usr/bin/env python3
"""Division letters for six sets that ran in two divisions, 2026-12-08
(reports/catalogue-vs-problem-repos-scan-2026-12-08.md; data/repo-divisions-2026-12-08.yaml).

The problem repos hold both divisions' problem sets, and their status.yaml gives each problem its letter in
Division 1 and in Division 2. The member contest gets a `divisions` map from that; Division 2 problems the
catalogue lacked are added with new UUIDs; the count becomes the number of distinct problems where the
catalogue's was lower or unknown. A catalogue problem that is in neither division's document keeps its row
and loses its letter. A second run changes nothing.

    python3 tools/apply_repo_divisions_2026_12_08.py
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402

NOTE = "(repo comparison 2026-12-08)"


def pid(u: str) -> str:
    return "p-" + hashlib.sha1(u.lower().encode()).hexdigest()[:8]


def norm(t) -> str:
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())


def main() -> int:
    data = yaml.safe_load((ROOT / "data" / "repo-divisions-2026-12-08.yaml").read_text())
    for sid, rows in data.items():
        f = ROOT / "problemsets" / f"{sid}.yaml"
        doc = yaml.safe_load(f.read_text())
        by = {}
        for p in doc["problems"]:
            for t in (p["name"], *(p.get("other_names") or [])):
                by.setdefault(norm(t), p["id"])
        d1, d2, added = {}, {}, []
        for r in rows:
            i = by.get(norm(r["name"]))
            if not i:
                i = pid(r["uuid"])
                doc["problems"].append({"id": i, "uuid": r["uuid"], "name": r["name"], "short_name": r["short_name"]})
                by[norm(r["name"])] = i
                added.append(r["name"])
            a, b = r["label"].split("/")
            if a != "–":
                d1[a] = i
            if b != "–":
                d2[b] = i
        e = doc["contests"][0]
        lettered = set(d1.values()) | set(d2.values())
        dropped = sorted({p["name"] for p in doc["problems"] if p["id"] not in lettered})
        e.pop("letters", None)
        e.pop("labels", None)
        if e.get("note") == "letters not known for Division 2":
            e.pop("note")
        e["divisions"] = {"Division 1": dict(sorted(d1.items())), "Division 2": dict(sorted(d2.items()))}
        n = len(doc["problems"])
        if not doc.get("count") or doc["count"] < n:
            doc["count"] = n
        if doc["count"] == n and doc.get("complete") is False:
            doc.pop("complete")
        prov = doc.setdefault("provenance", [])
        line = (f"division letters read off icpc-problem-archive/{sid}/status.yaml, which has them from the two divisions' problem sets"
                + (f"; added from the Division 2 set: {', '.join(added)}" if added else "")
                + (f"; in neither division's document, no letter: {', '.join(dropped)}" if dropped else "") + f" {NOTE}")
        if not any(x.startswith("division letters read off") for x in prov):
            prov.append(line)
        new = dump_set(doc)
        if new != f.read_text():
            f.write_text(new)
            print("changed", sid, "count", doc["count"], "listed", n, "added", len(added), "no letter:", dropped)
    return 0




def pacnw_2002() -> None:
    """pacnw-2002: the organisers' statements B to G (held) have D The Tree Movers and F Communication Planning
    for Phobos, the same texts as ncna-2002's (Live Archive 2591, 2593); the Live Archive's own category for the
    contest lists Lost in Space (2607) and Gene Blues (2609) in their place. The two shared problems come in
    with ncna-2002's rows; letters B to G are the statements'; the Live Archive's two stay, without a letter."""
    f = ROOT / "problemsets" / "pacnw-2002.yaml"
    doc = yaml.safe_load(f.read_text())
    donor = yaml.safe_load((ROOT / "problemsets" / "ncna-2002.yaml").read_text())
    have = {p["id"] for p in doc["problems"]}
    for p in donor["problems"]:
        if p["name"] in ("The Tree Movers", "Communication Planning for Phobos") and p["id"] not in have:
            doc["problems"].append({k: v for k, v in p.items() if k != "have"})
    by = {norm(p["name"]): p["id"] for p in doc["problems"]}
    letters = {"B": "WhereNow Vacations", "C": "Poker Dice", "D": "The Tree Movers", "E": "Constrained Circular Permutations",
               "F": "Communication Planning for Phobos", "G": "Change Back"}
    doc["contests"][0]["letters"] = {k: by[norm(v)] for k, v in letters.items()}
    if doc.get("letters") == "unknown":
        doc.pop("letters")
    doc["count"] = max(doc.get("count") or 0, len(doc["problems"]))
    doc["complete"] = False
    doc["statement"] = "partial"   # six statements of the eight problems listed
    doc.setdefault("counts", {})["statement"] = 6
    line = ("letters B to G read off the organisers' statements in icpc-problem-archive/pacnw-2002; D (The Tree Movers) and F "
            "(Communication Planning for Phobos) are ncna-2002's problems, word for word; Lost in Space and Gene Blues are in "
            "the Live Archive's category for this contest but not among statements B to G, and problem A is not held, so they "
            f"have no letter {NOTE}")
    if line not in doc.setdefault("provenance", []):
        doc["provenance"].append(line)
    new = dump_set(doc)
    if new != f.read_text():
        f.write_text(new)
        print("changed pacnw-2002")


if __name__ == "__main__":
    main()
    pacnw_2002()
