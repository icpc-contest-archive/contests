#!/usr/bin/env python3
"""Rulings of 2026-12-08 (walk-through of the Usenet follow-up):

1. The World Finals history pages of icpc.global (/community/history-icpc-<year>) are no source any
   more ("Agreed"): the address now shows the site's help centre, a browser gets nothing else, and
   every Wayback snapshot is the empty shell of the app (checked 1993, 1997, 1998, 1999; 1992, 1994
   and 1995 have none that answered). None could be pinned to a snapshot, so they go. Ten sources.
2. rmc-1994: "Metro State Denver" was the home of the regional director (Chuck Howerton), who in June
   1994 was still looking for host sites; no document gave it as the site. The list of the regions
   of January 1995 names three sites.
3. ncna-1994: the placeholder gives way to the satellite sites of the same list.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402

R94 = "news:3en647$mi8@play.cs.columbia.edu"
WHY94 = (f"the list of the regions in the post 'Re: ACM contest finals list' to comp.org.acm, 7 Jan 1995 ({R94}); "
         "the list gives what was planned, so the place is not confirmed (2026-12-08)")


def main() -> int:
    series = load_series()
    rp = ROOT / "data" / "removed-sources.json"
    removed = json.loads(rp.read_text())
    n = 0
    for c in series["wf"]["contests"]:
        for s in list(c.get("sources") or []):
            if "icpc.global/community/history-icpc" in s["url"]:
                c["sources"].remove(s)
                removed.setdefault(c["id"], []).append(s["url"])
                c.setdefault("provenance", []).append(
                    f"the source {s['url']} ({', '.join(s['roles'])}) is gone (2026-12-08): the address now shows the help centre of "
                    "icpc.global, and every Wayback snapshot of it is the empty shell of the app")
                n += 1
                print(f"{c['id']}: removed {s['url']}")
    by_id = {c["id"]: c for doc in series.values() for c in doc["contests"]}
    c = by_id["rmc-1994"]
    if c.get("location") == "Metro State Denver":
        c["location"] = "three sites: University of Saskatchewan (Saskatoon), University of Colorado at Denver, Fort Lewis College (Durango)"
        c.pop("sites", None)
        c.setdefault("provenance", []).append(
            "location three sites (was 'Metro State Denver', the home of regional director Chuck Howerton, which no document gave "
            "as the site; in June 1994 he was still looking for host sites): " + WHY94)
        print("rmc-1994: three sites")
    c = by_id["ncna-1994"]
    if str(c.get("location") or "").startswith("("):
        was = c["location"]
        c["location"] = ("satellite sites: Coe College, University of South Dakota, University of Nebraska - Lincoln, University of "
                         "Wisconsin - Parkside, Winona State, Lake Superior State, University of Iowa, Carleton College, North Dakota "
                         "State, William Penn College, Lawrence University, South Dakota School of Mines & Technology, Kansas State")
        c.setdefault("provenance", []).append(f"location satellite sites (was {was!r}): " + WHY94)
        print("ncna-1994: satellite sites")
    for sid in ("wf", "rmc", "ncna"):
        dump_series(sid, series[sid], "apply_rulings_2026_12_08_usenet.py")
    rp.write_text(json.dumps(removed, indent=1, ensure_ascii=False) + "\n")
    print(n, "history sources removed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
