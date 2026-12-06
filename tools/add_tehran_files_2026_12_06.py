#!/usr/bin/env python3
"""Tehran 2005 and 2011: the files the problems pages link to.

icpc.ir/2005/problems.html and icpc.ir/2011/problems.html were called dead; they answer (sweep of
2026-12-06) and are link pages. The files they link to answer too (a zip or PDF, checked by the first
bytes on 2026-12-06) and were not sources. They are added, and queued for capture
(../archive/topup-sweep-b-2026-12-06.json). Idempotent.

Usage: python3 tools/add_tehran_files_2026_12_06.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "add_tehran_files_2026_12_06.py"
DAY = "2026-12-06"
ADD = [
    ("tehran-2005", "https://icpc.ir/2005/problems/all-problems.zip", ["statement"], "linked as \"all problems\" on https://icpc.ir/2005/problems.html"),
    ("tehran-2005", "https://icpc.ir/2005/problems/tc05.zip", ["data"], "linked as \"test cases\" on https://icpc.ir/2005/problems.html"),
    ("tehran-2011", "https://icpc.ir/2011/problems/P90.pdf", ["statement"], "linked as \"Problems\" on https://icpc.ir/2011/problems.html"),
]


def main() -> int:
    series = cat.load_series()
    queue, touched = [], set()
    for sid, doc in series.items():
        for c in doc["contests"]:
            for cid, url, contains, note in ADD:
                if c["id"] != cid:
                    continue
                queue.append({"contest": cid, "kind": "problemset", "roles": ["problemset"], "url": url, "raw_url": url,
                              "pivot": str(c.get("date") or "").replace("-", "")})
                if any(s["url"] == url for s in c.get("sources") or []):
                    continue
                c.setdefault("sources", []).append({"url": url, "roles": ["problemset"], "contains": contains,
                                                    "note": f"{note} (sweep {DAY})", "url_state": "live", "url_checked": DAY})
                cat.sort_sources(c)
                touched.add(sid)
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], TOOL)
    (ROOT.parent / "archive" / f"topup-sweep-b-{DAY}.json").write_text(
        json.dumps({"generated": DAY, "queue": queue}, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(touched)} series written; {len(queue)} addresses queued")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
