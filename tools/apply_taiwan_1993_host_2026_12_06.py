#!/usr/bin/env python3
"""taiwan-1993: the host is in the invitation we now hold (soc.culture.china, 9 Sep 1993): the 1993
Far East Regional was to be held on 24 November 1993 with National Tsing Hua University, Hsinchu, as
host (Cheng-Ming Weng, Host Area Chair). One source, written before the contest, so the place is not
confirmed. Adds the location tw-hsinchu-nthu.

Usage: python3 tools/apply_taiwan_1993_host_2026_12_06.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402

LOC = """- id: tw-hsinchu-nthu
  name: National Tsing Hua University
  type: institution
  parent: tw-hsinchu
  aliases:
  - NTHU
  - National Tsing-Hua University
"""
NOTE = ("location National Tsing Hua University, Hsinchu (was '(host not recovered)'): the invitation and call "
        "for participation posted to soc.culture.china on 9 Sep 1993 names National Tsing-Hua University, Hsinchu, "
        "as host of the contest of 24 November 1993 (https://groups.google.com/g/soc.culture.china/c/Z31LkzGJNTg); "
        "one source, written before the contest, so the place is not confirmed (2026-12-06)")


def main() -> int:
    lp = ROOT / "locations.yaml"
    t = lp.read_text()
    if "- id: tw-hsinchu-nthu\n" not in t:
        anchor = "- id: tw-hualien-city\n"
        assert t.count(anchor) == 1
        lp.write_text(t.replace(anchor, LOC + anchor))
        print("locations.yaml: + tw-hsinchu-nthu")
    doc = load_series()["taiwan"]
    c = next(c for c in doc["contests"] if c["id"] == "taiwan-1993")
    if c.get("sites"):
        print("taiwan-1993: already has a site")
        return 0
    new = {}
    for k, v in c.items():        # `sites` goes right after `location`, as elsewhere in the file
        new[k] = "National Tsing Hua University, Hsinchu" if k == "location" else v
        if k == "location":
            new["sites"] = [{"location": "tw-hsinchu-nthu"}]
    new.setdefault("provenance", []).append(NOTE)
    c.clear()
    c.update(new)
    dump_series("taiwan", doc, "apply_taiwan_1993_host_2026_12_06.py")
    print("taiwan-1993: location National Tsing Hua University, Hsinchu")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
