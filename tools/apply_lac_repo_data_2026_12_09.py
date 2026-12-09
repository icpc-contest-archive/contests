#!/usr/bin/env python3
"""The Latin America Championship sets of 2024 and 2025 catch up with their repos (2026-12-09).

  - lac-2024, lac-2025: the BOCA contest packages (contest-packages.tar on scorelatam.naquadah.com.br/pda24
    and /pda25, fetched live) are in the repos; all twelve problems of each have data (`data: full`).
The holdings are read off each repo's status.yaml, as tools/apply_repo_holdings_2026_12_08.py does, for
these two sets only. Idempotent.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_lac_repo_data_2026_12_09.py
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
SETS = {"lac-2024": "BOCA contest packages fetched from scorelatam.naquadah.com.br/pda24",
        "lac-2025": "BOCA contest packages fetched from scorelatam.naquadah.com.br/pda25"}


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
