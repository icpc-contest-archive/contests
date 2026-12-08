#!/usr/bin/env python3
"""taiwan-1999 had eight problems, A-H (ruling 2026-12-09).

The regional's folder on the Baylor site holds one input file per problem, Pa.txt to PH.txt (our copy:
archive/taiwan/taiwan-1999/website/2026-10-20-wayback-1d98ed31). The problem set PDF is held only as
its first 11,387 of 74,390 bytes, which gave the name of A and nothing more.
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
import merge_problemsets as M  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LINE = ("count 8 (A-H): the regional's folder http://acm.baylor.edu/past/icpc2000/regionals/Taipei99/ holds one input "
        "file per problem, Pa.txt to PH.txt (our copy taiwan/taiwan-1999/website/2026-10-20-wayback-1d98ed31); the "
        "problem set PDF is held only as its first 11,387 of 74,390 bytes, so only A is named (ruling 2026-12-09)")

path = ROOT / "problemsets" / "taiwan-1999.yaml"
s = yaml.safe_load(path.read_text())
s["count"] = 8
if LINE not in s["provenance"]:
    s["provenance"].append(LINE)
path.write_text(M.dump_set(s))
