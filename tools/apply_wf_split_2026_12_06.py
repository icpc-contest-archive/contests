#!/usr/bin/env python3
"""World Finals 1978-2000 split, 2026-12-06.

icpc-problem-archive/wf-1978-2000 was split into one repo per set (wf-1978 ... wf-2000). This points each
set at its own repo and syncs its problem list with the repo's status.yaml, whose labels and names were
checked against the statement: problems the catalogue lacked are added, a wrong name is corrected, the
letter map is filled in, and problems the statement marks as not used are taken out of the set.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_wf_split_2026_12_06.py
"""
from __future__ import annotations

import hashlib
import os
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set, norm  # noqa: E402

PS = ROOT / "problemsets"
ARCHIVE = Path(os.environ.get("ICPC_PROBLEM_ARCHIVE", Path.home() / "GitHub" / "icpc-problem-archive"))
NOTE = "(World Finals split 2026-12-06)"


def main() -> int:
    for year in range(1978, 2001):
        sid = f"wf-{year}"
        repo = ARCHIVE / sid
        status = yaml.safe_load((repo / "status.yaml").read_text())
        f = PS / f"{sid}.yaml"
        s = yaml.safe_load(f.read_text())
        if any(NOTE in p for p in s.get("provenance") or []):
            continue
        s["repo"] = f"icpc-problem-archive/{sid}"
        probs = s.get("problems") or []
        said = []

        def find(entry, uuid):
            for p in probs:
                if uuid and str(p.get("uuid", "")).lower() == uuid:
                    return p
            for p in probs:
                if norm(p["name"]) == norm(str(entry["name"])):
                    if uuid and p.get("uuid"):  # the catalogue's uuid is kept; the difference is reported
                        print(f"  {sid}: {p['name']}: catalogue uuid {p['uuid']}, package uuid {uuid}")
                    return p
            return None

        def uuid_of(entry):
            py = repo / "problems" / entry["short_name"] / "problem.yaml"
            u = (yaml.safe_load(py.read_text()) or {}).get("uuid") if py.is_file() else None
            return str(u).lower() if u else None

        letters, ordered = {}, []
        for e in status.get("problems") or []:
            u = uuid_of(e)
            p = find(e, u)
            if p is None:
                p = {"id": "p-" + hashlib.sha1((u or f"{sid}|{e['label']}|{e['name']}").encode()).hexdigest()[:8]}
                if u:
                    p["uuid"] = u
                p["name"] = str(e["name"])
                said.append(f"added {p['name']}")
            elif norm(p["name"]) != norm(str(e["name"])):
                said.append(f"{p['name']} corrected to {e['name']}")
                p["name"] = str(e["name"])
            ordered.append(p)
            if not str(e["label"]).startswith("?"):
                letters[str(e["label"])] = p["id"]
        unused = [find(e, uuid_of(e)) for e in status.get("unused-problems") or []]
        unused = [p for p in unused if p is not None]
        for p in unused:
            said.append(f"{p['name']} taken out (marked not used in the statement)")
        rest = [p for p in probs if p not in ordered and p not in unused]
        if rest:
            sys.exit(f"{sid}: catalogue problems not in the repo: {[p['name'] for p in rest]}")
        s["problems"] = ordered
        if unused:
            s["count"] = len(ordered)
        c = s["contests"][0]
        old = c.get("letters") if isinstance(c.get("letters"), dict) else {}
        if letters and letters != old:
            c["letters"] = letters
            said.append("letters from the statement")
        if isinstance(c.get("letters"), dict) and s.get("letters") == "unknown":
            del s["letters"]
        if s.get("complete") is False and len(ordered) == s.get("count"):
            del s["complete"]
        s.setdefault("provenance", []).append(
            f"repo icpc-problem-archive/{sid}, split out of wf-1978-2000; problem list synced with its status.yaml"
            + (": " + "; ".join(said) if said else "") + f" {NOTE}")
        f.write_text(dump_set(s))
        print(sid, "|", "; ".join(said) or "repo only")
    return 0


if __name__ == "__main__":
    sys.exit(main())
