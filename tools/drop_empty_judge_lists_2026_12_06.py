#!/usr/bin/env python3
"""Online judges' problem lists that list no problems (Fredrik, 2026-12-06: drop them).

1. Kattis answers HTTP 200 for any name under open.kattis.com/problem-sources/, with an empty table
   ("No data found") when no public problem carries that source name. Such a page was cited as a
   contest's problem set, called live by the link check, and held as a copy. Every problem-set source
   on that address whose every held copy shows the empty table and whose live page (fetched today,
   --live) is empty too is taken off its contest and listed in data/removed-sources.json. Nothing of
   it is kept: the name alone says nothing a reader can use.
2. Aizu Online Judge source pages and some CodeChef contest pages are drawn by a script: the held copy
   is the page's frame without the list. The source is right and stays; the copy is marked as not the
   document, so it is neither published nor counted as held, and the address is queued for a rendered
   capture (../archive/topup-replays-2026-12-06.json, for archive/tools/capture_browser.py --screenshot).

Writes ../archive/reports/content-check-2026-12-06.json (the marks; apply with
../archive/tools/apply_content_check.py --marks reports/content-check-2026-12-06.json). Idempotent.

Usage: python3 tools/drop_empty_judge_lists_2026_12_06.py [--live] [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

DAY = "2026-12-06"
TOOL = "drop_empty_judge_lists_2026_12_06.py"
KATTIS = "open.kattis.com/problem-sources/"
EMPTY = f"content check {DAY}: an online judge's list page that lists no problems (Kattis: \"No data found\")"
SHELL = f"content check {DAY}: the page's frame only; its problem list is drawn by a script and is not in this copy"


def body(path: Path) -> str:
    raw = path.read_bytes()
    if raw[:2] == b"\x1f\x8b":
        out = b""
        while raw[:2] == b"\x1f\x8b":
            o = zlib.decompressobj(31)
            out += o.decompress(raw)
            raw = o.unused_data
        raw = out
    return raw.decode("utf-8", "replace")


def kattis_empty(text: str) -> bool:
    return "No data found" in text and not re.search(r'href="/problems/[^"/]+"', text)


def shell(url: str, text: str) -> bool:
    if "onlinejudge.u-aizu.ac.jp/challenges/sources/" in url:
        return "RESOURCE_NOT_EXIST_ERROR" in text or not re.search(
            r"description\.jsp\?id=\d+|/problems/\d+|/challenges/sources/ICPC/Regional/\d+", text)
    if re.match(r"https?://www\.codechef\.com/[A-Z0-9]+/?$", url):
        return not re.search(r"/problems/[A-Z0-9_]+", text)
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true", help="also fetch each empty Kattis page today; one that lists problems now is kept")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    caps: dict = {}
    for c in json.loads((ARCH / "index.json").read_text())["captures"]:
        if (c.get("artifact") or "").startswith("judge-") and (c.get("content_type") or "text/html").startswith("text/html"):
            caps.setdefault((c["contest"], c.get("url")), []).append(c)
    rp = ROOT / "data" / "removed-sources.json"
    removed = json.loads(rp.read_text())
    marks, queue, dropped, kept_live = [], [], [], []
    for sid, doc in cat.load_series().items():
        changed = False
        for c in doc["contests"]:
            keep = []
            for s in c.get("sources") or []:
                u = s["url"]
                mine = [x for x in caps.get((c["id"], u), []) if (ARCH / x["path"]).exists()]
                if KATTIS in u and "problemset" in s["roles"] and mine:
                    texts = {x["path"]: body(ARCH / x["path"]) for x in mine}
                    if all(kattis_empty(t) for t in texts.values()):
                        if args.live:
                            live = subprocess.run(["curl", "-s", "-m", "30", u], capture_output=True).stdout.decode("utf-8", "replace")
                            time.sleep(0.3)
                            if not kattis_empty(live):
                                kept_live.append((c["id"], u))
                                keep.append(s)
                                continue
                        dropped.append((c["id"], u))
                        if u not in removed.setdefault(c["id"], []):
                            removed[c["id"]].append(u)
                        marks += [{"path": p, "contest": c["id"], "url": u, "caveat": EMPTY} for p in texts]
                        changed = True
                        continue
                bad = [x for x in mine if not (x.get("content_caveat") or "") and shell(u, body(ARCH / x["path"]))]
                if bad:
                    marks += [{"path": x["path"], "contest": c["id"], "url": u, "caveat": SHELL} for x in bad]
                good = [x for x in mine if not (x.get("content_caveat") or "") and x not in bad]
                if bad and not good:   # no copy with the list in it: capture it as a browser draws it
                    queue.append({"contest": c["id"], "kind": bad[0]["artifact"], "roles": list(s["roles"]), "url": u, "raw_url": u,
                                  "pivot": str(c.get("date") or "").replace("-", "")})
                keep.append(s)
            if len(keep) != len(c.get("sources") or []):
                c["sources"] = keep
        if changed and not args.dry_run:
            cat.dump_series(sid, doc, TOOL)
    print(f"{len(dropped)} empty Kattis source pages dropped from {len({c for c, _u in dropped})} contests")
    for cid, u in kept_live:
        print(f"  kept, lists problems today: {cid} {u}")
    print(f"{len(queue)} script-drawn pages queued for a rendered capture; {len(marks)} copies marked")
    if args.dry_run:
        return 0
    rp.write_text(json.dumps(removed, indent=1, ensure_ascii=False) + "\n")
    if marks:
        (ARCH / "reports" / f"content-check-{DAY}.json").write_text(
            json.dumps({"generated": DAY, "marks": marks}, indent=1, ensure_ascii=False) + "\n")
    if queue:
        (ARCH / f"topup-replays-{DAY}.json").write_text(
            json.dumps({"generated": DAY, "queue": queue}, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
