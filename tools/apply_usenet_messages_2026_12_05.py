#!/usr/bin/env python3
"""List the Usenet messages the archive now holds on their usenetarchives.com sources.

../archive/tools/usenet_from_mbox.py took the messages out of the Internet Archive's newsgroup
mboxes (report: ../archive/reports/usenet-from-mbox-2026-12-05.json). This adds each capture to
`archived` of the source at that address; the page shells held before stay listed and carry a
content caveat in the archive index, so they no longer count as copies.

Usage: python3 tools/apply_usenet_messages_2026_12_05.py [--dry-run]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import add_archived, dump_series, find_source, load_series  # noqa: E402


def main() -> int:
    dry = "--dry-run" in sys.argv
    rep = json.loads((ROOT.parent / "archive" / "reports" / "usenet-from-mbox-2026-12-05.json").read_text())
    want = {(r["contest"], r["url"]): r["path"] for r in rep["sources"] if r["path"]}
    n = 0
    for sid, doc in load_series().items():
        changed = False
        for c in doc["contests"]:
            for (cid, url), path in want.items():
                if cid != c["id"]:
                    continue
                s = find_source(c, url)
                if s is None:
                    print(f"{cid}: no source at {url}")
                elif add_archived(s, path):
                    print(f"{cid}: {path}")
                    changed, n = True, n + 1
        if changed and not dry:
            dump_series(sid, doc, "apply_usenet_messages_2026_12_05.py")
    print(f"{n} captures added")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
