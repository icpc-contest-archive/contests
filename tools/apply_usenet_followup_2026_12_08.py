#!/usr/bin/env python3
"""Follow-up to the Usenet sources of 2026-12-08 (Fredrik: "Do all of them"):

1. The 15 sources cited at usenetarchives.com are cited by Message-ID like the rest (news:<id>): the
   site turns every fetch away, the Message-ID is the message's own address. The page shells held for
   the old address leave the sources' `archived` lists (they stay in the archive, marked). The
   taiwan-1993 source goes: its message is in no newsgroup archive we have, and the contest's Google
   Groups source shows the same post and is held.
2. Two regionals the season posts name and the catalogue lacked: seerc-1994 and nena-1995.
3. Sites the 1994 list of regions gives, for contests that had none or a placeholder.

Run, then ../archive: python3 tools/usenet_from_mbox.py --skip soc.culture.china --write
then: python3 tools/add_usenet_messages_2026_12_08.py --archived
"""
from __future__ import annotations

import base64
import json
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import add_source, dump_series, load_series, sort_sources  # noqa: E402

R94, R95 = "news:3en647$mi8@play.cs.columbia.edu", "news:4aq9d8$sle@age.cs.columbia.edu"
LIST94 = "the list of the regions in the post 'Re: ACM contest finals list' to comp.org.acm, 7 Jan 1995"
SITES = {   # contest -> (location text, location id or None)
    "socal-1994": ("University of California, Irvine", "us-irvine-uci"),
    "pacnw-1994": ("University of San Francisco", "us-san-francisco-san-fransicso"),
    "south-pacific-1994": ("Auckland Institute of Technology, Auckland", "nz-auckland-aut"),
    "swerc-1994": ("ETH Zurich, Switzerland", None),
    "mausa-1994": ("four sites: Old Dominion University, Virginia Tech, Villanova, Shippensburg State", None),
    "mcpc-1994": ("eight sites: School of the Ozarks, Northwest Missouri State, University of Illinois, Olivet Nazarene, "
                  "Harding, Murray State, Southern Illinois, University of Missouri - Kansas City", None),
}


def main() -> int:
    series = load_series()
    idx = {c["path"]: c for c in json.loads((ROOT / "data" / "archive-index.json").read_text())["captures"]}
    gp = ROOT.parent / "archive" / "usenet-messages.json"
    groups = json.loads(gp.read_text())
    rp = ROOT / "data" / "removed-sources.json"
    removed = json.loads(rp.read_text())
    touched = set()
    # 1. usenetarchives.com -> news:
    for sid, doc in series.items():
        for c in doc["contests"]:
            for s in list(c.get("sources") or []):
                if "usenetarchives.com/view.php" not in s["url"]:
                    continue
                q = urllib.parse.parse_qs(urllib.parse.urlsplit(s["url"]).query)
                mid = base64.b64decode(q["mid"][0] + "=" * (-len(q["mid"][0]) % 4)).decode()
                if c["id"] == "taiwan-1993":
                    c["sources"].remove(s)
                    removed.setdefault(c["id"], []).append(s["url"])
                    c.setdefault("provenance", []).append(
                        f"the usenetarchives.com source is gone (2026-12-08): the site turns every fetch away and the message "
                        f"({mid}, soc.culture.china) is in no newsgroup archive we have; the Google Groups source shows the same post")
                    print(f"{c['id']}: source removed ({mid})")
                else:
                    kept = [p for p in (s.get("archived") or []) if p in idx and idx[p].get("source") == "usenet-mbox"]
                    s["url"] = "news:" + mid[1:-1]
                    s.pop("url_state", None)
                    s.pop("url_checked", None)
                    if kept:
                        s["archived"] = kept
                    else:
                        s.pop("archived", None)
                    groups[mid] = q["id"][0]
                    sort_sources(c)
                    print(f"{c['id']}: {s['url']}  ({q['id'][0]})")
                touched.add(sid)
    by_id = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    # 2. the two regionals
    def insert(sid: str, after: str, new: dict) -> None:
        cs = series[sid]["contests"]
        if any(c["id"] == new["id"] for c in cs):
            return
        i = next(k for k, c in enumerate(cs) if c["id"] == after)
        new["next"], cs[i]["next"] = cs[i]["next"], new["id"]
        cs.insert(i + 1, new)
        touched.add(sid)
        print(f"{new['id']}: added after {after}")
    insert("seerc", "seerc-1993", {
        "id": "seerc-1994", "season": 1995, "name": "Eastern European Regional Contest", "location": "Bucharest, Romania",
        "cms_ids": [], "sites": [{"location": "ro-bucharest"}], "parent": "wf-1995", "next": None,
        "sources": [{"url": R94, "roles": ["teams"], "scope": "teams advancing"}],
        "notes": "added 2026-12-08 from the list of the 1994 regionals posted to comp.org.acm on 7 Jan 1995: the Eastern European "
                 "region, site Bucharest, U. Kiev advancing and Bucharest Polytechnic second; both are in the wf-1995 results "
                 "(PU Bucharest 19th). The date was still to be announced when the list was made"})
    insert("nena", "nena-1994", {
        "id": "nena-1995", "season": 1996, "date": "1995-11-18", "cms_ids": [], "parent": "wf-1996", "next": None,
        "sources": [{"url": R95, "roles": ["winners"], "scope": "top 3"}],
        "notes": "added 2026-12-08 from the unofficial list of the 1995 regionals posted to comp.org.acm on 14 Dec 1995: Northeast, "
                 "contest date 18 Nov 95 (second round), Harvard, MIT, Worcester; the region's page then was "
                 "http://garfield.wsc.mass.edu/acm_ne_region.html. Host not found"})
    # 3. sites
    for cid, (text, loc) in SITES.items():
        sid, c = by_id[cid]
        if c.get("sites") or (c.get("location") and not str(c["location"]).startswith("(")):
            continue
        was = c.get("location")
        new = {}
        for k, v in c.items():
            if k == "location":
                continue
            if k == "cms_ids" and "location" not in new:
                new["location"] = text
            new[k] = v
            if k == "cms_ids" and loc:
                new["sites"] = [{"location": loc}]
        c.clear()
        c.update(new)
        c.setdefault("provenance", []).append(
            f"location {text}{' (was ' + repr(was) + ')' if was else ''}: the contest site in {LIST94} ({R94}); "
            "the list gives what was planned, so the place is not confirmed (2026-12-08)")
        touched.add(sid)
        print(f"{cid}: location {text}")
    for sid in sorted(touched):
        dump_series(sid, series[sid], "apply_usenet_followup_2026_12_08.py")
    gp.write_text(json.dumps(dict(sorted(groups.items())), indent=1, ensure_ascii=False) + "\n")
    rp.write_text(json.dumps(removed, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(touched)} series files; {gp.name} has {len(groups)} messages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
