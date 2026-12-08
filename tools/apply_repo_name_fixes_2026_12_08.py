#!/usr/bin/env python3
"""Catalogue fixes from comparing problem lists with the problem repos, 2026-12-08
(reports/catalogue-vs-problem-repos-scan-2026-12-08.md; data/repo-name-fixes-2026-12-08.yaml).

  additions          problems that the set's statement has and the catalogue lacked; label, title and
                     short name as the repo's status.yaml has them, new UUIDs
  renames            a title corrected by the statement (statement wins); where the old title is a
                     real other title (an online judge's), it stays under other_names
  letters_from_repo  sets with no letter map: letters read off the repo's status.yaml, matched by title
                     or short name
  counts             the set's count where the statement has one more problem
A second run changes nothing.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_repo_name_fixes_2026_12_08.py
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402

ARCHIVE = Path(os.environ.get("ICPC_PROBLEM_ARCHIVE", Path.home() / "GitHub" / "icpc-problem-archive"))
NOTE = "(repo comparison 2026-12-08)"


def pid(u: str) -> str:
    return "p-" + hashlib.sha1(u.lower().encode()).hexdigest()[:8]


def norm(t) -> str:
    return re.sub(r"[^a-z0-9а-яё]", "", (t or "").lower())


def main() -> int:
    data = yaml.safe_load((ROOT / "data" / "repo-name-fixes-2026-12-08.yaml").read_text())
    docs: dict[str, dict] = {}

    def load(sid):
        if sid not in docs:
            docs[sid] = yaml.safe_load((ROOT / "problemsets" / f"{sid}.yaml").read_text())
        return docs[sid]

    def prov(doc, line):
        if line not in doc.setdefault("provenance", []):
            doc["provenance"].append(line)

    for r in data["renames"]:
        doc = load(r["set"])
        for p in doc["problems"]:
            if p["name"] == r["old"]:
                p["name"] = r["new"]
                if r.get("keep_old"):
                    on = p.setdefault("other_names", [])
                    if r["old"] not in on:
                        on.append(r["old"])
                prov(doc, f"{r['new']!r} was {r['old']!r}; corrected by the {r['why']} {NOTE}")

    for sid, rows in data["additions"].items():
        doc = load(sid)
        have = {p["id"] for p in doc.get("problems") or []}
        for r in rows:
            if pid(r["uuid"]) in have:
                continue
            doc.setdefault("problems", []).append({"id": pid(r["uuid"]), "uuid": r["uuid"], "name": r["name"], "short_name": r["short_name"]})
            e = doc["contests"][0]
            if isinstance(e.get("letters"), dict):
                e["letters"][r["label"]] = pid(r["uuid"])
                e["letters"] = dict(sorted(e["letters"].items()))
            prov(doc, f"problem {r['label']} ({r['name']}) added: it is in the statement held in icpc-problem-archive/{sid}; new UUID {NOTE}")

    for sid, cnt in data["counts"].items():
        doc = load(sid)
        doc["count"] = cnt

    for sid in data["letters_from_repo"]:
        doc = load(sid)
        e = doc["contests"][0]
        if isinstance(e.get("letters"), dict) and len(e["letters"]) >= len(doc["problems"]):
            continue
        st = yaml.safe_load((ARCHIVE / sid / "status.yaml").read_text())
        by = {}
        for q in st["problems"]:
            by[norm(q["name"])] = str(q["label"])
            by.setdefault("s:" + (q.get("short_name") or ""), str(q["label"]))
        letters = {}
        for title, lab in ((data.get("letter_overrides") or {}).get(sid) or {}).items():
            by[norm(title)] = lab
        for p in doc["problems"]:
            lab = by.get(norm(p["name"])) or by.get("s:" + (p.get("short_name") or "")) or by.get("s:" + norm(p["name"]))
            for o in p.get("other_names") or []:
                lab = lab or by.get(norm(o))
            if lab:
                letters[lab] = p["id"]
        if len(letters) == len(doc["problems"]):
            e.pop("labels", None)
            e["letters"] = dict(sorted(letters.items()))
            if doc.get("letters") == "unknown":
                doc.pop("letters")
            prov(doc, f"letters read off icpc-problem-archive/{sid}/status.yaml {NOTE}")
        else:
            print(f"{sid}: only {len(letters)} of {len(doc['problems'])} letters matched, none set")

    for sid, doc in docs.items():
        n, cnt = len(doc.get("problems") or []), doc.get("count")
        if cnt and n >= cnt and doc.get("complete") is False:
            doc.pop("complete")
        f = ROOT / "problemsets" / f"{sid}.yaml"
        new = dump_set(doc)
        if new != f.read_text():
            f.write_text(new)
            print("changed", sid)
    return 0


if __name__ == "__main__":
    sys.exit(main())
