#!/usr/bin/env python3
"""Settle the facts held by tools/apply_facts_run7_2026_12_11.py (data/facts-run7-2026-12-11.json, `ruling: true`)
with documents written after the contests (Fredrik, 2026-12-12: "Can we resolve the open questions?").

The held facts came from the Northern Eurasia subregion pages, which mostly announce the venue before the contest
("will take place in ... on ..."). A search for reports written afterwards (university news, a judge's own start
time) settles these; each report becomes a `report` source of its contest (captured by
../archive/topup-reports-2026-12-12.json), and each change gets one provenance line.

Places (the operations of apply_facts_run7: add, set; administrative entries are never removed):
  armenia-2019        add Yerevan State University      YSU news, 28 Oct 2019: held at its Faculty of Informatics
                                                         and Applied Mathematics on 26 October
  azerbaijan-2019     add Baku Engineering University   BEU news, 12 Nov 2019 ("BEU has hosted the regional stage");
                                                         ASOIU news: held on 10 November
  azerbaijan-2021     online (Baku Engineering Univ.)   BEU news, 14 Dec 2021: held online (Fredrik, 2026-12-10:
                                                         sources confirming online update the catalogue)
  kyrgyzstan-2019     add Kyrgyz-Russian Slavic Univ.   KRSU news, 4 Nov 2019: held at KRSU on 2-3 November
  west-neerc-2019     add Minsk (city)                  University of Latvia news, 31 Oct 2019: "Minsk hosted" it on
                                                         Thursday 24 October; no report names the institution
  central-russia-2019 add Yaroslavl State University   YarSU news, 1 Nov 2019: held in Yaroslavl on 25-27 October at
                                                         Demidov University; the CMS group's Rybinsk is a clone of
                                                         earlier editions and loses its location (DEFINITIONS.md,
                                                         Locations: a group pointing elsewhere when the host is known)
  georgia-2017        add Free University of Tbilisi    Free University news, 16 Nov 2017: its Kakha Bendukidze campus
                                                         hosted the quarterfinal on 4 November
  georgia-2022        set Tbilisi -> Free University;   Free University news, 21 Nov 2022: held on 20 November, its
                      add Akaki Tsereteli SU, Kutaisi    campus hosted the Tbilisi universities; the subregion page
                                                         (past tense) names Kutaisi and its one host there
Dates:
  kazakhstan-2022     2022-10-01 -> 2022-10-29, not confirmed: the subregion page announces 29 October and the
                      shared set north-russia-2022 was sat on 29 October by its five other contests; the CMS's
                      1 October has no document (DEFINITIONS.md, the date of a contest: the shared-set rule)
  uzbekistan-2005     blank -> 2005-10-30, not confirmed: the subregion page announces 30 October; the set
                      north-russia-2005 was sat by Georgia that day
  far-east-russia-2015  14 November stays: the CATS contest's own clock (imcs.dvfu.ru, cid=1013317) puts its start
                      on 14.11.2015; the subregion page's 31 October is not taken
  georgia-2022        20 November stays: the Free University report; the subregion page's 20 December is a misprint
Left as they are (announced only; no report found): armenia-2021, georgia-2013, -2016, -2019, -2021 (one
report source added for georgia-2021: IBSU's news that two of its teams advanced).
Report: data/facts-held-resolved-2026-12-12.json. Idempotent.  Usage: python3 tools/... [--write]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_facts_run7_2026_12_11 import add_line, apply_ops, put  # noqa: E402
from catalogue import Dumper, dump_series, load_locations, load_series  # noqa: E402

TOOL = "resolve_held_facts_2026_12_12.py"
TAIL = "(held fact settled 2026-12-12)"
NOTE = "report written after the contest, found 2026-12-12 settling a held fact"

NEW = [("ru-yaroslavl-ysu", "P.G. Demidov Yaroslavl State University", "institution", "ru-yaroslavl", None,
        ["Yaroslavl State University", "YarSU", "Demidov University"])]

def S(url, as_of=None):
    d = {"url": url, "roles": ["report"]}
    if as_of:
        d["as_of"] = as_of
    d["note"] = NOTE
    return d

YSU_RU = "https://www.ysu.am/ru/node/9984"
BEU19 = "https://beu.edu.az/en/article/beu-team-holds-first-place-in-regional-stage-of-44th-icpc-competition-199"
ASOIU19 = "https://asoiu.edu.az/single_news/1049"
BEU21 = "https://beu.edu.az/en/article/the-regional-stage-of-the-46th-icpc-international-contest-held-925"
AU21 = "https://www.au.edu.az/en/news/telebeler-musabiqede-ferqlenme-sertifikatina-layiq-gorulubler"
KRSU19 = ("https://krsu.edu.kg/index.php?option=com_content&view=krsuarticle&id=2806:nashi-programmisty-v-finale-"
          "severnoj-evrazii&catid=8&Itemid=101&lang=ru")
LU19 = "https://eztf.lu.lv/par-mums/zinas/zina/t/93382/"
YARSU19 = ("http://www.uniyar.ac.ru/news/main1443000/tri-komandy-yargu-proshli-v-evraziyskiy-final-chm-po-sportivnomu-"
           "programmirovaniyu-/")
FU17 = "https://freeuni.edu.ge/ge/news/programirebasi-umarles-saswavlebelta-soris-msoflio-cempionatis-meotxedfinali/"
FU22 = "https://freeuni.edu.ge/ge/news/tavisufali-universitetis-gundebis-triumfi-icpc-is-meotxedfinalsi/"
IBSU21 = "https://ibsu.edu.ge/acm-icpc-world-championship/"
NERC_GE = "https://neerc.ifmo.ru/subregions/georgia.html"
CATS15 = "https://web.archive.org/web/20221208224304/https://imcs.dvfu.ru/cats/about?cid=1013317;sid="

# contest: (ops, sources, provenance line or None)
PLACE = {
    "armenia-2019": ([("add", "am-yerevan-ysu")], [S(YSU_RU)],
                     f"location Yerevan State University (its Faculty of Informatics and Applied Mathematics), held on "
                     f"26 October, read from {YSU_RU} (YSU news of 28 October 2019) {TAIL}"),
    "azerbaijan-2019": ([("add", "az-baku-engineering")], [S(BEU19), S(ASOIU19)],
                        f"location Baku Engineering University read from {BEU19} (BEU news of 12 November 2019: BEU "
                        f"hosted the regional stage); held on 10 November per {ASOIU19} {TAIL}"),
    "azerbaijan-2021": ([("online", "az-baku-engineering")], [S(BEU21), S(AU21)],
                        f"held online, organised by Baku Engineering University and ADA University, read from {BEU21} "
                        f"(BEU news of 14 December 2021) and {AU21}; the announced venue (Baku Engineering University) "
                        f"does not apply {TAIL}"),
    "kyrgyzstan-2019": ([("add", "kg-bishkek-krsu")], [S(KRSU19, "20191115224608")],
                        f"location Kyrgyz-Russian Slavic University, Bishkek, held on 2-3 November (contest on 3 "
                        f"November), read from {KRSU19} (KRSU news of 4 November 2019) {TAIL}"),
    "west-neerc-2019": ([("add", "by-minsk")], [S(LU19)],
                        f"location Minsk, held on Thursday 24 October, read from {LU19} (University of Latvia news of "
                        f"31 October 2019); no report names the institution (Belarusian State University was "
                        f"announced) {TAIL}"),
    "central-russia-2019": ([("add", "ru-yaroslavl-ysu"), ("unplace", "ru-rybinsk")], [S(YARSU19, "20191103003436")],
                            f"location P.G. Demidov Yaroslavl State University, Yaroslavl, held on 25-27 October, read "
                            f"from {YARSU19} (YarSU news of 1 November 2019); the CMS group's Rybinsk, the host city of "
                            f"earlier editions, loses its location {TAIL}"),
    "georgia-2017": ([("add", "ge-tbilisi-freeuni")], [S(FU17)],
                     f"location Free University of Tbilisi (Kakha Bendukidze campus), held on 4 November, read from "
                     f"{FU17} (Free University news of 16 November 2017); the other sites announced (Sokhumi State "
                     f"University, Akaki Tsereteli State University in Kutaisi) are not confirmed {TAIL}"),
    "georgia-2022": ([("set", "ge-tbilisi", "ge-tbilisi-freeuni", "Georgia Regional Contest"),
                      ("add", "ge-kutaisi-atsu")], [S(FU22)],
                     f"location Free University of Tbilisi (Kakha Bendukidze campus, the Tbilisi universities), held on "
                     f"20 November, read from {FU22} (Free University news of 21 November 2022); Kutaisi, Akaki "
                     f"Tsereteli State University from {NERC_GE} (past tense; its Tbilisi hosts and its 20 December are "
                     f"not taken) {TAIL}"),
    "georgia-2021": ([], [S(IBSU21)], None),
}
DATES = {  # contest: (day, was, line)
    "kazakhstan-2022": ("2022-10-29", "2022-10-01",
                        "date 2022-10-29 (was 2022-10-01, the CMS's, which no document gives): "
                        "https://neerc.ifmo.ru/subregions/kazakhstan.html announces 'will take place in Almaty, "
                        "Astana on October 29, 2022' and the shared set north-russia-2022 was sat on 29 October by "
                        f"its five other contests; the contest day is not confirmed {TAIL}"),
    "uzbekistan-2005": ("2005-10-30", None,
                        "date 2005-10-30 from https://neerc.ifmo.ru/subregions/uzbekistan.html ('will take place in "
                        "Tashkent on October 30, 2005'); the shared set north-russia-2005 was sat by Georgia that "
                        f"day; the contest day is not confirmed {TAIL}"),
}
CONFIRM = {  # contest: (day, line) — the record's day stands, a document confirms it
    "far-east-russia-2015": ("2015-11-14",
                             f"date 2015-11-14 confirmed by the CATS contest's own clock ({CATS15}: started "
                             f"14.11.2015); the 31 October of https://neerc.ifmo.ru/subregions/far-eastern.html is "
                             f"not taken {TAIL}"),
    "georgia-2022": ("2022-11-20", f"date 2022-11-20 confirmed by {FU22}; the 20 December of {NERC_GE} is a misprint "
                                   f"{TAIL}"),
}
OPEN = ["armenia-2021", "georgia-2013", "georgia-2016", "georgia-2019", "georgia-2021"]


def ops_more(c, ops):
    """apply_ops plus `online <node>` (an online entry at the organiser) and `unplace <node>` (an administrative
    group at a stale place loses its location)."""
    base = [o for o in ops if o[0] in ("add", "set")]
    done = apply_ops(c, base) if base else []
    for o in ops:
        if o[0] == "online":
            if not any(s.get("type") == "online" for s in c.get("sites") or []):
                c.setdefault("sites", []).append({"location": o[1], "type": "online"})
                done.append(f"online {o[1]}")
        elif o[0] == "unplace":
            for s in c.get("sites") or []:
                if s.get("type") == "administrative" and s.get("location") == o[1]:
                    del s["location"]
                    done.append(f"unplace administrative {o[1]}")
    return done


def add_sources(c, srcs):
    have = {s["url"] for s in c.get("sources") or []}
    added = []
    for s in srcs:
        if s["url"] not in have:
            c.setdefault("sources", []).append(dict(s))
            added.append(s["url"])
    return added


def main() -> int:
    write = "--write" in sys.argv
    LOC = load_locations()
    new_ids = {n[0] for n in NEW}
    series = load_series()
    where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    touched, out = set(), []
    for cid, (ops, srcs, line) in PLACE.items():
        sid, c = where[cid]
        for o in ops:
            t = o[2] if o[0] == "set" else o[1]
            assert t in LOC or t in new_ids, (cid, o)
        before = json.dumps(c, sort_keys=True, ensure_ascii=False)
        done = ops_more(c, ops)
        added = add_sources(c, srcs)
        if line and done:
            add_line(c, line)
        if json.dumps(c, sort_keys=True, ensure_ascii=False) != before:
            touched.add(sid)
            out.append({"contest": cid, "fact": "location", "operations": done, "sources_added": added})
    for cid, (day, was, line) in DATES.items():
        sid, c = where[cid]
        have = str(c.get("date") or "") or None
        if have not in (was, day):
            print("skip", cid, "record has", have); continue
        before = json.dumps(c, sort_keys=True, ensure_ascii=False)
        put(c, "date", day)
        add_line(c, line)
        if json.dumps(c, sort_keys=True, ensure_ascii=False) != before:
            touched.add(sid)
            out.append({"contest": cid, "fact": "date", "value": day, "was": have, "confirmed": False})
    for cid, (day, line) in CONFIRM.items():
        sid, c = where[cid]
        assert str(c.get("date")) == day, (cid, c.get("date"))
        if add_line(c, line):
            touched.add(sid)
            out.append({"contest": cid, "fact": "date", "value": day, "confirmed": True})
    for x in out:
        print(" ", x)
    print(len(out), "changes in", len(touched), "series files", "" if write else "(dry run)")
    if not write:
        return 0
    p = ROOT / "locations.yaml"
    text = p.read_text()
    hdr = "".join(l for l in text.splitlines(True) if l.startswith("#"))
    doc = yaml.safe_load(text)
    L = doc["locations"]
    ids = {n["id"] for n in L}
    for nid, name, typ, parent, gid, aliases in NEW:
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
    rep = ROOT / "data" / "facts-held-resolved-2026-12-12.json"
    if out or not rep.exists():
        rep.write_text(json.dumps({"from": "data/facts-run7-2026-12-11.json", "changes": out, "left_open": OPEN},
                                  indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
