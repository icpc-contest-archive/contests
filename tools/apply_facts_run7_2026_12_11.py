#!/usr/bin/env python3
"""Apply the contest facts of the description round run7-trimmed (2026-12-10) that a document settles (Fredrik,
2026-12-10: "update the locations when we have proper data"; dates likewise when a document clearly states the
contest day).

The round listed 70 facts that fill a blank or differ from the catalogue
(data/describe/run7-trimmed-2026-12-10/contest-facts.json: 49 conflict, 21 fills-blank), nearly all read from the
Northern Eurasia subregion pages (neerc.ifmo.ru/subregions/<name>.html, one page per subregion, our copy of each
pinned to the edition's time). Each row was read against the contest's record and the copy; the table below is
the decision for every one of them.

Dates (DEFINITIONS.md, "The date of a contest"; ruling of 2026-11-26):
  fill     a blank date from a page that says the contest "took place ... on <day>" (past tense, a copy made
           after the contest, within a year of the contest's own season);
  correct  the record's day (the sheet's, from the CMS) changed to the day the organisers' own page or programme
           prints for the contest itself.
  Not applied: "will take place" (an announcement), a day contradicting the season (after the final the contest
  feeds), and a gap of a week or more that no second document settles.
Places (DEFINITIONS.md, "Locations"; the operations of tools/place_from_documents_3_2026_12_10.py):
  add      the document's place becomes a physical site (the record has only the CMS's administrative entries, or
           none at that place); administrative entries are never touched, sites never removed;
  set      the one physical site on record at `was` (city level) becomes the institution the page names.
  Only from a copy that reports the contest as held ("took place", or the edition's page with its standings); a
  page that announces the host ("will take place") is a planned venue and is held. New institutions go under their
  city, a new city carries its GeoNames id; nodes are inserted in tree order.
The free-text `location` is left as it is (none of these is blank). Each applied fact gets one provenance line
`<fact> <value> read from <address> (description round 2026-12-10; applied 2026-12-11)`. Report:
data/facts-run7-2026-12-11.json (applied and held, with the reason; `ruling: true` where Fredrik's ruling is
wanted). Idempotent: a second run changes nothing.

Usage: python3 tools/apply_facts_run7_2026_12_11.py [--write]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from catalogue import Dumper, dump_series, load_locations, load_series  # noqa: E402

TOOL = "apply_facts_run7_2026_12_11.py"
RUN = "run7-trimmed-2026-12-10"
TAIL = "(description round 2026-12-10; applied 2026-12-11)"

NEW = [  # (id, name, type, parent, geonameid, aliases)
    ("az-khirdalan", "Khirdalan", "city", "az", 585915, ["Xırdalan"]),
    ("az-khirdalan-qafqaz", "Qafqaz University", "institution", "az-khirdalan", None, ["Qafqaz Universiteti"]),
    ("ge-batumi-bsu", "Batumi Shota Rustaveli State University", "institution", "ge-batumi", None,
     ["Shota Rustaveli Batumi State University"]),
    ("ge-kutaisi-atsu", "Akaki Tsereteli State University", "institution", "ge-kutaisi", None, ["ATSU"]),
    ("ge-tbilisi-btu", "Business and Technology University", "institution", "ge-tbilisi", None, ["BTU"]),
    ("ge-tbilisi-freeuni", "Free University of Tbilisi", "institution", "ge-tbilisi", None, ["Freeuni"]),
    ("ge-tbilisi-sangu", "Saint Andrew the First-Called Georgian University of the Patriarchy of Georgia", "institution",
     "ge-tbilisi", None, ["SANGU", "St. Andrew the First-Called Georgian University"]),
    ("ge-tbilisi-sokhumi", "Sokhumi State University", "institution", "ge-tbilisi", None, ["Sukhumi State University"]),
    ("kz-almaty-kaznu", "Al-Farabi Kazakh National University", "institution", "kz-almaty", None,
     ["Kazakhstan National University", "Kazakh National University", "KazNU"]),
    ("kz-astana-nazarbayev", "Nazarbayev University", "institution", "kz-astana", None, None),
]

SUB = "the subregion page"
TOOK = "past tense, copy made after the contest"

# contest: (day, kind, was, why)
DATES = {
    "armenia-2004": ("2004-10-31", "fill", None, f"{SUB}: 'took place in Yerevan on October 31, 2004' ({TOOK})"),
    "armenia-2005": ("2005-10-30", "fill", None, f"{SUB}: 'took place in Yerevan on October 30, 2005' ({TOOK})"),
    "azerbaijan-2005": ("2005-11-13", "fill", None, f"{SUB}: 'took place in Baku on November 13, 2005' ({TOOK})"),
    "central-russia-2006": ("2006-10-12", "fill", None, f"{SUB}: 'took place in Rybinsk on October 12, 2006' ({TOOK})"),
    "central-russia-2007": ("2007-10-18", "fill", None, f"{SUB}: 'took place in Rybinsk on October 18, 2007' ({TOOK})"),
    "georgia-2004": ("2004-10-31", "fill", None, f"{SUB}: 'Azerbaijan and Georgia subregional contest took place in Tbilisi "
                     "on October 31, 2004' ({TOOK})"),
    "georgia-2005": ("2005-10-30", "fill", None, f"{SUB}: 'took place in Tbilisi on October 30, 2005' ({TOOK}); it sat "
                     "north-russia-2005's set, which the Northern contest ran on 29 October: its own page names the 30th, "
                     "kept and listed for a look (shared-set rule)"),
    "kyrgyzstan-2004": ("2004-11-04", "fill", None, f"{SUB}: 'took place in Bishkek on November 4, 2004' ({TOOK})"),
    "moscow-2004": ("2004-10-23", "fill", None, f"{SUB}: 'took place in Moscow on October 23, 2004' ({TOOK})"),
    "moscow-2006": ("2006-10-21", "fill", None, f"{SUB}: 'took place in Moscow on October 21, 2006' ({TOOK})"),
    "north-russia-2003": ("2003-11-01", "fill", None, f"{SUB}: 'took place in St Petersburg on November 1, 2003' ({TOOK})"),
    "north-russia-2004": ("2004-10-30", "fill", None, f"{SUB}: 'took place in St Petersburg on October 30, 2004' ({TOOK})"),
    "north-russia-2005": ("2005-10-29", "fill", None, f"{SUB}: 'took place in St Petersburg on October 29, 2005' ({TOOK})"),
    "south-russia-2005": ("2005-10-13", "fill", None, f"{SUB}: 'took place in Saratov on October 13, 2005' ({TOOK})"),
    "south-russia-2007": ("2007-10-13", "fill", None, f"{SUB}: 'took place in Saratov on October 13, 2007' ({TOOK})"),
    "west-neerc-2007": ("2007-10-25", "fill", None, f"{SUB}: 'took place in Minsk on October 25, 2007' ({TOOK})"),
    "west-siberia-2004": ("2004-11-04", "fill", None, f"{SUB}: 'took place in Novosibirsk on November 4, 2004' ({TOOK})"),
    "west-siberia-2005": ("2005-10-28", "fill", None, f"{SUB}: 'took place in Novosibirsk on October 28, 2005' ({TOOK})"),
    "west-siberia-2006": ("2006-11-09", "fill", None, f"{SUB}: 'took place in Novosibirsk on November 9, 2006' ({TOOK})"),
    "west-siberia-2007": ("2007-11-07", "fill", None, f"{SUB}: 'took place in Novosibirsk on November 7, 2007' ({TOOK})"),
    "azerbaijan-2014": ("2014-11-08", "correct", "2014-11-09", f"{SUB} (copy of 2014-12-27): 'took place in Khirdalan on "
                        "November 8, 2014'; the CMS's day was the Sunday after (Georgia's and Kazakhstan's subregionals "
                        "also ran on the 8th)"),
    "south-russia-2014": ("2014-10-21", "correct", "2014-10-22", "the organisers' programme (contest.sgu.ru): 21.10.2014 "
                          "'Основной тур соревнований' (the main round) 9:30-15:00; on the 22nd an excursion and the problem "
                          "analysis (also read so in run5)"),
    "west-neerc-2014": ("2014-11-05", "correct", "2014-11-06", f"{SUB} (copy of 2014-12-01): 'took place in Minsk on "
                        "November 5, 2014'; the CMS's day is one later"),
    "west-neerc-2015": ("2015-11-04", "correct", "2015-11-03", f"{SUB} (copy of 2016-03-18): 'took place in Minsk on "
                        "November 4, 2015'; the CMS's day is one earlier"),
}

YSU, BEU, QU = "am-yerevan-ysu", "az-baku-engineering", "az-khirdalan-qafqaz"
KAZ = [("add", "kz-almaty-kaznu"), ("add", "kz-astana-nazarbayev")]
HOST = "'Host city' and 'Host university' of"
# contest: (operations, why)
PLACE = {
    "armenia-2016": ([("add", YSU)], f"{HOST} {SUB}; took place in Yerevan on 22 October 2016; only CMS administrative entries on record"),
    "armenia-2018": ([("add", YSU)], f"{HOST} {SUB}; took place in Yerevan on 27 October 2018; only CMS administrative entries on record"),
    "armenia-2022": ([("add", YSU)], f"{HOST} {SUB}; took place in Yerevan on 29 October 2022; only CMS administrative entries on record"),
    "armenia-2023": ([("set", "am-yerevan", YSU, "Armenia Regional Contest")],
                     f"{HOST} the 2023 page (copy of 2023-12-04, with the standings); the CMS's one site is at Yerevan"),
    "azerbaijan-2013": ([("add", QU)], f"{HOST} {SUB}: Khirdalan, Qafqaz University; took place in Khirdalan on 3 November 2013"),
    "azerbaijan-2014": ([("add", QU)], f"{HOST} {SUB}: Khirdalan, Qafqaz University; took place in Khirdalan on 8 November 2014"),
    "azerbaijan-2015": ([("add", QU)], f"{HOST} {SUB}: Khirdalan, Qafqaz University; took place in Khirdalan on 24 October 2015"),
    "azerbaijan-2016": ([("add", "az-khirdalan")],
                        f"{SUB}: took place in Khirdalan on 22 October 2016; it still names Qafqaz University as host, which "
                        "Baku Engineering University succeeded on its Khirdalan campus in 2016: only the city is placed"),
    "azerbaijan-2018": ([("add", BEU)], f"{HOST} {SUB}: Baku, Baku Engineering University; took place in Baku on 27 October 2018"),
    "azerbaijan-2022": ([("set", "az-baku", BEU, "Azerbaijan Regional Contest")],
                        f"{HOST} {SUB}; took place in Baku on 20 November 2022; the CMS's one site is at Baku"),
    "azerbaijan-2023": ([("set", "az-baku", BEU, "Azerbaijan Regional Contest")],
                        f"{HOST} the 2023 page (copy of 2024-04-16, after both contest days); the CMS's one site is at Baku"),
    "beijing-2003": ([("set", "cn-beijing", "cn-beijing-tsinghua", "Asia - Beijing")],
                     "the organisers' Result Report: held at Tsinghua University, Beijing, on 26 October 2003"),
    "georgia-2014": ([("add", "ge-tbilisi-sokhumi"), ("add", "ge-batumi-bsu"), ("add", "ge-tbilisi-sangu")],
                     f"{SUB}: host cities Tbilisi, Batumi; host universities Sokhumi SU, Batumi Shota Rustaveli SU, Saint "
                     "Andrew the First-Called Georgian University; took place on 8 November 2014"),
    "georgia-2015": ([("add", "ge-tbilisi-sokhumi"), ("add", "ge-batumi-bsu"), ("add", "ge-tbilisi-freeuni")],
                     f"{SUB}: host cities Tbilisi, Batumi; host universities Sokhumi SU, Batumi Shota Rustaveli SU, Free "
                     "University of Tbilisi; took place on 8 November 2015"),
    "georgia-2018": ([("add", "ge-tbilisi-sokhumi"), ("add", "ge-kutaisi-atsu"), ("add", "ge-tbilisi-btu")],
                     f"{SUB}: host cities Tbilisi, Kutaisi; host universities Sokhumi SU, Akaki Tsereteli SU (Kutaisi), "
                     "Business and Technology University; took place on 27 October 2018"),
    "kazakhstan-2011": ([("add", "kz-almaty-kaznu")], f"{HOST} {SUB}: Almaty, Kazakhstan National University; took place on 29 October 2011"),
    "kazakhstan-2014": (KAZ, f"{SUB}: host cities Almaty, Astana; host universities Kazakhstan National University, "
                        "Nazarbayev University; took place on 8 November 2014"),
    "kazakhstan-2016": (KAZ, f"{SUB}: host cities Almaty, Astana; host universities Kazakhstan National University, "
                        "Nazarbayev University; took place on 22 October 2016"),
    "kazakhstan-2018": (KAZ, f"{SUB}: host cities Almaty, Astana; host universities Kazakhstan National University, "
                        "Nazarbayev University; took place on 27 October 2018"),
    "kyrgyzstan-2013": ([("add", "kg-bishkek-krsu")], f"{HOST} {SUB}: Bishkek, Kyrgyz-Russian Slavic University; took place "
                        "on 26 October 2013 (the reader said medium; the copy states it plainly)"),
    "west-neerc-2014": ([("add", "by-minsk-bsu")], f"{HOST} {SUB}: Minsk, Belarusian State University; took place on "
                        "5 November 2014 (the reader said medium; the copy states it plainly)"),
    "west-neerc-2015": ([("add", "by-minsk-bsu")], f"{HOST} {SUB}: Minsk, Belarusian State University; took place on "
                        "4 November 2015 (the reader said medium; the copy states it plainly)"),
}

# the provenance value where the place applied is less than the fact read
PROV = {"azerbaijan-2016": "Khirdalan (the page names Qafqaz University as host; only the city is placed)"}

ANN = "announced venue only: the page says the contest 'will take place'"
BULK = "; the host is the one of the editions around it (ruling wanted, can be one for all such pages)"
# (contest, fact): (why, ruling wanted)
HELD = {
    ("azerbaijan-2011", "date"): ("announcement only: 'will take place in Baku on November 6, 2011' (the copy of 2011-11-14 "
                                  "was never updated); one day from the CMS's 5 November, which stays", False),
    ("central-russia-2011", "date"): ("announcement only: 'will take place in Rybinsk on October 13, 2011' (copy of "
                                      "2011-11-07); one day from the CMS's 12 October, which stays", False),
    ("far-east-russia-2011", "date"): ("announcement only: 'will take place in Vladivostok on October 30, 2011' (copy of "
                                       "2011-11-07); one day from the CMS's 29 October, which stays", False),
    ("west-neerc-2011", "date"): ("announcement only: 'will take place in Minsk on October 26, 2011' (copy of 2011-11-07); "
                                  "one day from the CMS's 27 October, which stays", False),
    ("far-east-russia-2015", "date"): ("the page (copy of 2016-03-18) says it took place on 31 October 2015, the CMS has "
                                       "14 November: a gap of two weeks, and no other document we hold names the day", True),
    ("georgia-2022", "date"): ("the page says it took place on December 20, 2022, after nerc-2022 (7 December 2022), the "
                               "final it feeds: a misprint of 20 November (the CMS's day, also Azerbaijan's) by all signs; kept", False),
    ("kazakhstan-2022", "date"): ("announcement only ('will take place in Almaty, Astana on October 29, 2022'; the copy of "
                                  "2023-02-08 was never updated); but the record's 1 October looks like a CMS placeholder: it "
                                  "sat the shared set north-russia-2022, whose five other members are dated 29 October, which "
                                  "the shared-set rule would give; a gap of four weeks", True),
    ("uzbekistan-2005", "date"): ("announcement only ('will take place in Tashkent on October 30, 2005', copy of 2006-05-03); "
                                  "it sat north-russia-2005's set, which Northern ran on 29 and Georgia on 30 October", True),
    ("armenia-2019", "location"): (f"{ANN} in Yerevan on October 26, 2019' (copy of 2019-10-22, before it){BULK}", True),
    ("armenia-2021", "location"): (f"{ANN} in Yerevan on December 11, 2021' (copy of 2022-05-25, never updated){BULK}", True),
    ("azerbaijan-2019", "location"): (f"{ANN} in Baku on November 10, 2019' (copy of 2019-12-02, never updated){BULK}", True),
    ("azerbaijan-2021", "location"): (f"{ANN} in Baku on December 11, 2021' (copy of 2022-05-25, never updated){BULK}", True),
    ("georgia-2013", "location"): (f"{ANN} in Tbilisi, Batumi on October 26, 2013' (copy of 2013-12-11, never updated){BULK}", True),
    ("georgia-2016", "location"): (f"{ANN} in Tbilisi, Batumi on November 13, 2016' (copy of 2016-11-09, before it){BULK}", True),
    ("georgia-2017", "location"): (f"{ANN} in Tbilisi, Kutaisi on November 4, 2017' (copy of 2017-11-08, never updated){BULK}", True),
    ("georgia-2019", "location"): (f"{ANN} in Tbilisi, Kutaisi on November 10, 2019' (copy of 2019-11-01, before it){BULK}", True),
    ("georgia-2021", "location"): (f"{ANN} in Tbilisi, Kutaisi on December 26, 2021' (copy of 2022-05-25, never updated){BULK}", True),
    ("kyrgyzstan-2019", "location"): (f"{ANN} in Bishkek on November 3, 2019' (copy of 2019-10-25, before it){BULK}", True),
    ("west-neerc-2019", "location"): (f"{ANN} in Minsk on October 24, 2019' (copy of 2019-11-05, never updated){BULK}", True),
    ("central-russia-2019", "location"): (f"{ANN} in Yaroslavl on October 25-27, 2019' (copy of 2019-10-22, before it): host "
                                          "Yaroslavl State University; the record's one entry is the CMS's administrative group "
                                          "at Rybinsk, the host city of the earlier editions", True),
    ("georgia-2022", "location"): ("took place in Tbilisi and Kutaisi, host universities Sokhumi SU, Akaki Tsereteli SU and "
                                   "International Black Sea University; the record's one physical site is at Tbilisi and the "
                                   "page names two Tbilisi hosts, so it cannot be set to one; the same page misprints the day", True),
    ("azerbaijan-2024", "location"): ("already at Baku Engineering University (placed 2026-12-10); only the free-text location "
                                      "differs", False),
    ("bapc-2007", "location"): ("already at the University of Twente, Enschede; only the free-text location differs", False),
    ("central-america-2014", "location"): ("ITESO is already where both CMS entries point; only the free-text spelling differs "
                                           "(the 'Mexico and Central America Regional Finals' entry is typed administrative: "
                                           "whether it is the physical site is not this document's to settle)", False),
}


def clean(v):
    return re.sub(r"\s+", " ", str(v).replace('"', "")).strip()


def put(c, key, value):
    """c[key] = value in place; a new key goes where the catalogue's key order has it (catalogue.CONTEST_KEY_ORDER)."""
    if key in c:
        c[key] = value
        return
    order = list(cat.CONTEST_KEY_ORDER)
    after = set(order[order.index(key) + 1:]) if key in order else set()
    items = list(c.items())
    at = next((i for i, (k, _v) in enumerate(items) if k in after), len(items))
    items.insert(at, (key, value))
    c.clear()
    c.update(items)


