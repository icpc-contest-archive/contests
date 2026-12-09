#!/usr/bin/env python3
"""The third capture of the day (decision 56), checked against the copies on 2026-12-09.

data/published-read-c-2026-12-09.json has one verdict per document of archive/topup-published-2026-12-09c.json
(88: SWERC 2017 to 2023 and seven Brazilian judge dumps and reports). The sources had been given their role from the file's name and the link's text; here the copy's text
was read (pdftotext, the text of .odt and text files; archives were listed, not unpacked; five files of a
few bytes that the run kept no copy of were read from the live address):
  - `confirmed`: "; not read yet" becomes "; checked 2026-12-09: <what>";
  - `noted`: it becomes "; <what>" (a scan, a browser print, no copy);
  - `role`: the copy is something else than its name said, and the source takes that role: a BOCA
    "Report Page" that is the final scoreboard, a scoreboard "as of … minutes to go" (frozen), a list of
    totals (standings);
  - `live`: the capture run called the address `changed` only because the file is short or names no
    year, with no snapshot to compare; the copy was read and is what the source says, so the state is `live`.
Idempotent. Usage: python3 tools/apply_published_read_c_2026_12_09.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_published_read_c_2026_12_09.py"


def main() -> int:
    rows = json.loads((ROOT / "data" / "published-read-c-2026-12-09.json").read_text())
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    touched, n = set(), {"confirmed": 0, "noted": 0, "role": 0, "live": 0}
    for r in rows:
        c = byid[r["contest"]]
        s = cat.find_source(c, r["url"])
        if s is None:
            continue
        if "; not read yet" in (s.get("note") or ""):
            new = f"; checked 2026-12-09: {r['what']}" if r["verdict"] == "confirmed" else f"; {r['what']}"
            s["note"] = s["note"].replace("; not read yet", new)
            n[r["verdict"]] += 1
            touched.add(where[c["id"]])
        if r.get("role") and s["roles"] != [r["role"]]:
            was = "/".join(s["roles"])
            s["roles"] = [r["role"]]
            c.setdefault("provenance", []).append(
                f"{s['url']} was filed as {was} from its name; its copy is {r['what']} ({r['role']}; read 2026-12-09)")
            n["role"] += 1
            touched.add(where[c["id"]])
        if r.get("live") and s.get("url_state") == "changed":
            s["url_state"] = "live"
            n["live"] += 1
            touched.add(where[c["id"]])
    for sid in sorted(touched):
        for c in series[sid]["contests"]:
            cat.normalise_contest(c)
        cat.dump_series(sid, series[sid], TOOL)
    print(n, "in", len(touched), "series files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
