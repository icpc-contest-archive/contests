#!/usr/bin/env python3
"""World Finals: venues, official names and the ICPC's history pages (Fredrik, 2026-12-31; proposal: reports/wf-venues-names-pilot-2026-12-16.md).

- 7 venues named by a document of the contest or a page of the ICPC, 6 that only cphof.org names (applied with the source said).
- wf-2009: held at the KTH library (Fredrik, who confirmed it 2026-12-31); the site of the city alone goes.
- 18 official names read from the problem sets' covers or page headers.
- 19 pages icpc.baylor.edu/community/history-icpc-<year> become sources (winners, report), at the Wayback snapshot that was read;
  the capture queue is written to ../archive/topup-wf-history-2026-12-31.json when it is not there yet.
A second run changes nothing.
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_facts_run7_2026_12_11 import add_line, put  # noqa: E402
from apply_facts_run8_2026_12_12 import insert_nodes  # noqa: E402
from catalogue import Dumper, add_source, dump_series, load_series  # noqa: E402

DAY = "2026-12-31"
TOOL = Path(__file__).name
CPHOF = "https://cphof.org/standings/icpc/"
HIST = "http://icpc.baylor.edu/community/history-icpc-"

NEW = [  # (id, name, type, parent, geonameid, aliases)
    ("ca-vancouver-westin-bayshore", "The Westin Bayshore", "institution", "ca-vancouver", None, None),
    ("us-honolulu-hilton-hawaiian-village", "Hilton Hawaiian Village", "institution", "us-honolulu", None, None),
    ("cn-shanghai-pudong-shangri-la", "Pudong Shangri-La Hotel", "institution", "cn-shanghai", None, None),
    ("ru-yekaterinburg-divs", "Palace of Team Sports (DIVS)", "institution", "ru-yekaterinburg", None,
     ["Palace of Team Sports Uralochka"]),
    ("kz-astana-expo", "EXPO International Exhibition Center and Congress Center", "institution", "kz-astana", None, ["Astana EXPO"]),
    ("us-orlando-radisson-universal", "Radisson Hotel Universal Orlando", "institution", "us-orlando", None, None),
    ("us-beverly-hills-beverly-hilton", "The Beverly Hilton", "institution", "us-beverly-hills", None, None),
    ("jp-urayasu-hilton-tokyo-bay", "Hilton Tokyo Bay", "institution", "jp-urayasu", None, None),
    ("us-orlando-peabody", "The Peabody Orlando", "institution", "us-orlando", None, None),
    ("ru-saint-petersburg-yubileyny", "Yubileyny Sports Palace", "institution", "ru-saint-petersburg", None, None),
    ("ma-marrakesh-palmeraie", "Palmeraie Conference Center", "institution", "ma-marrakesh", None, None),
]
ONLY = "read from {}{} (Wayback and live copies held); no other source names the venue"
VENUE = {  # year: (node of the city, node of the venue, where it says so)
    1999: ("nl-eindhoven", "nl-eindhoven-tue", f"read from {HIST}1999 (Wayback 2014-05-10): 'was held at Eindhoven University of Technology'"),
    2001: ("ca-vancouver", "ca-vancouver-westin-bayshore", "the contest's schedule (held website copy) puts the sessions in the Bayshore Grand "
           f"Ballroom and the Stanley Park Ballroom; the hotel's name read from {CPHOF}2001"),
    2002: ("us-honolulu", "us-honolulu-hilton-hawaiian-village", "read from the contest's website http://icpc.baylor.edu/icpc/finals/ (held copy): "
           "'at the Hilton Hawaiian Village Hotel in Honolulu'"),
    2005: ("cn-shanghai", "cn-shanghai-pudong-shangri-la", "read from the contest's website http://icpc.baylor.edu/icpc/finals/ (held copy): "
           "'at the Pudong Shangri-La Hotel in Shanghai'; the fact sheet says the same"),
    2014: ("ru-yekaterinburg", "ru-yekaterinburg-divs", "read from the schedule on the contest's website https://www.icpc2014.ru/en (held copy): "
           "the team area and the main arena are in the Palace of Team Sports"),
    2023: ("eg-luxor", "eg-luxor-jolie-ville", f"one event with wf-2022, which was there; read from {CPHOF}2023 too"),
    2024: ("kz-astana", "kz-astana-expo", "read from the page Venue of the contest's website https://worldfinals.icpc.global/2024/ (held copy)"),
    2000: ("us-orlando", "us-orlando-radisson-universal", ONLY.format(CPHOF, 2000)),
    2003: ("us-beverly-hills", "us-beverly-hills-beverly-hilton", ONLY.format(CPHOF, 2003)),
    2007: ("jp-urayasu", "jp-urayasu-hilton-tokyo-bay", ONLY.format(CPHOF, 2007)),
    2011: ("us-orlando", "us-orlando-peabody", ONLY.format(CPHOF, 2011)),
    2013: ("ru-saint-petersburg", "ru-saint-petersburg-yubileyny", ONLY.format(CPHOF, 2013)),
    2015: ("ma-marrakesh", "ma-marrakesh-palmeraie", ONLY.format(CPHOF, 2015)),
}
HEAD, COVER = "page header", "cover"
NAME = {
    1979: ("1979 National Scholastic Programming Contest", HEAD),
    1980: ("1980 National Scholastic Programming Contest", HEAD),
    1981: ("1981 ACM National Scholastic Programming Contest", HEAD),
    1982: ("1982 National Scholastic Programming Contest", COVER),
    1983: ("1983 ACM National Scholastic Programming Contest", COVER),
    1984: ("1984 ACM International Scholastic Programming Contest", HEAD),
    1985: ("1985 ACM Programming Contest", HEAD),
    1986: ("1986 ACM Scholastic Programming Contest", HEAD),
    1987: ("1987 ACM Scholastic Programming Contest XI", HEAD),
    1989: ("1989 ACM Scholastic Programming Contest", HEAD),
    1991: ("1991 ACM Scholastic Programming Contest Finals", COVER),
    1992: ("1992 ACM Scholastic Programming Contest Finals", COVER),
    1993: ("1993 ACM International Collegiate Programming Contest Finals", COVER),
    1994: ("Eighteenth Annual ACM International Collegiate Programming Contest Finals", COVER),
    1995: ("Nineteenth Annual ACM International Collegiate Programming Contest Finals", COVER),
    1996: ("Twentieth Annual ACM International Collegiate Programming Contest Finals", COVER),
    1997: ("Twenty-first Annual ACM International Collegiate Programming Contest Finals", COVER),
    1998: ("1998 22nd Annual ACM International Collegiate Programming Contest World Finals", COVER),
}
SNAP = {1993: "20150309093707", 1994: "20150309093703", 1995: "20150309093700", 1996: "20140226040129", 1997: "20150309093654",
        1998: "20140510053717", 1999: "20140510053722", 2000: "20140510053712", 2001: "20140510053727", 2002: "20140510053732",
        2003: "20150217090444", 2005: "20140720183110", 2006: "20150309093629", 2007: "20130708193151", 2009: "20141019022603",
        2011: "20130709093826", 2013: "20140415195231", 2014: "20150309093610", 2015: "20150625045212"}
SEEN = {2015: "the page gives the day as May 21, 2015; the finals were on May 20"}


def main() -> int:
    p = ROOT / "locations.yaml"
    text = p.read_text()
    doc = yaml.safe_load(text)
    if insert_nodes(doc["locations"], NEW):
        hdr = "".join(x for x in text.splitlines(True) if x.startswith("#"))
        p.write_text(hdr + yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100))
    names = {n["id"]: n["name"] for n in doc["locations"]}
    wf = load_series()["wf"]
    before = json.dumps(wf, default=str)
    by = {int(c["id"][3:]): c for c in wf["contests"]}
    for y, (city, node, why) in VENUE.items():
        s, = by[y]["sites"]
        if s["location"] == city:
            s["location"] = node
            add_line(by[y], f"venue {names[node]}: {why} ({DAY})")
        assert s["location"] == node, y
    c = by[2009]
    if len(c["sites"]) == 2:
        assert [s["location"] for s in c["sites"]] == ["se-stockholm", "se-stockholm-kth"]
        c["sites"] = [{"location": "se-stockholm-kth", "name": "KTH Library"}]
        add_line(c, f"venue the KTH library: Fredrik Niemelä, {DAY}; the site of the city alone was dropped")
    for y, (name, where) in NAME.items():
        if not by[y].get("name"):
            put(by[y], "name", name)
            add_line(by[y], f"name read from the {where} of the problem set ({DAY})")
        assert by[y]["name"] == name, y
    for y, ts in SNAP.items():
        for role in ("winners", "report"):
            add_source(by[y], f"{HIST}{y}", role, scope="champions", as_of=ts, note=SEEN.get(y))
    if json.dumps(wf, default=str) != before:
        dump_series("wf", wf, TOOL)
        print("wf written")
    q = ROOT.parent / "archive" / "topup-wf-history-2026-12-31.json"
    if not q.exists() and q.parent.is_dir():
        q.write_text(json.dumps({"generated": DAY, "about": "the ICPC's history pages of 19 World Finals, at the snapshots that were read",
                                 "queue": [{"contest": f"wf-{y}", "kind": "winners", "roles": ["winners", "report"], "url": f"{HIST}{y}",
                                            "raw_url": f"{HIST}{y}", "pinned_ts": ts, "pivot": ts[:8]} for y, ts in SNAP.items()]}, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
