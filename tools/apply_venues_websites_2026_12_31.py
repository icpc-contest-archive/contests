#!/usr/bin/env python3
"""Venues read from the held copies of the contests' own websites (Fredrik, 2026-12-31: "yes" to applying the clear cases).

First pass: contests with one site, known to its city only. A venue is set only where a page of that very edition (it names the year,
the ordinal or the contest day) says where the contest was, or which institution hosted it. Left out, listed in
reports/venues-from-websites-2026-12-31.md in the project: pages of another edition, plans that could go online, several hosts.
turkey-2019 moves from Ankara (the CMS) to Istanbul: the organisers' page has the contest at Beykoz Kundura.
A second run changes nothing.
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_facts_run7_2026_12_11 import add_line  # noqa: E402
from apply_facts_run8_2026_12_12 import insert_nodes  # noqa: E402
from catalogue import Dumper, dump_series, load_series  # noqa: E402

DAY = "2026-12-31"
NEW = [
    ("tw-taoyuan-yzu", "Yuan Ze University", "institution", "tw-taoyuan", None, None),
    ("tw-hualien-city-ndhu", "National Dong Hwa University", "institution", "tw-hualien-city", None, None),
    ("th-hat-yai-psu", "Prince of Songkla University, Hat Yai Campus", "institution", "th-hat-yai", None, None),
    ("vn-hanoi-haui", "Hanoi University of Industry", "institution", "vn-hanoi", None, None),
    ("hk-hong-kong-cyberport", "Cyberport", "institution", "hk-hong-kong", None, None),
    ("in-chennai-hindustan", "Hindustan University", "institution", "in-chennai", None, None),
    ("cn-ningbo-nit", "Ningbo Institute of Technology, Zhejiang University", "institution", "cn-ningbo", None, ["浙江大学宁波理工学院"]),
]
SHARIF = "'hosted by Sharif University of Technology'"
BINUS = "the rundown: 'Venue (Anggrek Campus, BINUS University)'"
URFU = "'на базе Уральского федерального университета'"
IITK = "'Hosted By: Indian Institute of Technology Kanpur'"
KAIST = "'Venue: Munji Campus, KAIST, Daejeon'"
BSU = "NERC's page of the subregion: 'Host university: Belarusian State University'"
V = {
    "bapc-2010": ("nl-leiden-plexus-student-centre", "'in the Plexus building of Leiden University'"),
    "bapc-2022": ("nl-eindhoven-tue", "'hosted by the Eindhoven University of Technology'"),
    "cerc-2009": ("pl-wroc-aw-university", "'at the Institute of Computer Science of the University of Wrocław'"),
    "cerc-2018": ("cz-prague-ctu", "'hosted by the Czech Technical University in Prague'"),
    "cerc-2024": ("pl-wroc-aw-university", "'The contest itself will be held in Wrocław University Library'"),
    "cerc-2025": ("pl-wroc-aw-university", "'The contest itself will be held in Wrocław University Library'"),
    "euc-2024": ("cz-prague-ctu", "'hosted by the Czech Technical University in Prague'"),
    "swerc-2010": ("es-madrid-ucm", "'at the Complutense University, School of Computer Science'"),
    "gny-2014": ("us-patchogue-st-josephs", "'Hosted by: St. Joseph's College, Patchogue, NY'"),
    "south-pacific-2016": ("au-sydney-unsw", "'held at the University of New South Wales, Sydney'"),
    "romania-2025": ("ro-bucharest-upb", "'Location PRECIS, UPB & Online'"),
    "turkey-2019": ("tr-istanbul-beykoz-kundura", "'on September 13-15, 2019 at Beykoz Kundura in Istanbul'"),
    "dhaka-2021": ("bd-dhaka-bubt", "'hosted by Bangladesh University of Business & Technology on 08 October, 2022'"),
    "dhaka-2023": ("bd-dhaka-bubt", "'held at Bangladesh University of Business and Technology (BUBT)'"),
    "hong-kong-2017": ("hk-hong-kong-polyu", "'Venue: HK Polytechnic University'"),
    "hong-kong-2018": ("hk-hong-kong-cyberport", "'Venue: Cyberport, Hong Kong'"),
    **{f"jakarta-{y}": ("id-jakarta-binus", BINUS) for y in (2023, 2024, 2025)},
    **{f"kanpur-{y}": ("in-kanpur-iitk", IITK) for y in (2010, 2011, 2012)},
    "kanpur-2019": ("in-kanpur-csjmu", "'The Kanpur Site contest will be held at CSJM University'"),
    "kanpur-2025": ("in-kanpur-csjmu", "'Venue: Swarn Jayanti Boys Hostel, CSJM University'"),
    "kharagpur-2016": ("in-kharagpur-indian", "'held at IIT Kharagpur during December 16-17, 2016'"),
    "kharagpur-2018": ("in-kharagpur-indian", "'held at IIT Kharagpur during December 15-16, 2018'"),
    "kolkata-2016": ("in-kolkata-gnit", "'hosted at Guru Nanak Institute of Technology Campus, Kolkata'"),
    "kolkata-kanpur-2017": ("in-kanpur-csjmu", "the programme of 23-24 December 2017: CSJM University, Kanpur, and GNIT, Kolkata"),
    "coimbatore-2006": ("in-coimbatore-amrita-tamil-nadu-india", "the director's report: 'held at Amrita Vishwa Vidyapeetham'"),
    "chennai-2015": ("in-chennai-hindustan", "the list of teams: 'HOST INSTITUTION (HINDUSTAN UNIVERSITY)'"),
    **{f"korea-{y}": ("kr-daejeon-kaist", KAIST) for y in (2015, 2016, 2017)},
    "myanmar-mcpc-2019": ("mm-yangon-ucs", "'Hosted by: UCSY, Yangon'"), "yangon-2017": ("mm-yangon-ucs", "'Hosted by: UCSY, Yangon'"),
    "taiwan-2015": ("tw-taipei-ntnu", "'hosted by National Taiwan Normal University'"),
    "taiwan-2016": ("tw-taoyuan-yzu", "'by Yuan Ze University, Chung-Li, Taoyuan'"),
    "taiwan-2017": ("tw-hualien-city-ndhu", "the final report: 'hosted by National Dong Hwa University'"),
    "taiwan-2018": ("tw-taipei-ntu", "'held at National Taiwan University Sports Center'"),
    **{f"tehran-{y}": ("ir-tehran-sut", SHARIF) for y in (2012, 2013, 2014, 2019, 2022, 2023, 2024, 2025)},
    "thailand-2012": ("th-hat-yai-psu", "'on 15-16 November 2012 at Hatyai campus of PSU'"),
    "thailand-2013": ("th-phuket-prince-songkla", "the schedule: 'Hosted by Prince of Songkla University, Phuket Campus', contest area in Building 7"),
    "thailand-2014": ("th-bangkok-chulalongkorn", "'held in Bangkok by Chulalongkorn University'"),
    "thailand-2015": ("th-phuket-prince-songkla", "'Hosted by Prince of Songkla University, Phuket Campus'"),
    "vietnam-2006": ("vn-hanoi-vnu-engineering", "'Hosted by College of Technology (Coltech), Vietnam National University, Hanoi'"),
    "vietnam-2012": ("vn-hanoi-haui", "'on November 29-30, 2012 at the Hanoi University of Industry'"),
    "beijing-2011": ("cn-beijing-bupt", "'北京邮电大学将承办' (Beijing University of Posts and Telecommunications will host)"),
    "ningbo-2009": ("cn-ningbo-nit", "'为宁波理工学院赢得了…举办权' (won the right to host for Ningbo Institute of Technology)"),
    "xian-2017": ("cn-xian-nwpu", "'西安站将由西北工业大学主办' (the Xi'an site is hosted by Northwestern Polytechnical University)"),
    "xuzhou-2019": ("cn-xuzhou-cumt", "'中国矿业大学…在南湖校区举办' (China University of Mining and Technology, Nanhu campus)"),
    "armenia-2024": ("am-yerevan-ysu", "NERC's page of the subregion: 'Host university: Yerevan State University'"),
    "azerbaijan-2016": ("az-khirdalan-qafqaz", "NERC's page of the subregion: 'Host university: Qafqaz University'"),
    "central-russia-2025": ("ru-yaroslavl-ysu", "NERC's page of the subregion: 'Host University: Yaroslavl State University'"),
    "far-east-russia-2023": ("ru-vladivostok-fefu", "NERC's page of the subregion: 'Host university: Far-Eastern Federal University'"),
    "far-east-russia-2024": ("ru-vladivostok-fefu", "NERC's page of the subregion: 'Host university: Far-Eastern Federal University'"),
    "far-east-russia-2025": ("ru-vladivostok-fefu", "'23 ноября 2025 года на базе ДВФУ' (at Far Eastern Federal University)"),
    "south-russia-2015": ("ru-saratov-ssu", "NERC's page of the subregion: 'Host university: Saratov State University'"),
    "south-russia-2019": ("ru-saratov-ssu", "NERC's page of the subregion: 'Host university: Saratov State University'"),
    "uzbekistan-2008": ("uz-tashkent-tuit", "NERC's page of the subregion: 'Host university: Tashkent University of Information Technologies'"),
    **{f"west-neerc-{y}": ("by-minsk-bsu", BSU) for y in (2019, 2022, 2023)},
    **{f"urals-{y}": ("ru-yekaterinburg-ural", f"{URFU} (at Ural Federal University)") for y in range(2022, 2027)},
}
LABEL = {"cerc-2024": "Wrocław University Library", "cerc-2025": "Wrocław University Library"}
ALSO = {"kolkata-kanpur-2017": "in-kolkata-gnit"}


def main() -> int:
    series = load_series()
    by = {c["id"]: (sid, c) for sid, d in series.items() for c in d["contests"]}
    p = ROOT / "locations.yaml"
    text = p.read_text()
    doc = yaml.safe_load(text)
    if insert_nodes(doc["locations"], NEW):
        hdr = "".join(x for x in text.splitlines(True) if x.startswith("#"))
        p.write_text(hdr + yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100))
    node = {n["id"]: n for n in doc["locations"]}
    touched = set()
    n = 0
    for cid, (to, why) in V.items():
        sid, c = by[cid]
        s = next(x for x in c["sites"] if not x.get("type"))
        if s["location"] != to:
            assert sum(not x.get("type") for x in c["sites"]) == 1, cid
            assert node[s["location"]]["type"] != "institution", (cid, s["location"])
            assert cid == "turkey-2019" or s["location"] == node[to]["parent"], (cid, s["location"], to)
            s["location"] = to
            if cid in LABEL and not s.get("name"):
                s["name"] = LABEL[cid]
            if cid in ALSO:
                c["sites"].append({"location": ALSO[cid]})
            was = "; the CMS had Ankara" if cid == "turkey-2019" else ""
            add_line(c, f"venue {node[to]['name']}: read from the held copy of the contest's website, {why}{was} ({DAY})")
            touched.add(sid)
            n += 1
    for sid in sorted(touched):
        dump_series(sid, series[sid], Path(__file__).name)
    print(n, "of", len(V), "contests placed;", len(touched), "series written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
