#!/usr/bin/env python3
"""The "eastern" standings pages of the NEERC archive, 2004-2018, are urals-<year>'s (open issue 4, 2026-12-06).

neerc.ifmo.ru kept each subregional's results under a folder named for it. The Ural subregional (the
CMS's "Eastern Subregional Contest" until 2016, then "Urals Subregional/Regional Contest": the series
urals) had its folder renamed from eastern/ to ural/: our crawls hold both, and each eastern/ page is the
same standings as the ural/ page that urals-<year> already cites (same heading, e.g. "ACM ICPC 2016-2017,
NEERC, Eastern Subregional Contest", same teams and times). 2003's eastern/ pages were added on
2026-11-23; this adds 2004-2018 under ruling 2 of 2026-12-05 (standings pages inside the NEERC crawls
are cited): one source per page (the newest snapshot a crawl holds), copied from the crawl into a capture,
with the scope of its ural/ twin. Idempotent.
"""
import glob
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from content_check_pack import norm_key  # noqa: E402

TOOL = "add_eastern_standings_2026_12_06.py"
PAT = re.compile(r"^https?://neerc\.ifmo\.ru(?::80)?/archive/(\d{4})/eastern/(standings[\w-]*\.html)$")


def main() -> int:
    found = {}  # (year, file) -> (ts, crawl rel, page entry)
    for m in glob.glob(str(ARCH / "*" / "*" / "website" / "*" / "site-manifest.json")):
        crawl = str(Path(m).parent.relative_to(ARCH))
        for u, pg in json.loads(Path(m).read_text())["pages"].items():
            hit = PAT.match(u)
            if not hit or not pg.get("file") or not pg.get("wayback_timestamp"):
                continue
            y = int(hit.group(1))
            if not 2004 <= y <= 2018:
                continue
            key = (y, hit.group(2))
            if key not in found or pg["wayback_timestamp"] > found[key][0]:
                found[key] = (pg["wayback_timestamp"], crawl, pg, u)
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    added, touched = [], set()
    for (y, fname), (ts, crawl, pg, raw) in sorted(found.items()):
        cid = f"urals-{y}"
        c = byid[cid]
        url = f"http://neerc.ifmo.ru/archive/{y}/eastern/{fname}"
        if cat.find_source(c, url):
            continue
        twin = next((s for s in cat.sources(c) if norm_key(s["url"]).endswith(f"/archive/{y}/ural/{fname}")), None)
        if twin is None:
            print(f"{cid}: no ural/{fname} source to match; left out")
            continue
        body = (ARCH / crawl / "files" / pg["file"]).read_bytes()
        fetch = f"https://web.archive.org/web/{ts}id_/{raw}"
        h8 = hashlib.sha256(("wayback:" + fetch).encode()).hexdigest()[:8]
        rel = f"urals/{cid}/scoreboard/{ts[:8]}-wayback-{h8}"
        dest = ARCH / rel
        if not (dest / "manifest.json").exists():
            dest.mkdir(parents=True, exist_ok=True)
            (dest / fname).write_bytes(body)
            (dest / "manifest.json").write_text(json.dumps({
                "schema_version": 1, "contest": cid, "artifact": "scoreboard", "url": url, "fetch_url": fetch,
                "final_url": fetch, "source": "wayback", "fetched": "2026-12-06T00:00:00+00:00", "http_status": 200,
                "content_file": fname, "content_type": "text/html", "size": len(body),
                "sha256": hashlib.sha256(body).hexdigest(), "tool": TOOL, "content_caveat": None,
                "wayback_url": f"https://web.archive.org/web/{ts}/{raw}", "wayback_timestamp": ts,
                "copied_from": f"{crawl}/files/{pg['file']}", "assets": []}, indent=1) + "\n")
        s, _ = cat.add_source(c, url, "scoreboard", as_of=ts, scope=twin.get("scope"),
                              note=f"the earlier address of {twin['url']} (the archive's eastern/ folder became "
                                   f"ural/); a copy is held in the website crawl {crawl} (open issue 4, 2026-12-06)")
        cat.add_archived(s, f"{rel}/{fname}")
        touched.add(where[cid])
        added.append(f"{cid} {fname} {ts}")
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], TOOL)
    print(len(added), "sources added"); print("\n".join(added))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
