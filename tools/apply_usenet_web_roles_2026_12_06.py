#!/usr/bin/env python3
"""Four results posts on Usenet carried `web` beside their results role. A newsgroup post is not the
organisers' site (`web` = a page or site by the organisers or host about the edition): `web` goes,
the results role stays (ruling 2026-12-06, as for the announcements re-roled on 2026-12-05).

Usage: python3 tools/apply_usenet_web_roles_2026_12_06.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402

POSTS = {"seusa-1993", "scusa-1991", "ecna-1994", "socal-1994"}


def main() -> int:
    for sid, doc in load_series().items():
        changed = False
        for c in doc["contests"]:
            if c["id"] not in POSTS:
                continue
            for s in c.get("sources") or []:
                if "usenetarchives.com/view.php" in s["url"] and "web" in s["roles"] and len(s["roles"]) > 1:
                    s["roles"] = [r for r in s["roles"] if r != "web"]
                    print(f"{c['id']}: web dropped, roles {s['roles']}")
                    changed = True
        if changed:
            dump_series(sid, doc, "apply_usenet_web_roles_2026_12_06.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
