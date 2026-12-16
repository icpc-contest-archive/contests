#!/usr/bin/env python3
"""neerc-1996 D: the statement's title is '"DELel" command' (statements/neerc-1996.doc in the repo: 'D. "DELel" command');
the catalogue had UVa's title, 'DEL command', which stays as another name. The statement wins (ruling 2026-12-06).
A second run changes nothing.

    python3 tools/apply_neerc_1996_d_title_2026_12_15.py
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402

f = ROOT / "problemsets" / "neerc-1996.yaml"
doc = yaml.safe_load(f.read_text())
row = next(r for r in doc["problems"] if r["id"] == "p-8da954cb")
if row["name"] != '"DELel" command':
    row["name"] = '"DELel" command'
    on = row.setdefault("other_names", [])
    if "DEL command" not in on:
        on.append("DEL command")
    line = 'problem D titled as in the statement ("DELel" command), UVa\'s "DEL command" kept as another name (2026-12-15)'
    if line not in doc["provenance"]:
        doc["provenance"].append(line)
    f.write_text(dump_set(doc))
