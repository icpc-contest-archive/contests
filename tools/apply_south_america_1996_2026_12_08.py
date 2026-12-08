#!/usr/bin/env python3
"""south-america-1996: six problems A-F, names unknown (ruling 2026-12-08).

The set listed the seven World Finals 1996 problems, read off probl.pdf. That file is the text of
the finals problems with a note pointing to the finals' page for the figures; it names no contest.
The organisers' page says the contest had six problems and its results table has columns A-F.
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
import merge_problemsets as M  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
URL = "https://maratona.sbc.org.br/hist/1996/probl.pdf"
NOTE = ("the text of the seven World Finals 1996 problems (held 1996-02-17), with a note pointing to the finals' "
        "page for the figures; the organisers' page links it as the booklet (\"Caderno de provas\") but says the "
        "contest had six problems. Not taken as this contest's problem set (ruling 2026-12-08)")


def main() -> int:
    path = ROOT / "problemsets" / "south-america-1996.yaml"
    s = yaml.safe_load(path.read_text())
    s.pop("problems", None)
    s["count"] = 6
    s["contests"] = [{"contest": "south-america-1996", "labels": list("ABCDEF")}]
    s["provenance"] = [
        "count and letters read from the results table on https://maratona.sbc.org.br/hist/1996/index.html "
        "(\"A prova teve 6 problemas\", columns Prob A to Prob F; our copy of 2026-11-15)",
        "the seven names read on 2026-11-15 from our copy of " + URL + " were the World Finals 1996 problems "
        "and are removed: that file names no contest and has seven problems, not six (ruling 2026-12-08)",
    ]
    path.write_text(M.dump_set(s))
    doc = load_series()["south-america"]
    c = next(c for c in doc["contests"] if c["id"] == "south-america-1996")
    src = next(x for x in c["sources"] if x["url"] == URL)
    src["roles"] = ["report"]
    src.pop("contains", None)
    src["note"] = NOTE
    dump_series("south-america", doc, "apply_south_america_1996_2026_12_08.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
