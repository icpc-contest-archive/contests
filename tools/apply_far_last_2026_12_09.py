#!/usr/bin/env python3
"""The last far-from-time source after the bake of 2026-12-09.

brazil-first-phase-2022's and tap-2022's scorelatam board (subbr-2022): the Wayback snapshot its as_of names is held only cut at
1 MiB, and that MiB is byte for byte our live copies (scorelatam serves the same board), so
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
URL, OLD = "https://scorelatam.naquadah.com.br/subbr-2022/", "20231208130809"
PINS = {  # series, contest: the live copy the contest holds (time, path)
    ("brazil-first-phase", "brazil-first-phase-2022"): ("20260904102710", "brazil/brazil-2022/scoreboard/20260904-live-b83894e0/page.html"),
    ("tap", "tap-2022"): ("20261123132228", "tap/tap-2022/scoreboard/20261123-live-b83894e0/page.html"),
}
NOTE = (f"as_of moved 2026-12-09 from {OLD} (held only cut at 1 MiB, the same bytes as our live copy) "
        "to the live copy: the board site serves the same board")


def main() -> int:
    ser = cat.load_series()
    n = 0
    for (sid, cid), (new, path) in PINS.items():
        doc, k = ser[sid], 0
        for c in doc["contests"]:
            if c["id"] != cid:
                continue
            for s in c.get("sources") or []:
                if s["url"] == URL and s.get("as_of") == OLD:
                    s["as_of"] = new
                    arch = s.get("archived") or []
                    s["archived"] = [path] + [p for p in arch if p != path]
                    s["note"] = f"{s['note']}; {NOTE}" if s.get("note") else NOTE
                    k += 1
        if k:
            cat.dump_series(sid, doc, TOOL)
        n += k
    print(n, "re-pinned")
    return 0


if __name__ == "__main__":
    sys.exit(main())
