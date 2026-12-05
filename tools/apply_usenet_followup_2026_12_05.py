#!/usr/bin/env python3
"""ecna-1992: the comp.org.acm post of 24 Nov 1992 is a participant naming the teams that advance
(Waterloo and Oberlin), not standings and not the organisers' site: roles `teams`, scope
"teams advancing" (ruling 2026-12-05, read from the message now held).

Usage: python3 tools/apply_usenet_followup_2026_12_05.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, find_source, load_series  # noqa: E402

URL = "https://usenetarchives.com/view.php?id=comp.org.acm&mid=PDkyMzI5LjE0MTEwM0lPMTE0MTJATUFJTkUuTUFJTkUuRURVPg"


def main() -> int:
    doc = load_series()["ecna"]
    c = next(c for c in doc["contests"] if c["id"] == "ecna-1992")
    s = find_source(c, URL)
    if s["roles"] == ["teams"]:
        print("already done")
        return 0
    print(f"ecna-1992: {s['roles']} -> ['teams'], scope teams advancing")
    s["roles"] = ["teams"]
    s["scope"] = "teams advancing"
    dump_series("ecna", doc, "apply_usenet_followup_2026_12_05.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
