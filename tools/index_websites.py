#!/usr/bin/env python3
"""Index the archive repo's `website` captures into data/website-index.json.

The private archive repo holds one crawl per contest website under
  <series>/<contest>/website/<capture-id>/site-manifest.json
(see archive/tools/capture_site.py). archive/index.json only lists result
captures, so the site builder needs this separate, small index to know which
contests have an archived website and which snapshot it came from.

Usage: python3 tools/index_websites.py [--archive ../archive]
Writes data/website-index.json (committed; CI builds the site without the
archive checkout). One entry per capture; `primary` marks the capture the
catalogue's "local" link points at (most pages, then latest).
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import sys  # noqa: E402
sys.path.insert(0, str(ROOT / "tools"))
from resources import unwrap  # noqa: E402


def _key(url: str) -> str:
    u = re.sub(r"^[a-z]+://", "", unwrap(url)[0] or "", flags=re.I).lower()
    host, _, rest = u.partition("/")
    return re.sub(r":(80|443)$", "", host).removeprefix("www.") + "/" + rest.rstrip("/")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", default=str(ROOT.parent / "archive"))
    args = ap.parse_args()
    archive = Path(args.archive)
    if not archive.is_dir():
        print(f"no archive checkout at {archive}")
        return 1

    # the not-there audit flags crawls whose front page is a shell/error/login page
    shells: dict[str, str] = {}
    audits = sorted(archive.glob("reports/not-there-audit-*.json"))
    if audits:
        for f in json.loads(audits[-1].read_text())["findings"]:
            if f.get("what") == "site" and set(r.replace("(title)", "") for r in f["reasons"]) & {
                    "husk", "redirect-stub", "login-wall", "parked-domain", "not-found", "forbidden",
                    "http-error-page", "bot-challenge", "under-construction", "placeholder",
                    "seed-not-fetched", "file-missing", "wayback-not-archived", "type-mismatch"}:
                shells[f["path"]] = ", ".join(f["reasons"]) + " — " + f["evidence"][:120]
    # the content check flags crawls that hold nothing about the contest, or another edition
    for cf in sorted(archive.glob("reports/content-check-*.json")):
        for m in json.loads(cf.read_text())["marks"]:
            if "/website/" in m["path"]:
                shells.setdefault(m["path"].split("/files/")[0].rsplit("/site-manifest.json")[0], m["caveat"][:200])
    by_contest: dict[str, list] = defaultdict(list)
    for mf in sorted(archive.glob("*/*/website/*/site-manifest.json")):
        m = json.loads(mf.read_text())
        pages = m.get("pages") or {}
        if m.get("emptied") and not any(pg.get("file") for pg in pages.values()):
            continue    # emptied (archive/tools/trim_host_crawls.py): it held nothing of the contest, it is no website copy
        seed = (m.get("seeds") or [None])[0]
        seed_page = pages.get(seed) if seed else None
        if seed_page is None and pages:     # the seed under another spelling (http/https, www., :80, a slash), else a
            k = _key(seed or "")            # page fetched as a seed, else the first page
            seed = next((u for u, p in pages.items() if p.get("file") and _key(u) == k), None) or next(
                (u for u, p in pages.items() if p.get("file") and (p.get("from") == "seed" or p.get("depth") == 0)),
                next(iter(pages)))
            seed_page = pages[seed]
        html_pages = sum(1 for p in pages.values()
                         if str(p.get("ctype", "")).startswith("text/html"))
        rel = str(mf.parent.relative_to(archive))
        entry = {
            "empty": not any(pg.get("file") for pg in pages.values()),  # crawl found nothing
            "shell": shells.get(rel),  # front page is a shell/error/login page (audit), not the site
            "contest": m["contest"],
            "dir": str(mf.parent.relative_to(archive)),
            "mode": m.get("mode"),
            "seed": seed,
            "pivot": m.get("pivot"),
            "fetched": m.get("fetched"),
            "pages": len(pages),
            "html_pages": html_pages,
            "bytes": (m.get("stats") or {}).get("bytes"),
        }
        if seed_page and seed_page.get("wayback_timestamp"):
            entry["wayback_timestamp"] = seed_page["wayback_timestamp"]
            entry["wayback_url"] = seed_page.get("wayback_url")
        # a crawl seeded with a Wayback wrapper URL (pre-resource-model catalogue) is a
        # snapshot crawl whatever the manifest's mode says: unwrap -> (url, ts)
        raw, ts, via = unwrap(seed or "")
        if via:
            entry["seed_raw"] = raw
            if ts and not entry.get("wayback_timestamp"):
                entry["wayback_timestamp"] = ts
                entry["wayback_url"] = f"https://web.archive.org/web/{ts}/{raw}"
            entry["mode"] = "wayback"
        by_contest[m["contest"]].append(entry)

    sites = []
    for cid, entries in sorted(by_contest.items()):
        # primary = a real-url capture over a wrapper-seeded one (pre-resource-model
        # crawls hold Wayback's toolbar-wrapped pages), then most html pages, then latest
        best = max(entries, key=lambda e: (not e["empty"], not e.get("shell"), not e.get("seed_raw"), e["html_pages"],
                                           e["pages"], e["fetched"] or ""))
        for e in entries:
            e["primary"] = e is best
            sites.append(e)

    out = ROOT / "data" / "website-index.json"
    out.write_text(json.dumps({"generated": __import__("datetime").datetime.utcnow()
                               .strftime("%Y-%m-%dT%H:%M:%SZ"),
                               "tool": "index_websites.py/1.1",
                               "sites": sites}, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(sites)} website captures for {len(by_contest)} contests -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
