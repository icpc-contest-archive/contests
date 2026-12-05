#!/usr/bin/env python3
"""usenetarchives.com answers every fetch with a bot check: a plain fetch gets HTTP 403, and on
2026-12-06 the capture browser was turned away too (the check is never worked around). Ten of its
addresses still said `live` from a browser fetch of 2026-11-22 that brought back only the page shell;
the other five showed "blocked". All fifteen now say the same: the fetch fails (`dead`, shown as
"blocked" from the HTTP 403 evidence in ../archive/reports/url-health-2026-12-06-usenetarchives.json,
which this tool writes). The state is the host's, not checked address by address.

Usage: python3 tools/apply_usenetarchives_blocked_2026_12_06.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402

DAY = "2026-12-06"
NOTE = ("host-wide: usenetarchives.com answers every fetch with a bot check, the capture browser included "
        f"({DAY}); not fetched address by address")


def main() -> int:
    rows = []
    for sid, doc in load_series().items():
        changed = False
        for c in doc["contests"]:
            for s in c.get("sources") or []:
                if "usenetarchives.com/view.php" not in s["url"]:
                    continue
                rows.append({"contest": c["id"], "kind": s["roles"][0], "raw_url": s["url"], "catalogue_url": s["url"],
                             "checked": DAY, "wayback_url": None, "wayback_timestamp": None, "note": NOTE,
                             "state": "dead", "evidence": "HTTP 403 (bot check)"})
                if s.get("url_state") and (s["url_state"] != "dead" or s.get("url_checked") != DAY):
                    print(f"{c['id']}: url_state {s['url_state']} -> dead")
                    s["url_state"], s["url_checked"] = "dead", DAY
                    changed = True
        if changed:
            dump_series(sid, doc, "apply_usenetarchives_blocked_2026_12_06.py")
    out = ROOT.parent / "archive" / "reports" / f"url-health-{DAY}-usenetarchives.json"
    out.write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(rows)} rows -> {out.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
