#!/usr/bin/env python3
"""Usenet posts found by the newsgroup mine of 2026-12-06 (reports/usenet-mine-2026-12-06.md) become
sources. Their address is the message itself, news:<Message-ID> (ruling of 2026-12-08). Two posts by
Dragomir Radev cover a whole season of regionals each and are a source of every contest they say
something about, with a scope. A contest without a date gets the one its post gives, with a
provenance line.

  python3 tools/add_usenet_messages_2026_12_08.py              add the sources; writes ../archive/usenet-messages.json
  python3 ../archive/tools/usenet_from_mbox.py --skip soc.culture.china --write      (in ../archive: takes the messages)
  python3 tools/add_usenet_messages_2026_12_08.py --archived   list the copies on the sources
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import add_archived, add_source, dump_series, find_source, load_series  # noqa: E402

# Message-ID -> (newsgroup whose mbox holds it, what the post is)
M = {
    "<1304@eutrc3.urc.tue.nl>": ("comp.edu", "Results of European Programming Contest, 5 Dec 1989"),
    "<930@eutrc3.urc.tue.nl>": ("comp.edu", "Call for Participation in Programming Contest, 2 Oct 1989"),
    "<1576@svin02.info.win.tue.nl>": ("comp.edu", "Final Standings of 8th European Programming Contest, 16 Nov 1990"),
    "<1991Mar9.015506.26544@math.ucla.edu>": ("comp.edu", "Stanford wins ACM Programming Contest, 9 Mar 1991"),
    "<CMJHE9.MD6@ennews.eas.asu.edu>": ("comp.org.acm", "Re: Question: ACM prog. contest, 12 Mar 1994"),
    "<mckin-140394154648@church.cs.byu.edu>": ("comp.org.acm", "ACM Programming Contest Press Release, 14 Mar 1994"),
    "<199503030052.TAA15887@ground.cs.columbia.edu>": ("comp.org.acm", "ACM Prog. Contest Finals - first 25 teams, 2 Mar 1995"),
    "<199602182344.SAA28155@age.cs.columbia.edu>": ("comp.org.acm", "ACM Programming Contest - final rankings, 18 Feb 1996"),
    "<Dn0H6x.H25@undergrad.math.uwaterloo.ca>": ("uw.csc", "ACM Programming Contest Results, 19 Feb 1996"),
    "<331ABE06.2744@istar.ca>": ("uw.cs.general", "UW programmers take 5th at ACM Finals, 3 Mar 1997"),
    "<Ep45ry.7Ct@undergrad.math.uwaterloo.ca>": ("uw.csc", "UW North American Champs, 1 Mar 1998"),
    "<2000Mar20.174926.15918@jarvis.cs.toronto.edu>": ("ut.dcs.general", "ACM Contest Finals, 20 Mar 2000"),
    "<DzzIuv.7Ln@undergrad.math.uwaterloo.ca>": ("uw.csc", "Waterloo 3rd and 4th in programming contest, 28 Oct 1996"),
    "<EJCCnq.500@undergrad.math.uwaterloo.ca>": ("uw.csc", "1st and 3rd in ACM Programming Contest, 8 Nov 1997"),
    "<1997Nov10.010005.19254@jarvis.cs.toronto.edu>": ("ut.cdf.general", "Re: ACM Programming Contest, Regional round, 10 Nov 1997"),
    "<1999Nov14.142708.15694@jarvis.cs.toronto.edu>": ("ut.cdf.general", "ACM Regionals. And the winner is ..., 14 Nov 1999"),
    "<aqk7v1$31f$1@speedy.uwaterloo.ca>": ("uw.general", "UW 3rd, 4th in ACM Regional, 10 Nov 2002"),
    "<E1Gt7o.Crn@undergrad.math.uwaterloo.ca>": ("uw.csc", "FYI: UBC ACM Results, 26 Nov 1996"),
    "<32b43q$fi0@neptune.inf.ethz.ch>": ("comp.org.acm", "Call for Participation: ACM Programming Contest, Southwestern Europe, 10 Aug 1994"),
    "<4pklqu$5ff@mo6.rc.tudelft.nl>": ("comp.programming.contests", "ACM Contest Northwest-Region, 11 Jun 1996"),
    "<3en647$mi8@play.cs.columbia.edu>": ("comp.org.acm", "Re: ACM contest finals list, 7 Jan 1995"),
    "<4aq9d8$sle@age.cs.columbia.edu>": ("comp.org.acm", "ACM programming contest finals 1996 - Q. about finalists, 14 Dec 1995"),
}
R94, R95 = "<3en647$mi8@play.cs.columbia.edu>", "<4aq9d8$sle@age.cs.columbia.edu>"
ADV = "teams advancing"

# (contest, Message-ID, role, scope or None, date the post gives or None)
S = [
    ("erc-1989", "<1304@eutrc3.urc.tue.nl>", "scoreboard", None, None),
    ("erc-1989", "<930@eutrc3.urc.tue.nl>", "report", None, None),
    ("erc-1990", "<1576@svin02.info.win.tue.nl>", "scoreboard", None, None),
    ("wf-1991", "<1991Mar9.015506.26544@math.ucla.edu>", "standings", None, None),
    ("wf-1994", "<CMJHE9.MD6@ennews.eas.asu.edu>", "winners", "top 6", None),
    ("wf-1994", "<mckin-140394154648@church.cs.byu.edu>", "report", None, None),
    ("wf-1995", "<199503030052.TAA15887@ground.cs.columbia.edu>", "standings", "top 24", None),
    ("wf-1996", "<199602182344.SAA28155@age.cs.columbia.edu>", "standings", "top 20", None),
    ("wf-1996", "<Dn0H6x.H25@undergrad.math.uwaterloo.ca>", "winners", "top 6", None),
    ("wf-1997", "<331ABE06.2744@istar.ca>", "standings", None, None),
    ("wf-1998", "<Ep45ry.7Ct@undergrad.math.uwaterloo.ca>", "standings", "top 10", None),
    ("wf-2000", "<2000Mar20.174926.15918@jarvis.cs.toronto.edu>", "report", None, None),
    ("ecna-1996", "<DzzIuv.7Ln@undergrad.math.uwaterloo.ca>", "winners", "top 5", None),
    ("ecna-1997", "<EJCCnq.500@undergrad.math.uwaterloo.ca>", "report", None, None),
    ("ecna-1997", "<1997Nov10.010005.19254@jarvis.cs.toronto.edu>", "report", None, None),
    ("ecna-1999", "<1999Nov14.142708.15694@jarvis.cs.toronto.edu>", "winners", "top 3", None),
    ("ecna-2002", "<aqk7v1$31f$1@speedy.uwaterloo.ca>", "winners", "top 6", None),
    ("pacnw-1996", "<E1Gt7o.Crn@undergrad.math.uwaterloo.ca>", "report", None, None),
    ("swerc-1994", "<32b43q$fi0@neptune.inf.ethz.ch>", "report", None, None),
    ("nwerc-1996", "<4pklqu$5ff@mo6.rc.tudelft.nl>", "report", None, None),
    # the regionals of 1994, by region (the teams that advance, some with the next in line; date and sites)
    ("ecna-1994", R94, "teams", ADV, None), ("taiwan-1994", R94, "teams", ADV + ", marked unverified by the author", None),
    ("gny-1994", R94, "teams", ADV, None), ("mausa-1994", R94, "teams", ADV, "1994-10-29"),
    ("socal-1994", R94, "teams", ADV, "1994-11-12"), ("werc-1994", R94, "teams", ADV, "1994-11-12"),
    ("swerc-1994", R94, "teams", ADV, "1994-11-12"), ("nena-1994", R94, "teams", ADV, None),
    ("seusa-1994", R94, "teams", ADV, "1994-11-19"), ("pacnw-1994", R94, "teams", ADV, None),
    ("scusa-1994", R94, "teams", ADV, "1994-11-05"),
    ("mcpc-1994", R94, "report", "date and sites", "1994-11-05"), ("rmc-1994", R94, "report", "date and sites", "1994-11-19"),
    ("ncna-1994", R94, "report", "date and sites", "1994-11-05"), ("south-pacific-1994", R94, "report", "date and site", "1994-12-03"),
    # the regionals of 1995, by region (the first three or four teams in order, unofficial; the date)
    ("cerc-1995", R95, "winners", "top 4", "1995-11-11"), ("seerc-1995", R95, "winners", "top 3", None),
    ("nwerc-1995", R95, "winners", "top 3", "1995-11-11"), ("swerc-1995", R95, "winners", "top 3", None),
    ("nena-1995", R95, "winners", "top 3", None), ("gny-1995", R95, "winners", "top 3", None),
    ("mausa-1995", R95, "winners", "top 3", "1995-11-11"), ("ecna-1995", R95, "winners", "top 4", None),
    ("ncna-1995", R95, "winners", "top 3", "1995-11-04"), ("scusa-1995", R95, "winners", "top 3", "1995-11-04"),
    ("socal-1995", R95, "winners", "top 4", "1995-11-11"),
    ("seusa-1995", R95, "report", "date", "1995-11-18"), ("rmc-1995", R95, "report", "date", "1995-11-18"),
    ("taiwan-1995", R95, "report", "date", "1995-11-05"), ("south-pacific-1995", R95, "report", "date", "1995-11-25"),
]


def url_of(mid: str) -> str:
    return "news:" + mid[1:-1]


def main() -> int:
    series = load_series()
    by_id = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    if "--archived" in sys.argv:
        reps = sorted((ROOT.parent / "archive" / "reports").glob("usenet-from-mbox-*.json"))
        rows = {(r["contest"], r["url"]): r["path"] for r in json.loads(reps[-1].read_text())["sources"] if r["path"]}
        touched, n = set(), 0
        for (cid, url), path in rows.items():
            if cid in by_id and (s := find_source(by_id[cid][1], url)) is not None and add_archived(s, path):
                touched.add(by_id[cid][0])
                n += 1
        for sid in touched:
            dump_series(sid, series[sid], "add_usenet_messages_2026_12_08.py")
        print(f"{n} copies listed")
        return 0
    dirty = {ln[3:].strip() for ln in subprocess.run(["git", "status", "--short", "series"], cwd=ROOT, capture_output=True,
                                                     text=True).stdout.splitlines()}
    touched, skipped, n, dates = set(), [], 0, 0
    for cid, mid, role, scope, date in S:
        if cid not in by_id:
            skipped.append(f"{cid}: not in the catalogue ({M[mid][1]})")
            continue
        sid, c = by_id[cid]
        if f"series/{sid}.yaml" in dirty and sid not in touched:
            skipped.append(f"{cid}: series/{sid}.yaml has changes of another session, left alone")
            continue
        _s, ch = add_source(c, url_of(mid), role, **({"scope": scope} if scope else {}))
        if ch:
            n += 1
            touched.add(sid)
            print(f"{cid}: + {role}{' (' + scope + ')' if scope else ''}  {url_of(mid)}")
        if date and not c.get("date"):
            new = {}
            for k, v in c.items():       # `date` goes where the other contests have it: before location, else after season
                if k == "location" and "date" not in new:
                    new["date"] = date
                new[k] = v
                if k == "season" and "location" not in c:
                    new["date"] = date
            c.clear()
            c.update(new)
            why = ("the planned day in a list of the regions; the contest day is not confirmed" if mid == R94
                   else "its author calls the list unofficial; one source")
            c.setdefault("provenance", []).append(
                f"date {date}: given as the contest date in the post '{M[mid][1]}' to {M[mid][0]} ({url_of(mid)}); {why} (2026-12-08)")
            dates += 1
            touched.add(sid)
            print(f"{cid}: date {date}")
    for sid in sorted(touched):
        dump_series(sid, series[sid], "add_usenet_messages_2026_12_08.py")
    gp = ROOT.parent / "archive" / "usenet-messages.json"
    groups = json.loads(gp.read_text()) if gp.exists() else {}
    groups.update({mid: g for mid, (g, _what) in M.items()})
    gp.write_text(json.dumps(dict(sorted(groups.items())), indent=1, ensure_ascii=False) + "\n")
    print(f"{n} sources added, {dates} dates set, {len(touched)} series files; {gp.name} has {len(groups)} messages")
    for x in skipped:
        print("  skipped:", x)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
