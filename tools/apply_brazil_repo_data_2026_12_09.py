#!/usr/bin/env python3
"""Two Brazilian first-phase sets catch up with their repos (2026-12-09, ruling of that day: published
data the repos lack is fetched into the repos).

  - brazil-first-phase-2006: the data of problem F (Copa do Mundo), from copa.zip on the organisers' site,
    is in the repo; all eight problems have data (`data: full`).
  - brazil-first-phase-2026: the inputs, outputs and checkers of all fourteen problems, from
    mdp-br-fp-2026.tar on the organisers' site, are in the repo (`data: full`).
The holdings are read off each repo's status.yaml, as tools/apply_repo_holdings_2026_12_08.py does, for
these two sets only. Idempotent.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_brazil_repo_data_2026_12_09.py
"""
import os
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

ARCHIVE = Path(os.environ.get("ICPC_PROBLEM_ARCHIVE", Path.home() / "GitHub" / "icpc-problem-archive"))
SETS = {"brazil-first-phase-2006": "the data of problem F fetched from the organisers' site",
        "brazil-first-phase-2026": "inputs, outputs and checkers fetched from the organisers' site"}


def main() -> int:
    sets = cat.load_sets()
    for sid, why in SETS.items():
        d = sets[sid]
        st = yaml.safe_load((ARCHIVE / sid / "status.yaml").read_text())
        n = sum(1 for p in st["problems"] if p.get("data"))
        assert n == d["count"] == len(st["problems"]), (sid, n, d["count"])
        if d.get("data") == "full":
            continue
        d["data"] = "full"
        if "counts" in d:
            d["counts"].pop("data", None)
            if not d["counts"]:
                del d["counts"]
        d.setdefault("provenance", []).append(
            f"data: full, read off icpc-problem-archive/{sid}/status.yaml ({why}; 2026-12-09)")
        (ROOT / "problemsets" / f"{sid}.yaml").write_text(dump_set(d))
        print(sid, "data: full")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
