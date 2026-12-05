#!/usr/bin/env python3
"""Four Usenet posts filed as `web` are announcements, not the organisers' sites: role `report`
(ruling 2026-12-05, which also widens `report` to announcements made before a contest: a call for
participation, an invitation, a notice of rules). taiwan-1993 also gets the Google Groups address
of its post as a `report` source: the newsgroup mbox of the Internet Archive does not hold the
message, Google Groups shows it whole.

Usage: python3 tools/apply_usenet_reports_2026_12_05.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import add_source, dump_series, load_series  # noqa: E402

POSTS = {"wf-1991", "erc-1990", "ecna-1989", "taiwan-1993"}
GG = "https://groups.google.com/g/soc.culture.china/c/Z31LkzGJNTg"


def main() -> int:
    for sid, doc in load_series().items():
        changed = False
        for c in doc["contests"]:
            if c["id"] not in POSTS:
                continue
            for s in c.get("sources") or []:
                if "usenetarchives.com/view.php" in s["url"] and s["roles"] == ["web"]:
                    s["roles"] = ["report"]
                    print(f"{c['id']}: web -> report  {s['url'][:70]}")
                    changed = True
            if c["id"] == "taiwan-1993":
                _s, ch = add_source(c, GG, "report")
                if ch:
                    print(f"taiwan-1993: + report {GG}")
                    changed = True
        if changed:
            dump_series(sid, doc, "apply_usenet_reports_2026_12_05.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
