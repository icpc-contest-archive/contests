#!/usr/bin/env python3
"""Fredrik's rulings of 2026-12-08 on problem-set sources that are dead, not held and not in the Wayback Machine.

  manila-2002          http://www.dledge.com/acm/2k2acmmanila.zip: removed. Nothing shows the file was ever at
                       that address (no note of where it came from, no held page links to it), the domain is
                       parked, and the problems are held with statements from Baekjoon.
  kolkata-kanpur-2018  http://icpckolkata.in/problems2018.pdf: kept. The contest's own site links it; it is the
                       only record of the official statements.
  taiwan-ncpc-2011     .../100C-prob5.rar.pdf: kept, with a note that the link was probably broken from the start.
  socal-2025           left as it is until the PDF has been tried in a browser (self-signed certificate).
Also writes ../archive/topup-wayback-retry-2026-12-08.json: three addresses whose recorded snapshot was not
fetched on 2026-12-06 because the Wayback lookup failed. Idempotent.

Usage: python3 tools/apply_dead_unheld_rulings_2026_12_08.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_dead_unheld_rulings_2026_12_08.py"
MANILA = "http://www.dledge.com/acm/2k2acmmanila.zip"
TAIWAN = "https://ncpc.ntnu.edu.tw/file/100/100C-prob5.rar.pdf"
TAIWAN_NOTE = ("listed on the organiser's files page as the fifth reference file; the address answers 404 where its "
               "four siblings answer, and was never in the Wayback Machine: probably a link broken from the start "
               "(kept as the record that a fifth file exists; ruling of 2026-12-08)")
KOLKATA = "http://icpckolkata.in/problems2018.pdf"
KOLKATA_ADD = " Dead and never in the Wayback Machine; kept as the only record of the official statements (ruling of 2026-12-08)."
RETRY = {"nena-west-2009": ["http://www.cs.fredonia.edu:80/acm/2009_questions.pdf"],
         "mausa-2002": ["http://midatl.cs.vt.edu:80/2002/problems/MidAtlantic2002.pdf",
                        "http://midatl.cs.vt.edu:80/solutions/MidAtlantic2002-final.pdf"]}


def main() -> int:
    series = cat.load_series()
    rp = ROOT / "data" / "removed-sources.json"
    removed = json.loads(rp.read_text())
    touched, queue = set(), []
    for sid, doc in series.items():
        for c in doc["contests"]:
            src = c.get("sources") or []
            if c["id"] == "manila-2002" and any(s["url"] == MANILA for s in src):
                c["sources"] = [s for s in src if s["url"] != MANILA]
                touched.add(sid)
                print("manila-2002: source removed")
            for s in c.get("sources") or []:
                if c["id"] == "taiwan-ncpc-2011" and s["url"] == TAIWAN and s.get("note") != TAIWAN_NOTE:
                    s["note"] = TAIWAN_NOTE
                    touched.add(sid)
                if c["id"] == "kolkata-kanpur-2018" and s["url"] == KOLKATA and "ruling of 2026-12-08" not in (s.get("note") or ""):
                    s["note"] = (s.get("note") or "").rstrip() + KOLKATA_ADD
                    touched.add(sid)
                if s["url"] in RETRY.get(c["id"], []):
                    queue.append({"contest": c["id"], "kind": "problemset", "roles": list(s["roles"]), "url": s["url"],
                                  "raw_url": s["url"], "pivot": str(c.get("date") or "").replace("-", "")})
    if MANILA not in removed.setdefault("manila-2002", []):
        removed["manila-2002"].append(MANILA)
    rp.write_text(json.dumps(removed, indent=1, ensure_ascii=False) + "\n")
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], TOOL)
    (ROOT.parent / "archive" / "topup-wayback-retry-2026-12-08.json").write_text(
        json.dumps({"generated": "2026-12-08", "queue": queue}, indent=1, ensure_ascii=False) + "\n")
    print(f"series written: {sorted(touched)}; {len(queue)} addresses queued for a Wayback retry")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
