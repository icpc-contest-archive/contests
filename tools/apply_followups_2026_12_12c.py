#!/usr/bin/env python3
"""Fredrik's answers of 2026-12-12 to reports/followups-2026-12-12.md: "1. Yes to both. 2. Agreed, mainline it".

1. The other problem pages of the Bills Archive scan lidia-bin-scans/1505_Bin3_ContainerYY_0001 are filed in the
   problem archive (statement-only) and their problems listed here: socal-1980 (problems 1 to 4), and the part sets
   of ncna-1980, rmc-1980, nena-1980 and pacnw-1980.
2. The ACM Hong Kong Chapter's contest is mainline for every edition, as Hong Kong's contest of its universities
   (DEFINITIONS.md, Asia's national contests). First step, here: the six editions of seasons in which Hong Kong hosted
   a regional, which advance to that regional (2000, 2016, 2017, 2018, 2019, 2022). The other editions follow once
   Fredrik has seen their parents (the regionals whose results list Hong Kong's universities).

Idempotent. Usage: python3 tools/apply_followups_2026_12_12c.py [--write]
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_rulings_2026_12_12 import BILLS, HK_PAST, make_set, reorder  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_followups_2026_12_12c.py"
DAY = "2026-12-12"
YY = f"a collection of regional problems in HQ's papers ({BILLS}lidia-bin-scans/1505_Bin3_ContainerYY_0001)"
OK = "(Fredrik, 2026-12-12: 'Yes to both' — the pages are filed and the titles listed)"


def part(sid: str, names: list[str], page: str) -> dict:
    s = make_set(sid, sid, [(str(i), n) for i, n in enumerate(names, 1)], [
        f"{len(names)} problem{'s' if len(names) > 1 else ''} of the set, from {YY}, {page}; the numbers in the set and "
        f"the other problems are not known ({TOOL})",
        f"held as icpc-problem-archive/statement-only/{sid}.pdf {OK}"],
        complete=False, statement="partial", counts={"statement": len(names)}, letters="unknown")
    s["contests"] = [{"contest": sid}]
    return s


SETS = [
    make_set("socal-1980", "socal-1980", [
        ("1", "Programming Contest Scorer"), ("2", "Gas Station Simulator"), ("3", "Analog Clock"),
        ("4", "Word Extraction")],
        [f"numbers and titles read from {YY}, pages 3 to 16, headed '1980 ACM Southern California Regional Computer "
         f"Programming Contest' ({TOOL})",
         "count 4: problem 1 asks for the contest's own scorer and reads an elapsed time for problems 1 to 4 for each "
         "team",
         f"statement held as icpc-problem-archive/statement-only/socal-1980.pdf {OK}"],
        notes="The document also has a sample problem, 'Drunk Helicopter Pilots' (Problem 0), which is not counted."),
    part("ncna-1980", ["Ways to Win", "Reverse Product Pairs"], "page 1 (East Section)"),
    part("rmc-1980", ["Convex Polygon", "Blocks"], "page 18"),
    part("nena-1980", ["Calendar Printing"], "page 2"),
    part("pacnw-1980", ["Progressive Primes"], "page 2"),
]
SERIES_OF = {"socal-1980": "socal", "ncna-1980": "ncna", "rmc-1980": "rmc", "nena-1980": "nena", "pacnw-1980": "pacnw"}

HK_NEW = {  # year: champion on the chapter's list
    2000: "The University of Hong Kong", 2016: "The Chinese University of Hong Kong",
    2017: "The Chinese University of Hong Kong", 2018: "The Chinese University of Hong Kong",
    2019: "The Chinese University of Hong Kong", 2022: "Hong Kong University of Science and Technology"}
HK_NOTES = (
    "The ACM Hong Kong Chapter's own contest, held since 1991 for teams of the universities of Hong Kong (later Macao "
    "too); the chapter calls it a local contest. It is Hong Kong's contest of its universities, and mainline for "
    "every edition under the rule for Asia's national contests (Fredrik, 2026-12-12: 'mainline it'): an edition "
    "advances to the Hong Kong regional in a season that has one, otherwise to the regionals its schools entered. In "
    "1993 and 1994 the winner went straight to the World Finals as Hong Kong's team (the Far East was one region then, "
    "with one place for Taiwan and one for Hong Kong). The year in the id is the year on the chapter's list of "
    "winners; the contests whose date is known ran in June, before the season's regionals. Not yet entered: the "
    "editions of 1991, 1992, 1996-1999, 2001-2015 and 2023.")


def hk(y: int, champ: str) -> dict:
    return {
        "id": f"hong-kong-chapter-{y}", "season": y + 1, "location": "Hong Kong", "cms_ids": [],
        "sites": [{"location": "hk-hong-kong"}], "parent": f"hong-kong-{y}",
        "sources": [{"url": HK_PAST, "roles": ["winners"], "scope": "champion"}],
        "provenance": [
            f"ran: the chapter's list of past contest winners has {y}, {champ} ({HK_PAST}, live, read {DAY})",
            f"parent hong-kong-{y} by the rule for Asia's national contests: Hong Kong hosted a regional that season "
            "(DEFINITIONS.md); nothing read says the chapter's contest chose the regional's teams",
            f"entered {DAY} (Fredrik: 'Agreed, mainline it'); date and host are not known"],
        "notes": f"champion: {champ}"}


def main() -> int:
    write = "--write" in sys.argv
    series = load_series()
    by_id = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    touched, log = set(), []

    new_sets = [s for s in SETS if not (ROOT / "problemsets" / f"{s['id']}.yaml").exists()]
    for s in SETS:
        sid, c = by_id[s["id"]]
        if (c.get("problems") or {}).get("set") != s["id"]:
            c["problems"] = {"set": s["id"]}
            c.setdefault("provenance", []).append(
                f"problem set: {'problems 1 to 4' if s['id'] == 'socal-1980' else 'the problems held'} from {YY}; "
                f"titles listed {OK}")
            doc = series[sid]
            doc["contests"][doc["contests"].index(c)] = reorder(c)
            touched.add(sid)
            log.append(f"{s['id']}: problem set")

    hkdoc = series["hong-kong-chapter"]
    have = {c["id"] for c in hkdoc["contests"]}
    added = [hk(y, ch) for y, ch in HK_NEW.items() if f"hong-kong-chapter-{y}" not in have]
    if added:
        for c in added:
            assert c["parent"] in by_id and by_id[c["parent"]][1].get("season") == c["season"], c["id"]
        cs = sorted(hkdoc["contests"] + added, key=lambda c: int(c["id"][-4:]))
        for a, b in zip(cs, cs[1:]):
            a["next"] = b["id"]
        hkdoc["contests"] = [reorder(c) for c in cs]
        hkdoc["series"]["notes"] = HK_NOTES
        touched.add("hong-kong-chapter")
        log.append("hong-kong-chapter: " + ", ".join(c["id"][-4:] for c in added) + " added, each under the Hong Kong regional")

    print(len(log), "changes;", len(new_sets), "new sets")
    for x in log:
        print(" ", x)
    if not write:
        return 0
    for s in new_sets:
        (ROOT / "problemsets" / f"{s['id']}.yaml").write_text(dump_set(s))
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
    print("written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
