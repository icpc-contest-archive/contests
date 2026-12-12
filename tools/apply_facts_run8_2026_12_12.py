#!/usr/bin/env python3
"""Apply the contest facts and role corrections of the description round run8-2026-12-11 that a document settles
(Fredrik, 2026-12-10: "Please update the locations when we have proper data"; dates likewise when a document of the
contest clearly states the contest day), as tools/apply_facts_run7_2026_12_11.py did for run7.

Part A, contest facts. data/describe/run8-2026-12-11/contest-facts.json has 20 rows that fill a blank or differ from
the catalogue (17 places, one date conflict, two blank dates). Each was read against the contest's record and the copy
the reader read (data/describe/run8-2026-12-11/verdicts/, the paths they name in ../archive); the tables below are the
decision for every one of them.
Dates (DEFINITIONS.md, "The date of a contest"; ruling of 2026-11-26):
  fill     a blank date from a document that reports the contest as held (past tense), or from the contest's own
           document that names the contest day (the problem set's cover);
  correct  the record's day (the CMS's) changed to the day a document of the contest itself prints (here the judge's
           start time, read in the local time of the site). A third party does not change a day, an announcement
           ("will take place") is held, a gap of a week or more is looked into first.
Places (the operations of apply_facts_run7: add, set; administrative entries are never touched, sites never removed):
  only from a copy that reports the contest as held (past tense, or the edition's own page with its results) or from
  the contest's own problem set as sat (its cover or running header, as tools/place_from_documents_2026_12_10.py took
  them); an announced venue is held (Fredrik, 2026-12-12: announced venues are left as they are). New institutions go
  under their city, a new city carries its GeoNames id; nodes are inserted in tree order. Where a row names the wrong
  address or none (the reader's `from` can be a source number), the provenance line names the address whose copy
  says it. The free-text `location` is left as it is, except the placeholder 'xxxx' of singapore-2018.

seusa-1996 (read with commits d7b6348a and 0c3de0f7): its site at the University of Central Florida was taken back out
on 2026-12-11 because the location text 'UCF' came from the progress sheet, whose hosts ran a year late for this
series, and no source named the 1996 site. Nothing here comes from that sheet: the cover of the problem set
(.../1996/title.ps, the information sheet that 0c3de0f7 made a report; its PostScript decoded this time) reads
'1996 Southeast Regional Programming Contest / hosted by the University of Central Florida / Orlando, Florida /
November 9, 1996', and the region's own list of past contests (http://seusa.vanb.org/, our copy of 2026-12-12 under
seusa-1995) has '1996 SE USA Regional, University of Central Florida, Orlando, Florida'. The row named mismatch.ps
(problem D), which has no cover; the lines name title.ps. The node us-orlando-ucf, retired 2026-12-11, comes back under
its old id.

Part B, roles. data/describe/run8-2026-12-11/second-reading.json: the 14 rows with verdict `correct` say the source's
roles are not what its copy is. Each was checked against the copy and takes the reader's roles, with one provenance line
`<url> is now <roles> (was <roles>): <what> ...` (as tools/apply_hub_read_2026_12_08.py and
apply_published_read_b_2026_12_09.py did). The Codeforces Gym board of kunming-2024, now a results source, says whose
teams it shows (`field: official`, the onsite field; tools/apply_board_audit_2026_12_08.py). A row whose source no
longer has the roles the reader saw is skipped and reported. The other verdicts (wrong-contest, not-the-document,
confirm) are not applied here.

Report: data/facts-run8-2026-12-12.json (applied and held, with the reason; `ruling: true` where Fredrik's ruling is
wanted). Idempotent: a second run changes nothing.

Usage: python3 tools/apply_facts_run8_2026_12_12.py [--write]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from apply_facts_run7_2026_12_11 import add_line, apply_ops, put  # noqa: E402
from catalogue import Dumper, dump_series, load_locations, load_series  # noqa: E402

TOOL = "apply_facts_run8_2026_12_12.py"
RUN = "run8-2026-12-11"
TAIL = "(description round 2026-12-11; applied 2026-12-12)"
RTAIL = "(description round 2026-12-11, second reading; applied 2026-12-12)"

NEW = [  # (id, name, type, parent, geonameid, aliases)
    ("cz-prague-obecni-dum", "Municipal House", "institution", "cz-prague", None, ["Obecní dům", "Obecni Dum"]),
    ("kw-ardiya", "Ardiya", "city", "kw", 388071, ["Al ‘Āriḑīyah", "Al-Ardiya"]),
    ("kw-ardiya-aou", "Arab Open University Kuwait", "institution", "kw-ardiya", None, ["AOU Kuwait", "AOU"]),
    ("ps-birzeit", "Birzeit", "city", "ps", 284237, ["Bīr Zayt", "Bir Zeit"]),
    ("ps-birzeit-university", "Birzeit University", "institution", "ps-birzeit", None, None),
    ("ps-jenin", "Jenin", "city", "ps", 283506, ["Janīn"]),
    ("ps-jenin-aaup", "Arab American University", "institution", "ps-jenin", None,
     ["AAUP", "Arab American University Palestine"]),
    ("us-orlando-ucf", "University of Central Florida", "institution", "us-orlando", None, ["UCF"]),
]

SEUSA_COVER = "http://www.acm.inf.ethz.ch/ProblemSetArchive/B_US_SouthEas/1996/title.ps"
SEUSA_LIST = "http://seusa.vanb.org/"
CF20 = "https://codeforces.com/blog/entry/85881"
KRSU25 = "https://olymp.krsu.edu.kg/conteststandings/16406"
COVER_TEXT = ("'1996 Southeast Regional Programming Contest, hosted by the University of Central Florida, Orlando, "
              "Florida, November 9, 1996'")

# contest: (day, kind, was, provenance line, why)
DATES = {
    "seusa-1996": ("1996-11-09", "fill", None,
                   f"date 1996-11-09 read from {SEUSA_COVER} (the cover of the problem set, our copy of 1998-04-25, its "
                   f"PostScript decoded: {COVER_TEXT}) {TAIL}",
                   "the problem set's cover names the contest day (a document of the contest itself); the row named "
                   "mismatch.ps (problem D), which has no cover: the cover is title.ps"),
    "south-russia-2020": ("2020-11-15", "fill", None,
                          f"date 2020-11-15 read from {CF20} (the chief judge's post after the contest: 'has ended on "
                          f"November 15'; '15-го ноября состоялся Четвертьфинал') {TAIL}",
                          "past tense: 'has ended on November 15. This year the competition took place online' (copy "
                          "of 2026-12-04)"),
    "kyrgyzstan-2025": ("2025-11-02", "correct", "2025-11-01",
                        f"date 2025-11-02 (was 2025-11-01, the CMS's) read from {KRSU25} (the contest's own board on the "
                        f"KRSU judge in Bishkek: 'Начало: 02.11.2025 10:45:00' (start), 300 minutes) {TAIL}",
                        "the contest's judge prints the start 02.11.2025 10:45 (the 2 November in any time zone from UTC "
                        "to Bishkek's); the judge's boards of 2018, 2020 and 2024 give the catalogue's days; a gap of one "
                        "day, no document of the contest names the 1st"),
}

STAFF = "https://staff.ppu.edu/mousa/pcpc-palestinian-collegiate-programming-contest-"
KCPC = "https://kcpc2018.wordpress.com/history/"
NUS15, NUS18 = "http://www.comp.nus.edu.sg/~acmicpc", "https://www.comp.nus.edu.sg/~acmicpc/"
SAO = "Asia Singapore Onsite Contest"
WS = "West Siberian Regional Contest"
HIST04 = "http://icpc.baylor.edu/community/history-icpc-2004"
CPHOF04 = "https://cphof.org/standings/icpc/2004"
# contest: (operations, value for the provenance line, address(es) read, why)
PLACE = {
    "cerc-2019": ([("set", "cz-prague", "cz-prague-ctu", "CERC 2019")],
                  "Czech Technical University in Prague, Faculty of Electrical Engineering (Karlovo náměstí 13), Prague",
                  "https://contest.felk.cvut.cz/19cerc/",
                  "the contest's site (copy of 2026-12-04): 'The CERC 2019 was held from 29 Nov till 1 Dec 2019', 'hosted "
                  "by the Czech Technical University in Prague'; its location page: 'Czech Technical University - Faculty "
                  "of Electrical Engineering, Karlovo náměstí 13, Prague'; the CMS's one physical site is at Prague"),
    "east-siberia-2024": ([("set", "ru-krasnoyarsk", "ru-krasnoyarsk-sfu", None),
                           ("set", "ru-irkutsk", "ru-irkutsk-isu", None),
                           ("set", "ru-ulan-ude", "ru-ulan-ude-bsu", None)],
                          "Krasnoyarsk (IKIT, Siberian Federal University); Irkutsk (IMIT, Irkutsk State University); "
                          "Ulan-Ude (Buryat State University)",
                          "https://ikit.sfu-kras.ru/olimp/icpc ('ICPC сезон 2024/25', our Wayback copy of 2026-11-26)",
                          "the season's page, with the 13 teams that advanced (results), lists the venues ('Площадки "
                          "проведения'): Krasnoyarsk, Kirenskogo 26 (ИКИТ СФУ); Irkutsk, Gagarina 20 (ИМИТ ИГУ); Ulan-Ude, "
                          "Smolina 24a (БГУ); the CMS's city-level site in each becomes the institution; its Norilsk and "
                          "Chita sites, not on the page, stay"),
    "kuwait-2014": ([("set", "kw", "kw-ardiya-aou", "arabou")], "Arab Open University (AOU), Kuwait", KCPC,
                    "the organisers' history page ('the result of all previous contests', copy of 2026-12-10): "
                    "'KCPC-2014 : Host : AOU (Arab Open University)', with its winners; the CMS's one physical site, "
                    "'arabou', is at the country; the AOU's Kuwait branch is in Ardiya (a new city, GeoNames 388071)"),
    "kuwait-2016": ([("set", "kw", "kw-ardiya-aou", "arabou")], "Arab Open University (AOU), Kuwait", KCPC,
                    "the organisers' history page ('the result of all previous contests', copy of 2026-12-10): "
                    "'KCPC-2016 : Host : AOU (Arab Open University)', with its winners; the CMS's one physical site, "
                    "'arabou', is at the country; the AOU's Kuwait branch is in Ardiya"),
    "neerc-2003": ([("add", "ru-barnaul")],
                   "St Petersburg – Barnaul – Yerevan (Barnaul added; St Petersburg and Yerevan already on record)",
                   "https://neerc.ifmo.ru/archive/2003/problems.pdf",
                   "every page of the problem set as sat is headed 'St Petersburg – Barnaul – Yerevan, November 26, "
                   "2003' (copies of 2018-12-22 and 2023-03-22); St Petersburg (ITMO) and Yerevan are on record, Barnaul "
                   "is not; the record's other physical entries are the CMS's subregion groups placed at each "
                   "subregion's host, which the header does not name as sites (left as they are)"),
    "palestine-2014": ([("set", "ps", "ps-jenin-aaup", "West Bank")], "Arab American University, Jenin", STAFF,
                       "the series' history by its director (copy of 2026-12-10), past tense: 'ولقد استضافت المسابقة في "
                       "السنوات التالية الجامعة العربية الامريكية في 2014 و 2015' (the contest was hosted by the Arab "
                       "American University in 2014 and 2015); the CMS's one physical site ('West Bank') is at the country"),
    "palestine-2018": ([("set", "ps", "ps-birzeit-university", "West Bank")], "Birzeit University, Birzeit", STAFF,
                       "the series' history by its director (copy of 2026-12-10), past tense: 'وتم عقدها في 2018 في جامعة "
                       "بيرزيت' (it was held in 2018 at Birzeit University); the CMS's 'West Bank' site is at the country "
                       "(its 'unofficial' group stays)"),
    "seusa-1996": ([("add", "us-orlando-ucf")], "University of Central Florida, Orlando, Florida", SEUSA_COVER,
                   "the problem set's own cover (a document of the contest, not the progress sheet the 2026-12-11 "
                   "placement came from) and the region's list of past contests both name UCF; the row named "
                   "mismatch.ps, which has no cover"),
    "singapore-2015": ([("set", "sg-singapore", "sg-singapore-nus", SAO)],
                       "National University of Singapore, School of Computing (COM1 Seminar Room 1), Kent Ridge campus",
                       NUS15, "the contest's page after it (copy of 2016-03-04, winners named): 'NUS School of Computing "
                       "is pleased to host the Regional Contest at the National University of Singapore Kent Ridge "
                       "campus'; the contest 09.00-14.00 on 10 December 2015 in NUS SoC COM1 SR1"),
    "singapore-2018": ([("set", "sg-singapore", "sg-singapore-nus", SAO)],
                       "National University of Singapore, School of Computing (COM1 Seminar Room 1), Kent Ridge campus",
                       NUS18, "the contest's page after it (copy of 2026-12-10, winners named): 'NUS School of Computing "
                       "is pleased to have hosted the 2018 ICPC Asia Singapore Regional Contest at the National "
                       "University of Singapore Kent Ridge campus'; the contest 09.00-14.00 on 13 December 2018 in NUS "
                       "SoC COM1 SR1; the placeholder location text 'xxxx' becomes the place"),
    "tehran-2000": ([("set", "ir-tehran", "ir-tehran-sut", None)], "Sharif University of Technology, Tehran",
                    "https://icpc.sharif.edu/2000/ and https://icpc.ir/2000/A.doc",
                    "the contest's site after it: 'Asia Region - Tehran Site, November 1-2, 2000, Hosted by Sharif "
                    "University of Technology. The contest is over!'; every statement is headed 'Asia Region, Tehran "
                    "Site, Sharif University of Technology, 1-2 Nov. 2000'; the one physical site is at Tehran"),
    "west-siberia-2019": ([("add", "ru-novosibirsk-nstu")], "Novosibirsk State Technical University (NSTU), Novosibirsk",
                          "https://olymp.nstu.ru/contests/downloadproblems/51",
                          "the problem set as sat (copy of 2023-04-02): every page headed 'Novosibirsk 2019, NSTU', "
                          "titled 'ICPC 2019 West Siberian Regional Contest, Novosibirsk, October 26, 2019'; the "
                          "subregion page names NSTU the host; only CMS administrative entries on record"),
    "west-siberia-2022": ([("set", "ru-novosibirsk", "ru-novosibirsk-nstu", WS)],
                          "Novosibirsk State Technical University (NSTU), Novosibirsk",
                          "https://olymp.nstu.ru/contests/downloadproblems/58",
                          "the problem set as sat (copy of 2023-04-02): every page headed 'Novosibirsk 2022, NSTU', "
                          "titled 'The 2022 ICPC West Siberian Regional Contest, Novosibirsk, November 17, 2022'; the "
                          "CMS's one physical site is at Novosibirsk"),
    "wf-2004": ([("set", "cz-prague", "cz-prague-obecni-dum", None)], "Municipal House (Obecní dům), Prague", HIST04,
                "ICPC's own history page (Wayback 2014-11-29, in our copy of the website http://icpc.baylor.edu/icpc/finals):"
                " seventy-three teams 'competed ... at The 28th Annual ACM International Collegiate Programming Contest "
                "World Finals ... on March 31, 2004, and hosted at the Obecni Dum, Prague by Czech Technical University "
                "in Prague'; cphof's standings, the reader's copy, give 'Venue: Municipal House (Obecni Dum) Prague'"),
}

# provenance lines that say more than `location <value> read from <address>`
LINE = {
    "seusa-1996": (f"location University of Central Florida, Orlando, Florida read from {SEUSA_COVER} (the cover of the "
                   f"problem set, our copy of 1998-04-25, its PostScript decoded: {COVER_TEXT}) and {SEUSA_LIST} (the "
                   "region's list of past contests, our copy of 2026-12-12: '1996 SE USA Regional, University of Central "
                   "Florida, Orlando, Florida'); the placement taken back out on 2026-12-11 had only the progress "
                   f"sheet's 'UCF', which is not used here {TAIL}"),
    "wf-2004": (f"location Municipal House (Obecní dům), Prague read from {HIST04} (ICPC's history page, Wayback "
                "2014-11-29: 'hosted at the Obecni Dum, Prague by Czech Technical University in Prague') and "
                f"{CPHOF04} ('Venue: Municipal House (Obecni Dum) Prague, Czechia') {TAIL}"),
}

TEXT = {"singapore-2018": ("xxxx", "National University of Singapore, School of Computing, Kent Ridge campus, Singapore")}

# (contest, fact): (why, ruling wanted)
HELD = {
    ("kyrgyzstan-2018", "location"): (
        "announced venue only: the subregion page (copy of 2018-11-08, after the contest of 4 November) says the contest "
        "'will take place in Bishkek in .' and names KRSU in its standing host table; announced venues are left as they "
        "are (Fredrik, 2026-12-12); a report written after the contest would settle it, as KRSU's news did for 2019",
        False),
    ("slovenia-2022", "location"): (
        "already at the University of Ljubljana; the UPM's news after the final (https://tekmovanja.acm.si/?q=upm, in our "
        "copy of https://tekmovanja.acm.si/?q=node/729, Wayback 2026-12-05): 'Finale je bilo letos na FRI v Ljubljani' "
        "(this year the final was at FRI in Ljubljana), the teams from Maribor and Koper coming to it; the record also "
        "has physical sites at the University of Maribor and the University of Primorska (Koper), the UPM's venues for "
        "its preliminary rounds: whether those two go, or become administrative, is a ruling", True),
    ("tehran-2001", "location"): (
        "already at Sharif University of Technology (placed 2026-12-10 from https://icpc.sharif.edu/2001/); only the "
        "free-text location differs", False),
}

KRSU_PAGE = "the KRSU judge's results page alone"
# (contest, url): (what the copy is, extra fields)
ROLES = {
    ("kunming-2024", "https://codeforces.com/gym/105588/standings"): (
        "the Codeforces Gym's final standings of the contest, teams against problems A to M (482 entries, the onsite "
        "field: university teams with their members, as on the official board of 486), not a website; field official",
        {"field": "official"}),
    ("kyrgyzstan-2018", "https://olymp.krsu.kg/conteststandings/177"): (
        f"{KRSU_PAGE} ('Kyrgyzstan Subregional 2018', 44 teams against problems A to I), not a website", {}),
    ("kyrgyzstan-2020", "https://olymp.krsu.kg/conteststandings/313"): (
        f"{KRSU_PAGE} ('ICPC Kyrgyzstan Regional 2020', 78 teams against problems A to H), not a website", {}),
    ("kyrgyzstan-2024", "https://olymp.krsu.edu.kg/conteststandings/16214"): (
        "the KRSU judge's board, attempts and times per problem A to I for 42 teams: a scoreboard, not bare standings",
        {}),
    ("kyrgyzstan-2025", "https://olymp.krsu.kg/conteststandings/16406"): (
        "the KRSU judge's board as it stood at the freeze: no solve after 3:59 of 300 minutes, 53 pending '?' cells; the "
        "judge never unfroze it", {}),
    ("kyrgyzstan-2025", "https://olymp.krsu.edu.kg/conteststandings/16406"): (
        "the same board (the address redirects to olymp.krsu.kg/conteststandings/16406), frozen at 4:00 with 53 "
        "pending '?' cells, not standings", {}),
    ("mausa-2012", "http://midatl.radford.edu/docs/scoreboard/"): (
        "the PC^2 summary of the 2012 Mid-Atlantic USA Regional Contest, attempts/time per problem A to H for 173 teams: "
        "a scoreboard, not bare standings", {}),
    ("neerc-1998", "http://neerc.ifmo.ru/archive/1998/standings.html"): (
        "byte for byte the scoreboard at nerc.itmo.ru (per-problem tries, A to H, 86 teams)", {}),
    ("neerc-1999", "http://neerc.ifmo.ru/archive/1999/standings.html"): (
        "byte for byte the scoreboard at nerc.itmo.ru (per-problem attempts, A to H, 84 teams)", {}),
    ("neerc-2003", "http://neerc.ifmo.ru/regional/standings.html"): (
        "the final results of 2003-12-24, attempts and times per problem A to K for 115 teams: a scoreboard", {}),
    ("palestine-2014", STAFF): (
        "a history of the whole series (2012-2020) on its director's staff page, naming each year's host; not this "
        "edition's website", {}),
    ("palestine-2018", STAFF): (
        "a history of the whole series (2012-2020) on its director's staff page, naming each year's host; not this "
        "edition's website", {}),
    ("south-russia-2018", "https://codeforces.com/blog/entry/62570"): (
        "a Codeforces blog post announcing the online mirror after the contest ('has ended on October 16', 72 teams "
        "onsite in Saratov); not the organisers' website", {}),
    ("south-russia-2020", CF20): (
        "a Codeforces blog post announcing the online mirror after the contest ('has ended on November 15', online, 108 "
        "teams); not the organisers' website", {}),
}


def insert_nodes(L: list, new: list) -> list:
    """The insertion of apply_facts_run7 (tree order: before the first later sibling, else after the parent's
    subtree); the ids inserted."""
    ids = {n["id"] for n in L}
    done = []
    for nid, name, typ, parent, gid, aliases in new:
        if nid in ids:
            continue
        node = {"id": nid, "name": name, "type": typ, "parent": parent}
        if gid:
            node["geonameid"] = gid
        if aliases:
            node["aliases"] = aliases
        par = {n["id"]: n.get("parent") for n in L}

        def under(x, top):
            while x:
                if x == top:
                    return True
                x = par.get(x)
            return False
        pi = next(i for i, n in enumerate(L) if n["id"] == parent)
        end = pi + 1
        while end < len(L) and under(L[end]["id"], parent):
            end += 1
        at = next((i for i in range(pi + 1, end) if L[i].get("parent") == parent and L[i]["id"] > nid), end)
        L.insert(at, node)
        ids.add(nid)
        done.append(nid)
    return done


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    base = ROOT / "data" / "describe" / RUN
    rows = [r for r in json.loads((base / "contest-facts.json").read_text()) if r["class"] in ("conflict", "fills-blank")]
    keyed = {(r["contest"], r["fact"]): r for r in rows}
    assert len(keyed) == len(rows) == 20, (len(keyed), len(rows))
    table = {(k, "date") for k in DATES} | {(k, "location") for k in PLACE}
    assert not table & set(HELD), table & set(HELD)
    if set(keyed) != table | set(HELD):
        print("not decided:", sorted(set(keyed) - table - set(HELD)), "not a row:", sorted(table | set(HELD) - set(keyed)))
        return 1
    second = [r for r in json.loads((base / "second-reading.json").read_text()) if r["verdict"] == "correct"]
    rkeyed = {(r["contest"], r["url"]): r for r in second}
    assert len(rkeyed) == len(second) == 14, (len(rkeyed), len(second))
    if set(rkeyed) != set(ROLES):
        print("roles not decided:", sorted(set(rkeyed) - set(ROLES)), "not a row:", sorted(set(ROLES) - set(rkeyed)))
        return 1
    LOC = load_locations()
    new_ids = {n[0] for n in NEW}
    for nid, _n, _t, parent, _g, _a in NEW:
        assert parent in LOC or parent in new_ids, parent
    series = load_series()
    where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    applied, roles_done, touched, skipped = [], [], set(), []
    for cid, (day, kind, was, line, why) in DATES.items():
        r = keyed[(cid, "date")]
        assert r["value"] == day, (cid, r["value"], day)
        sid, c = where[cid]
        y = int(cid.rsplit("-", 1)[1])
        assert abs(int(day[:4]) - y) <= 1, cid
        have = str(c.get("date") or "")
        if kind == "fill" and have and have != day:
            skipped.append({"contest": cid, "fact": "date", "why": f"no longer blank: {have}"}); continue
        if kind == "correct" and have not in (was, day):
            skipped.append({"contest": cid, "fact": "date", "why": f"the record now has {have}, not {was}"}); continue
        before = json.dumps(c, sort_keys=True, ensure_ascii=False)
        put(c, "date", day)
        add_line(c, line)
        if json.dumps(c, sort_keys=True, ensure_ascii=False) != before:
            touched.add(sid)
            applied.append({"contest": cid, "fact": "date", "kind": kind, "value": day, "was": have or None,
                            "from": r["from"], "why": why, "line": line})
    for cid, (ops, value, address, why) in PLACE.items():
        r = keyed[(cid, "location")]
        for op in ops:
            target = op[2] if op[0] == "set" else op[1]
            assert target in LOC or target in new_ids, (cid, op)
        sid, c = where[cid]
        before = json.dumps(c, sort_keys=True, ensure_ascii=False)
        changed = apply_ops(c, ops)
        line = LINE.get(cid) or f"location {value} read from {address} {TAIL}"
        if changed:
            add_line(c, line)
            if cid in TEXT and c.get("location") == TEXT[cid][0]:
                c["location"] = TEXT[cid][1]
                changed.append(f"location text {TEXT[cid][0]!r} -> {TEXT[cid][1]!r}")
        if json.dumps(c, sort_keys=True, ensure_ascii=False) != before:
            touched.add(sid)
            applied.append({"contest": cid, "fact": "location", "kind": "place", "value": r["value"],
                            "operations": changed, "from": r["from"], "read": address, "why": why, "line": line})
    for (cid, url), (what, extra) in ROLES.items():
        r = rkeyed[(cid, url)]
        sid, c = where[cid]
        s = next((x for x in c.get("sources") or [] if x["url"] == url), None)
        if s is None:
            skipped.append({"contest": cid, "url": url, "why": "no such source any more"}); continue
        new = list(r["roles"])
        if s["roles"] == new and all(s.get(k) == v for k, v in extra.items()):
            continue
        if s["roles"] != new and s["roles"] != r["catalogue_roles"]:
            skipped.append({"contest": cid, "url": url, "why": f"roles now {s['roles']}, read as {r['catalogue_roles']}"})
            continue
        was = list(s["roles"])
        s["roles"] = new
        s.update(extra)
        norm = cat.normalise_source(s)
        s.clear()
        s.update(norm)
        line = f"{url} is now {'/'.join(new)} (was {'/'.join(was)}): {what} {RTAIL}"
        add_line(c, line)
        touched.add(sid)
        roles_done.append({"contest": cid, "url": url, "roles": new, "was": was, **extra, "why": r["evidence"],
                           "line": line})
    held = [{"contest": k[0], "fact": k[1], "value": keyed[k]["value"], "catalogue": keyed[k]["catalogue"],
             "from": keyed[k]["from"], "why": w, "ruling": rl} for k, (w, rl) in sorted(HELD.items())]
    new_nodes = [n for n in NEW if n[0] not in LOC]
    print(f"{len(applied)} facts applied ({sum(x['fact'] == 'date' and x['kind'] == 'fill' for x in applied)} dates "
          f"filled, {sum(x['fact'] == 'date' and x['kind'] == 'correct' for x in applied)} corrected, "
          f"{sum(x['fact'] == 'location' for x in applied)} placed); {len(roles_done)} roles corrected; {len(held)} held "
          f"({sum(h['ruling'] for h in held)} want a ruling); {len(touched)} series files; {len(new_nodes)} new nodes"
          + (f"; skipped {skipped}" if skipped else ""))
    if not a.write:
        for x in applied:
            print(" ", x["contest"], x["fact"], "|", x.get("value") if x["fact"] == "date" else "; ".join(x["operations"]),
                  "|", f"was {x['was']}" if x.get("was") else "")
        for x in roles_done:
            print(" ", x["contest"], "roles", x["url"], x["was"], "->", x["roles"])
        for n in new_nodes:
            print("  new", n[0], "|", n[1])
        print("  files:", ", ".join(["locations.yaml"] * bool(new_nodes) + [f"series/{s}.yaml" for s in sorted(touched)]))
        return 0
    p = ROOT / "locations.yaml"
    text = p.read_text()
    hdr = "".join(l for l in text.splitlines(True) if l.startswith("#"))
    doc = yaml.safe_load(text)
    insert_nodes(doc["locations"], NEW)
    new_text = hdr + yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100)
    if new_text != text:
        p.write_text(new_text)
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
    out = ROOT / "data" / "facts-run8-2026-12-12.json"
    if applied or roles_done or not out.exists():
        out.write_text(json.dumps({"run": RUN, "applied": applied, "roles": roles_done, "held": held,
                                   "new_nodes": [n[0] for n in new_nodes]}, indent=1, ensure_ascii=False) + "\n")
    print(f"written: {'locations.yaml, ' if new_text != text else ''}{len(touched)} series files"
          + (f", {out.relative_to(ROOT)}" if applied or roles_done else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
