#!/usr/bin/env python3
"""The last far-from-time source after the bake of 2026-12-09.

brazil-first-phase-2022's scorelatam board: the Wayback snapshot its as_of names is held only cut at
1 MiB, and that MiB is byte for byte our live copy of 2026-09-04 (scorelatam serves the same board), so
as_of moves to the live copy, as the other board sites did (apply_far_from_time_2026_12_09.py).

Usage: python3 tools/apply_far_last_2026_12_09.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_far_last_2026_12_09.py"
CID, URL, OLD, NEW = ("brazil-first-phase-2022", "https://scorelatam.naquadah.com.br/subbr-2022/",
                      "20231208130809", "20260904102710")
PATH = "brazil/brazil-2022/scoreboard/20260904-live-b83894e0/page.html"
NOTE = (f"as_of moved 2026-12-09 from {OLD} (held only cut at 1 MiB, the same bytes as our live copy) "
        "to the live copy: the board site serves the same board")


def main() -> int:
    doc = cat.load_series()["brazil-first-phase"]
    n = 0
    for c in doc["contests"]:
        if c["id"] != CID:
            continue
        for s in c.get("sources") or []:
            if s["url"] == URL and s.get("as_of") == OLD:
                s["as_of"] = NEW
                arch = s.get("archived") or []
                s["archived"] = [PATH] + [p for p in arch if p != PATH]
                s["note"] = f"{s['note']}; {NOTE}" if s.get("note") else NOTE
                n += 1
    if n:
        cat.dump_series("brazil-first-phase", doc, TOOL)
    print(n, "re-pinned")
    return 0


if __name__ == "__main__":
    sys.exit(main())