def apply_ops(c, ops):
    """The operations of place_from_documents_3_2026_12_10.py (add, set) on contest c in place; what changed."""
    if "sites" not in c:
        put(c, "sites", [])
    sites = c["sites"]
    phys = [s for s in sites if not s.get("type")]
    done = []
    for op in ops:
        if op[0] == "add":
            if op[1] not in {s.get("location") for s in sites if not s.get("type")}:
                sites.append({"location": op[1]})
                done.append(f"add {op[1]}")
        elif op[0] == "set":
            was, new, name = op[1], op[2], op[3]
            if new in {s.get("location") for s in phys}:
                continue
            hit = [s for s in phys if s.get("location") == was and s.get("name") == name]
            assert len(hit) == 1, (c["id"], op, hit)
            hit[0]["location"] = new
            done.append(f"set {was} -> {new} ({name})")
        else:
            raise ValueError(op)
    if not sites:
        del c["sites"]
    return done


def add_line(c, line):
    prov = list(c.get("provenance") or [])
    if line in prov:
        return False
    put(c, "provenance", prov + [line])
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    rows = [r for r in json.loads((ROOT / "data" / "describe" / RUN / "contest-facts.json").read_text())
            if r["class"] in ("conflict", "fills-blank")]
    keyed = {(r["contest"], r["fact"]): r for r in rows}
    assert len(keyed) == len(rows) == 70, (len(keyed), len(rows))
    table = {(k, "date") for k in DATES} | {(k, "location") for k in PLACE}
    assert not table & set(HELD), table & set(HELD)
    if set(keyed) != table | set(HELD):
        print("not decided:", sorted(set(keyed) - table - set(HELD)), "not a row:", sorted(table | set(HELD) - set(keyed)))
        return 1
    LOC = load_locations()
    new_ids = {n[0] for n in NEW}
    for nid, _n, _t, parent, _g, _a in NEW:
        assert parent in LOC or parent in new_ids, parent
    series = load_series()
    where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    applied, touched, skipped = [], set(), []
    for cid, (day, kind, was, why) in DATES.items():
        r = keyed[(cid, "date")]
        assert r["value"] == day, (cid, r["value"], day)
        sid, c = where[cid]
        y = int(cid.rsplit("-", 1)[1])
        assert abs(int(day[:4]) - y) <= 1, cid
        have = str(c.get("date") or "")
        if kind == "fill":
            line = f"date {day} read from {r['from']} {TAIL}"
            if have and have != day:
                skipped.append({"contest": cid, "fact": "date", "why": f"no longer blank: {have}"}); continue
        else:
            line = f"date {day} (was {was}) read from {r['from']} {TAIL}"
            if have not in (was, day):
                skipped.append({"contest": cid, "fact": "date", "why": f"the record now has {have}, not {was}"}); continue
        before = json.dumps(c, sort_keys=True, ensure_ascii=False)
        put(c, "date", day)
        add_line(c, line)
        if json.dumps(c, sort_keys=True, ensure_ascii=False) != before:
            touched.add(sid)
            applied.append({"contest": cid, "fact": "date", "kind": kind, "value": day, "was": have or None,
                            "from": r["from"], "why": why})
    for cid, (ops, why) in PLACE.items():
        r = keyed[(cid, "location")]
        for op in ops:
            target = op[2] if op[0] == "set" else op[1]
            assert target in LOC or target in new_ids, (cid, op)
        sid, c = where[cid]
        before = json.dumps(c, sort_keys=True, ensure_ascii=False)
        changed = apply_ops(c, ops)
        if changed:
            add_line(c, f"location {PROV.get(cid) or clean(r['value'])} read from {r['from']} {TAIL}")
        if json.dumps(c, sort_keys=True, ensure_ascii=False) != before:
            touched.add(sid)
            applied.append({"contest": cid, "fact": "location", "kind": "place", "value": r["value"],
                            "operations": changed, "from": r["from"], "why": why})
    held = [{"contest": k[0], "fact": k[1], "value": keyed[k]["value"], "catalogue": keyed[k]["catalogue"],
             "from": keyed[k]["from"], "why": w, "ruling": rl} for k, (w, rl) in sorted(HELD.items())]
    new_nodes = [n for n in NEW if n[0] not in LOC]
    print(f"{len(applied)} applied ({sum(x['fact'] == 'date' and x['kind'] == 'fill' for x in applied)} dates filled, "
          f"{sum(x['fact'] == 'date' and x['kind'] == 'correct' for x in applied)} corrected, "
          f"{sum(x['fact'] == 'location' for x in applied)} placed); {len(held)} held "
          f"({sum(h['ruling'] for h in held)} want a ruling); {len(touched)} series files; {len(new_nodes)} new nodes"
          + (f"; skipped {skipped}" if skipped else ""))
    if not a.write:
        for x in applied:
            print(" ", x["contest"], x["fact"], "|", x.get("value") if x["fact"] == "date" else "; ".join(x["operations"]),
                  "|", f"was {x['was']}" if x.get("was") else "")
        for n in new_nodes:
            print("  new", n[0], "|", n[1])
        return 0
    p = ROOT / "locations.yaml"
    text = p.read_text()
    hdr = "".join(l for l in text.splitlines(True) if l.startswith("#"))
    doc = yaml.safe_load(text)
    L = doc["locations"]
    ids = {n["id"] for n in L}
    for nid, name, typ, parent, gid, aliases in NEW:  # tree order: before the first later sibling, else after the parent's subtree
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
    new_text = hdr + yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100)
    if new_text != text:
        p.write_text(new_text)
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
    out = ROOT / "data" / "facts-run7-2026-12-11.json"
    if applied or not out.exists():
        out.write_text(json.dumps({"run": RUN, "applied": applied, "held": held, "new_nodes": [n[0] for n in new_nodes]},
                                  indent=1, ensure_ascii=False) + "\n")
    print(f"written: {'locations.yaml, ' if new_text != text else ''}{len(touched)} series files"
          + (f", {out.relative_to(ROOT)}" if applied else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
