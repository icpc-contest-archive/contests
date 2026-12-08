#!/usr/bin/env python3
"""The zibada World Finals boards (wf-2008, wf-2009) point at their rendered copies (2026-12-08).

zibada.guru draws its standings with the page's script from data in the page. Our plain copies hold
the data but show an empty board once published (the bake carries stylesheets, not scripts), so the
two pages were captured as a browser draws them, with a screenshot (archive/topup-zibada-2026-12-08.json,
capture_browser.py --screenshot). The standings data is the same as in the 2023 Wayback copies the
sources pointed at, so the sources now mean the rendered copy (`as_of` its time, listed first).

Usage: python3 tools/apply_zibada_rendered_2026_12_08.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_zibada_rendered_2026_12_08.py"
BOARDS = {"wf-2008": "https://zibada.guru/finals/2008/", "wf-2009": "https://zibada.guru/finals/2009/"}


def main() -> int:
    caps = json.loads((ROOT.parent / "archive" / "index.json").read_text())["captures"]
    for sid, doc in cat.load_series().items():
        changed = False
        for c in doc["contests"]:
            url = BOARDS.get(c["id"])
            if not url:
                continue
            arch_root = ROOT.parent / "archive"
            rendered = sorted((x for x in caps if x["contest"] == c["id"] and x.get("url") == url and not x.get("content_caveat")
                               and "+rendered" in json.loads((arch_root / x["path"]).parent.joinpath("manifest.json").read_text()).get("tool", "")),
                              key=lambda x: x["path"])
            s = cat.find_source(c, url)
            if not rendered or not s:
                print(f"{c['id']}: no rendered copy or no source")
                continue
            r = rendered[-1]
            ts = r["fetched"][:19].replace("-", "").replace(":", "").replace("T", "")
            arch = [r["path"]] + [p for p in s.get("archived") or [] if p != r["path"]]
            if s.get("as_of") != ts or s.get("archived") != arch:
                s["as_of"], s["archived"] = ts, arch
                changed = True
                print(f"{c['id']}: {r['path']} (as_of {ts})")
        if changed:
            cat.dump_series(sid, doc, TOOL)
    return 0


if __name__ == "__main__":
    sys.exit(main())
