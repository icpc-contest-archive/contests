#!/usr/bin/env python3
"""Drop three cited addresses that never held anything of their contests (Fredrik, 2026-12-12: "Agreed, drop both").

  mcpc-1993, mcpc-1994  https://catsofwywop.com/icpc/data/mcpc/2000/browse.html — a personal domain's page whose path
                        names MCPC 2000; never read by anyone, never in the Wayback Machine; https serves only an expired
                        self-signed certificate and http redirects to an unrelated site that answers 404
  socal-1989            http://www.socalcontest.org/history/ — a folder with no page (403, a browser refused too, never in
                        the Wayback Machine); the site's year pages start with 1995 and nothing of 1989 was ever on it
Each goes into data/removed-sources.json (enrich_from_archive.py never re-adds it) and gets one provenance line.
Idempotent.  Usage: python3 tools/drop_unreadable_addresses_2026_12_12.py [--write]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from apply_facts_run7_2026_12_11 import add_line  # noqa: E402

TOOL = "drop_unreadable_addresses_2026_12_12.py"
TAIL = "(Fredrik, 2026-12-12)"
CATS = "https://catsofwywop.com/icpc/data/mcpc/2000/browse.html"
SOCAL = "http://www.socalcontest.org/history/"
WHY_CATS = ("a personal domain's page whose path names MCPC 2000, never read and never in the Wayback Machine; https serves "
            "only an expired self-signed certificate and http now redirects to an unrelated site")
WHY_SOCAL = ("a folder with no page (403), never in the Wayback Machine; the site's year pages start with 1995 and "
             "nothing of 1989 was ever on it")
DROP = {"mcpc-1993": [(CATS, WHY_CATS)], "mcpc-1994": [(CATS, WHY_CATS)], "socal-1989": [(SOCAL, WHY_SOCAL)]}


def main() -> int:
    write = "--write" in sys.argv
    series = cat.load_series()
    where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    touched, removed = set(), {}
    for cid, items in DROP.items():
        sid, c = where[cid]
        for url, why in items:
            if not [s for s in cat.sources(c) if s["url"] == url]:
                continue
            c["sources"] = [s for s in c["sources"] if s["url"] != url]
            if not c["sources"]:
                del c["sources"]
            add_line(c, f"{url} is no longer a source: {why} {TAIL}")
            removed.setdefault(cid, []).append(url)
            touched.add(sid)
            print(cid, "drop", url)
    rp = ROOT / "data" / "removed-sources.json"
    old = rp.read_text()
    rem = json.loads(old)
    assert json.dumps(rem, indent=1, ensure_ascii=False) + "\n" == old
    for cid, urls in removed.items():
        lst = rem.setdefault(cid, [])
        lst += [u for u in urls if u not in lst]
    new = json.dumps(rem, indent=1, ensure_ascii=False) + "\n"
    if write:
        for sid in sorted(touched):
            cat.dump_series(sid, series[sid], TOOL)
        if new != old:
            rp.write_text(new)
    print(len(removed), "contests;", "written" if write else "dry run")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
