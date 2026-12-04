#!/usr/bin/env python3
"""Ruling of 2026-12-05: a subregion's standings page inside a NEERC archive crawl is a source of its own.

204 of these pages were sources already (url hunt of 2026-09-01). This adds the 7 that were not:
the day pages of the Eastern/Urals subregion 2003 and 2004, the two rounds of the Urals 2005
championship, and the Kazakhstan qualification standings of 2024 (to kazakhstan-qualification-2024).
Each gets a capture of its own, copied from the crawl (same bytes, a manifest like capture_urls'),
and is marked "not read yet". Idempotent.
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

ADD = [  # contest, crawl file (archive-relative), url, wayback ts, scope
    ("kazakhstan-qualification-2024", "kazakhstan/kazakhstan-2024/website/2026-09-05-wayback-88d7fcfd/files/a54eec15215ed758.html",
     "https://neerc.ifmo.ru/archive/2024/kazakhstan/standings-qual.html", "20260315083617", None),
    ("urals-2003", "urals/urals-2003/website/2026-09-05-wayback-88d7fcfd/files/f031dccf739a830b.html",
     "http://neerc.ifmo.ru/archive/2003/ural/standings-day1.html", "20250115124250", "day 1"),
    ("urals-2003", "urals/urals-2003/website/2026-09-05-wayback-88d7fcfd/files/cf5c827ae2cb9744.html",
     "http://neerc.ifmo.ru/archive/2003/ural/standings-day2.html", "20250115112749", "day 2"),
    ("urals-2004", "urals/urals-2004/website/2026-09-05-wayback-88d7fcfd/files/c47f1c9a3aab19f2.html",
     "http://neerc.ifmo.ru/archive/2004/ural/standings-day1.html", "20250113223426", "day 1"),
    ("urals-2004", "urals/urals-2004/website/2026-09-05-wayback-88d7fcfd/files/ffc9f82e60c2c7b2.html",
     "http://neerc.ifmo.ru/archive/2004/ural/standings-day2.html", "20250115124949", "day 2"),
]


def main() -> int:
    rows = json.load(open("/tmp/run4/neerc-standings-candidates.json")) if Path("/tmp/run4/neerc-standings-candidates.json").exists() else []
    for cid, path, url, ts, f, sz in rows:
        if cid == "urals-2005":
            ADD.append((cid, f, url, ts, "English round" if "english" in url else "Russian round"))
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    touched, n = set(), 0
    for cid, src, url, ts, scope in ADD:
        c = byid[cid]
        body = (ARCH / src).read_bytes()
        fetch = f"https://web.archive.org/web/{ts}id_/{url}"
        h8 = hashlib.sha256(("wayback:" + fetch).encode()).hexdigest()[:8]
        series_dir = cid.rsplit("-", 1)[0]
        rel = f"{series_dir}/{cid}/scoreboard/{ts[:8]}-wayback-{h8}"
        dest = ARCH / rel
        if not (dest / "manifest.json").exists():
            dest.mkdir(parents=True, exist_ok=True)
            (dest / "standings.html").write_bytes(body)
            (dest / "manifest.json").write_text(json.dumps({
                "schema_version": 1, "contest": cid, "artifact": "scoreboard", "url": url,
                "fetch_url": fetch, "final_url": fetch, "source": "wayback",
                "fetched": "2026-12-05T00:00:00+00:00", "http_status": 200, "content_file": "standings.html",
                "content_type": "text/html", "size": len(body), "sha256": hashlib.sha256(body).hexdigest(),
                "tool": "apply_neerc_standings_2026_12_05.py", "content_caveat": None,
                "wayback_url": f"https://web.archive.org/web/{ts}/{url}", "wayback_timestamp": ts,
                "wayback_pick": "the snapshot the NEERC archive crawl " + src.split("/files/")[0] + " holds",
                "assets": []}, indent=1, ensure_ascii=False) + "\n")
        s, new = cat.add_source(c, url, "scoreboard", scope=scope,
                                note="standings page inside the NEERC archive crawl; not read yet (ruling of 2026-12-05)")
        s["as_of"] = ts
        cat.add_archived(s, rel + "/standings.html")
        touched.add(where[cid]); n += new
    for sid in sorted(touched):
        for c in series[sid]["contests"]:
            cat.normalise_contest(c)
        cat.dump_series(sid, series[sid], "apply_neerc_standings_2026_12_05.py")
    print(n, "sources added,", len(touched), "series files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
