#!/usr/bin/env python3
"""Apply the contest facts of the description rounds run9 to run12 (2026-12-12) that a document settles, under the rules
of tools/apply_facts_run7_2026_12_11.py and tools/apply_facts_run8_2026_12_12.py (Fredrik, 2026-12-10: "Please update
the locations when we have proper data"; dates likewise when a document of the contest clearly states the contest day).

The four rounds' data/describe/run{9,10,11,12}-2026-12-12/contest-facts.json have 216 rows that fill a blank or differ
from the catalogue: 183 location conflicts, 11 locations filling a blank, 15 date conflicts and 7 dates filling a blank.
Each was read against the contest's record as it is now (series/*.yaml, locations.yaml: many rows' `catalogue` still
shows the CMS's "Administrative Site Location", entries removed on 2026-12-12) and against the copy the reader read (the
rounds' verdicts/ name them, in ../archive). Every row is decided below: applied (DATES, PLACE), no change needed (SAME:
the record already has what the row says, checked at run time), or held (HELD, with the reason; `ruling: True` where
Fredrik's ruling is wanted).

Dates (DEFINITIONS.md, "The date of a contest"; ruling of 2026-11-26):
  fill     a blank date from a document that reports the contest as held (past tense), or from the contest's own
           document that names the contest day;
  correct  the record's day changed to the day a document of the contest itself prints (the problem set's cover, the
           organisers' own page or report). A third party does not change a day; an announcement ("will take place", a
           calendar entry) is held; a gap of a week or more is looked into first. The cover of a shared problem set is
           the day of every contest that sat it when the contest's own documents name none (shared-set rule). A site
           whose own `date` equals the new day loses it (a site's date is kept only where it differs from the contest's).
Places (operations add, set, online; sites are never removed; the catalogue stores locations only and there are no
administrative sites, ruling of 2026-12-12):
  only from a copy that reports the contest as held (past tense, or the edition's own page with its results) or from
  the contest's own problem set as sat; an announced venue is held (Fredrik, 2026-12-12: announced venues are left as
  they are).
  add      a physical site at the document's place;
  set      the one physical site at `was` with that CMS name becomes the institution or venue (a city sharpened to the
           venue, or a site the CMS's label put in the wrong place);
  online   an online site, where the contest's own document says it ran online.
  A place is not added to a contest held online; for 2020 and 2021 contests an onsite place is held unless a document
  reports the contest as held onsite there (an open question to Fredrik). A row that only restates the record (same
  place, or a venue inside a city on record that adds nothing) needs no change. New institutions and venues go under
  their city, a new city carries its GeoNames id; nodes are inserted in tree order (insert_nodes of apply_facts_run8).
  The free-text `location` is left as it is. Each applied fact gets one provenance line naming the address whose copy
  says it; where the row named the wrong address or none, the line names the right one.

A row whose record no longer matches what the decision expects (another session moved it) is skipped and reported.

Report: data/facts-runs9-12-2026-12-14.json (applied, no change needed, held; `ruling: true` where Fredrik's ruling
is wanted). Idempotent: a second run changes nothing.

Usage: python3 tools/apply_facts_runs9_12_2026_12_14.py [--write]
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_facts_run7_2026_12_11 import add_line, put  # noqa: E402
from apply_facts_run8_2026_12_12 import insert_nodes  # noqa: E402
from catalogue import Dumper, dump_series, load_locations, load_series  # noqa: E402

TOOL = "apply_facts_runs9_12_2026_12_14.py"
RUNS = ("run9-2026-12-12", "run10-2026-12-12", "run11-2026-12-12", "run12-2026-12-12")
OUT = ROOT / "data" / "facts-runs9-12-2026-12-14.json"


def tail(run: str) -> str:
    return f"(description round {run}; applied 2026-12-14)"


NEW = [  # (id, name, type, parent, geonameid, aliases)
    ("az-baku-convention-center", "Baku Convention Center", "institution", "az-baku", None, None),
    ("bd-dhaka-iccb", "International Convention City Bashundhara", "institution", "bd-dhaka", None, ["ICCB"]),
    ("bd-dhaka-uap", "University of Asia Pacific", "institution", "bd-dhaka", None, ["UAP"]),
    ("bg-burgas-bfu", "Burgas Free University", "institution", "bg-burgas", None,
     ["Бургаски свободен университет", "BFU"]),
    ("cn-qingdao-upc", "China University of Petroleum (East China)", "institution", "cn-qingdao", None,
     ["中国石油大学（华东）"]),
    ("co-pereira", "Pereira", "city", "co", 3672486, None),
    ("eg-luxor-jolie-ville", "Jolie Ville Resort & Spa Kings Island Luxor", "institution", "eg-luxor", None, None),
    ("in-bengaluru-amrita", "Amrita Vishwa Vidyapeetham, Bengaluru", "institution", "in-bengaluru", None,
     ["Amrita School of Engineering, Bengaluru"]),
    ("in-kanpur-csjmu", "Chhatrapati Shahu Ji Maharaj University", "institution", "in-kanpur", None,
     ["CSJMU", "CSJM University"]),
    ("in-mysuru", "Mysuru", "city", "in", 1262321, ["Mysore"]),
    ("in-mysuru-amrita", "Amrita Vishwa Vidyapeetham, Mysuru", "institution", "in-mysuru", None, None),
    ("jp-nonoichi", "Nonoichi", "city", "jp", 1854979, None),
    ("jp-nonoichi-kit", "Kanazawa Institute of Technology", "institution", "jp-nonoichi", None, None),
    ("pt-porto-alfandega", "Alfândega do Porto Congress Centre", "institution", "pt-porto", None,
     ["Alfândega Congress Centre", "Alfândega do Porto"]),
    ("ru-moscow-manege", "Moscow Manege", "institution", "ru-moscow", None, ["Manege"]),
    ("ru-murmansk", "Murmansk", "city", "ru", 524305, None),
    ("ru-murmansk-mau", "Murmansk Arctic University", "institution", "ru-murmansk", None, ["MAU"]),
    ("ru-petrozavodsk", "Petrozavodsk", "city", "ru", 509820, None),
    ("ru-petrozavodsk-petrsu", "Petrozavodsk State University", "institution", "ru-petrozavodsk", None, ["PetrSU"]),
    ("ru-pskov", "Pskov", "city", "ru", 504341, None),
    ("ru-saint-petersburg-spbu", "Saint Petersburg State University", "institution", "ru-saint-petersburg", None,
     ["SPbSU", "SPb SU", "St. Petersburg State University"]),
    ("ru-velikiy-novgorod", "Velikiy Novgorod", "city", "ru", 519336, ["Novgorod", "Veliky Novgorod"]),
    ("sy-damascus-university", "Damascus University", "institution", "sy-damascus", None, None),
    ("th-phuket-sports-arena", "Phuket Sports Arena", "institution", "th-phuket", None, None),
    ("us-corvallis-oregon-state", "Oregon State University", "institution", "us-corvallis", None, None),
    ("us-rapid-city-rushmore-plaza", "Rushmore Plaza Civic Center", "institution", "us-rapid-city", None, None),
    ("us-san-jose-sjsu", "San José State University", "institution", "us-san-jose", None,
     ["SJSU", "San Jose State University"]),
    ("us-stockton-pacific", "University of the Pacific", "institution", "us-stockton", None, None),
    ("vn-haiphong", "Haiphong", "city", "vn", 1581298, ["Hai Phong", "Hải Phòng"]),
]

# ---------------------------------------------------------------------------------------------------------- dates
SBC24 = "https://maratona.sbc.org.br/hist/2024/primfase24/contest-pf2024/maratona.pdf"
WA17 = ("https://github.com/kitihounel/competitive-programming-africa/blob/master/west-africa/2017/"
        "problems-west-africa-2017.pdf")
KZ = "https://neerc.ifmo.ru/subregions/kazakhstan.html"
LAC26 = "https://scorelatam.naquadah.com.br/pda26/contest.pdf"
ATL99 = "https://scienceatlantic.ca/wp/site/wp-content/uploads/2014/07/Problems99.pdf"
GEWIS = "http://gewis.win.tue.nl/gewis/commissies/nkp/"
SPP = "http://www.sppcontest.org"
# contest: (day, kind, was, address and what it says, why)
DATES = {
    "bolivia-national-2024": (
        "2024-08-31", "correct", "2024-08-30",
        f"{SBC24} (the problem set the contest sat, the SBC's first-phase booklet, Wayback 2025-07-02: cover '31 de "
        "Agosto de 2024'; 'também está sendo utilizado simultaneamente nas seguintes competições: ... Competencia "
        "Boliviana de Programación')",
        "the set's own cover names the day and says the Competencia Boliviana sat it at the same time; the CMS's 30 "
        "August is one day off and no document of the contest names it"),
    "burkina-faso-2017": (
        "2017-05-13", "correct", "2017-05-08",
        f"{WA17} (the shared West African set the contest sat: every page headed '13th May 2017')",
        "shared-set rule: the set's cover day; the five other contests that sat it (benin, ivory-coast, niger, senegal, "
        "togo 2017) are all dated 13 May; the CMS's 8 May (a Monday) is in no document, a gap of five days"),
    "kazakhstan-2004": (
        "2004-10-31", "fill", None,
        f"{KZ} (the subregion page, Wayback 2004-11-09: 'Kazakhstan subregional contest took place in Almaty on "
        "October 31, 2004')",
        "past tense, a copy made after the contest"),
    "lac-2026": (
        "2026-03-07", "correct", "2026-03-08",
        f"{LAC26} (the problem set's cover, Wayback 2026-03-25: 'March 7, 2026'; the warm-up's cover: 'March 6, 2026')",
        "the contest's own problem set names the day; the record's site at Santiago already carried 7 March; one day"),
    "nena-atlantic-1999": (
        "1999-10-22", "fill", None,
        f"{ATL99} (the problem set, page 1: 'The 1999 Atlantic Canada programming Contest was held at Memorial "
        "University in St John's NF Friday Oct 22 1999')",
        "past tense, in the contest's own problem set"),
    "nkp-1996": (
        "1996-10-12", "correct", "1996-10-07",
        f"{GEWIS} (the organisers' page, Wayback 1997-01-01: 'Het Nederlands Kampioenschap Programmeren is gehouden op 12 "
        "oktober 1996', organised by GEWIS and the ACM student chapter)",
        "the organisers' own page after the contest; the record's 7 October (a Monday, the CHipCie archive's date) was "
        "noted as not checked; a gap of five days"),
    "south-pacific-2009": (
        "2009-09-12", "correct", "2009-09-13",
        f"{SPP} (the contest's site, Wayback 2010-05-13: 'The 2009 ACM South Pacific Programming Contest sponsored by "
        "IBM was held on Saturday 12th September at 9 sites across Australia and New Zealand')",
        "the contest's own site after it; most of the record's sites already carried 12 September; one day"),
}

# --------------------------------------------------------------------------------------------------------- places
CPHOF = "https://cphof.org/standings/icpc/"
NWQ = "the problem set as sat (every page headed"
EDITION = "the edition's own page after the contest, with its results"
# contest: (operations, value for the provenance line, address(es) read and what they say, why)
PLACE = {
    "amritapuri-2024": (
        [("add", "in-bengaluru-amrita"), ("add", "in-coimbatore-amrita-tamil-nadu-india")],
        "Amrita Vishwa Vidyapeetham's Bengaluru and Coimbatore campuses (Kollam, i.e. Amritapuri, already on record)",
        "https://amritaicpc.in/archive/icpc_Amritapuri_2024 (the edition's archive page, copy of 2026-12-04: 'Welcome "
        "to ICPC 2024 Regionals Bengaluru | Coimbatore | Kollam', with its final rank list and director's report)",
        f"{EDITION}; the record had only the Amritapuri campus"),
    "amritapuri-2025": (
        [("add", "in-bengaluru-amrita"), ("add", "in-mysuru-amrita")],
        "Amrita Vishwa Vidyapeetham's Bengaluru and Mysuru campuses (Amritapuri already on record)",
        "https://amritaicpc.in/data/Ranklist Asia Amritapuri Regionals 2025(Tentative)-1.pdf (the onsite rank list, "
        "Wayback 2026-02-03: its Site column gives Amritapuri for 104 teams, Bangalore for 98, Mysuru for 49)",
        "the results name three sites; Coimbatore, which the row also named, is in no row of the Site column (only "
        "on the site's menu), so it is not added"),
    "armenia-2026": (
        [("set", "am-yerevan", "am-yerevan-ysu", "Armenia Regional Contest")], "Yerevan State University, Yerevan",
        "https://nerc.itmo.ru/subregions/armenia.html (copy of 2026-12-09: 'Contest Dates: 14 Nov, 26 Host University: "
        "Yerevan State University', with the contest's standings and runs)",
        f"{EDITION}; the CMS's one site is at Yerevan"),
    "bangladesh-national-2016": (
        [("add", "bd-dhaka-uap")], "University of Asia Pacific, Dhaka",
        "https://algo.codemarshal.org/contests/ncpc-uap-2016 (the contest's judge, Wayback 2016-04-04: 'National "
        "Collegiate Programming Contest (NCPC) 2016 at University of Asia Pacific', 'The contest has ended', standings)",
        "the contest's own judge page after it names the venue; the record had no site"),
    "brazil-2015": (
        [("set", "br-sao-paulo", "br-sao-paulo-ibta", None)], "Faculdade IBTA, São Paulo",
        "http://maratona.ime.usp.br/resultados15/ (the results page, Wayback 2017-02-07: 'A final brasileira de 2015 foi "
        "hospedada na Faculdade IBTA'; 'Final Brasileira: São Paulo, 13 e 14 de novembro de 2015')",
        "past tense, on the results page; the one site is at São Paulo"),
    "bulgaria-2012": (
        [("set", "bg-burgas", "bg-burgas-bfu", "Bulgaria site")], "Burgas Free University, Burgas",
        "http://bcpc.eu/XXIV/?page=classification (Wayback 2022-01-29: 'На 12.05.2012 г. в Бургаския свободен "
        "университет се проведе 24-тата Републиканска студентска олимпиада по програмиране') and "
        "http://bcpc.eu/XXIV/files/tasks.pdf (every statement headed '11 – 12 май 2012, БСУ, Бургас')",
        "past tense (се проведе, took place), and the problem set as sat; the one site is at Burgas"),
    "central-america-1998": (
        [("add", "mx-zacatecas")], "Zacatecas",
        "http://icpc.baylor.edu/past/icpc99/Regionals/CAmerica98/Standings.htm (the standings, Wayback 2002-07-01: "
        "'Región Central de America Zacatecas Nov-14-'98')",
        "the results name the city; the record had no site"),
    "cerc-2015": (
        [("set", "hr-zagreb", "hr-zagreb-university", "CERC 2015")],
        "University of Zagreb, Faculty of Electrical Engineering and Computing, Zagreb",
        "https://cerc.hsin.hr/2015/tasks/cerc2015_problems.pdf (the problem set's cover: 'Central Europe Regional "
        "Contest 2015, University of Zagreb, Faculty of Electrical Engineering and Computing, November 13-15, 2015')",
        "the problem set as sat; the one site is at Zagreb"),
    "cerc-2016": (
        [("set", "hr-zagreb", "hr-zagreb-university", "CERC 2016")],
        "University of Zagreb, Faculty of Electrical Engineering and Computing, Zagreb",
        "https://cerc.hsin.hr/2016/tasks/cerc2016_problems.pdf (the problem set's cover: 'University of Zagreb, Faculty "
        "of Electrical Engineering and Computing, November 18-20, 2016')",
        "the problem set as sat; the one site is at Zagreb"),
    "cerc-2017": (
        [("set", "hr-zagreb", "hr-zagreb-university", "CERC 2017")],
        "University of Zagreb, Faculty of Electrical Engineering and Computing, Zagreb",
        "https://cerc.hsin.hr/tasks/cerc2017_problems.pdf (the problem set's cover: 'University of Zagreb, Faculty of "
        "Electrical Engineering and Computing, November 17-19, 2017')",
        "the problem set as sat; the one site is at Zagreb"),
    "cerc-2022": (
        [("set", "si-ljubljana", "si-ljubljana-university", "CERC 2022")],
        "University of Ljubljana, Faculty of Computer and Information Science (Večna pot 113), Ljubljana",
        "https://cerc2022.acm.si/ (the contest's site, Wayback 2022-12-05, with its tasks and public scoreboard: 'All "
        "CERC 2022 activities will be held at the Faculty of Computer and Information Science, University of "
        "Ljubljana, Večna pot 113')",
        f"{EDITION}; the one site is at Ljubljana"),
    "cerc-2023": (
        [("set", "si-ljubljana", "si-ljubljana-university", "CERC 2023")],
        "University of Ljubljana, Faculty of Computer and Information Science (Večna pot 113), Ljubljana",
        "https://cerc2023.acm.si/ (the contest's site, Wayback 2024-04-23, with its public scoreboard and the recorded "
        "streams of the contest: 'All CERC 2023 activities will be held at the Faculty of Computer and Information "
        "Science, University of Ljubljana, Večna pot 113')",
        f"{EDITION}; the one site is at Ljubljana"),
    "colombia-maraton-2006": (
        [("add", "co-bogota"), ("add", "co-cartagena"), ("add", "co-cali"), ("add", "co-medellin"),
         ("add", "co-pereira")],
        "Bogotá, Cartagena, Cali, Medellín and Pereira",
        "http://www.acis.org.co/index.php?id=985 (the edition's page, Wayback, with its official results: 'Equipos en "
        "competencia Bogotá 38 Cartagena 12 Cali 10 Medellín 8 Pereira 9 COLOMBIA 77')",
        f"{EDITION}, counting the teams at each city; the record had no site (Pereira, GeoNames 3672486, is new)"),
    "colombia-maraton-2007": (
        [("add", "co-bogota"), ("add", "co-bucaramanga"), ("add", "co-cali"), ("add", "co-medellin"),
         ("add", "co-pereira")],
        "Bogotá, Bucaramanga, Cali, Medellín and Pereira",
        "http://www.acis.org.co/index.php?id=826 (Wayback: 'En Septiembre 29 de 2007, se realizó la XXI Maratón Nacional "
        "de Programación ACIS / REDIS ... Se tuvieron habilitadas subsedes ... en Bogotá, Bucaramanga, Cali, Medellín "
        "y Pereira')",
        "past tense (se realizó); the record had no site"),
    "ecna-1999": (
        [("set", "ca-waterloo", "ca-waterloo-university", None)], "University of Waterloo, Waterloo",
        "news:1999Nov14.142708.15694@jarvis.cs.toronto.edu (ut.dcs.general, 14 November 1999: 'this year's East "
        "Central NA Contest held at the University of Waterloo Nov 12-13th')",
        "past tense; the one site is at Waterloo"),
    "erc-1990": (
        [("set", "nl-eindhoven", "nl-eindhoven-tue", None)], "Eindhoven University of Technology, Eindhoven",
        "news:1576@svin02.info.win.tue.nl (the regional director's final standings: 'the European Programming Contest "
        "held on November 3 at Eindhoven University of Technology')",
        "past tense, with the results; the one site is at Eindhoven"),
    "far-east-russia-2018": (
        [("set", "ru-vladivostok", "ru-vladivostok-fefu", "Far Eastern Subregional Contest")],
        "Far Eastern Federal University, Vladivostok",
        "http://neerc.ifmo.ru/subregions/far-eastern.html (Wayback 2018-12-24: 'Host city: Vladivostok', 'Host "
        "university: Far-Eastern State University', 'Far Eastern subregional contest took place in Vladivostok on "
        "November 4, 2018')",
        "past tense; the page keeps the university's old name (FEFU since 2011, an alias of the node); the one site is "
        "at Vladivostok"),
    "hungary-2022": (
        [("add", "hu-budapest-elte")], "Eötvös Loránd University, Faculty of Informatics, Budapest",
        "https://versenyek.inf.elte.hu/2022/10/18/icpc-beszamolo/ (the report after the contest: 'A versenynek az ELTE "
        "Informatikai kara adott otthont', one workstation per team)",
        "past tense (adott otthont, was hosted): the contest sat at ELTE; the record had only the CMS's online site, "
        "which stays"),
    "jakarta-2016": (
        [("set", "id-jakarta", "id-jakarta-binus", "Asia Jakarta On-Site Regional Contest")], "BINUS University, Jakarta",
        "https://competition.binus.ac.id/icpc2016/report_2016.pdf (the report: 'The Final Round of the 2016 ACM-ICPC "
        "Asia Regional Jakarta Site was held on Sunday November 6, 2016 at BINUS UNIVERSITY')",
        "past tense; the onsite site is at Jakarta"),
    "jakarta-2026": (
        [("set", "id-jakarta", "id-jakarta-binus", "Asia Jakarta Onsite Regional Contest")],
        "BINUS University, Anggrek Campus, Jakarta",
        "https://competition.binus.ac.id/icpc2026/ (the contest's site, copy of 2026-12-08, with its final scoreboard: "
        "the rundown puts the contest of 29 November in the Software Laboratory Center, 'Anggrek Campus, BINUS "
        "University')",
        f"{EDITION}; the onsite site is at Jakarta"),
    "japan-2002": (
        [("add", "jp-nonoichi-kit")], "Kanazawa Institute of Technology (campus at Nonoichi, by Kanazawa)",
        "http://www.kitnet.jp/icpc/problems/problems.pdf (every statement headed 'Asia Regional Contest, Kanazawa, "
        "2002-11-04'), http://www.kitnet.jp/icpc/ajiakekka/index.html (the final standings under the Kanazawa "
        "Institute of Technology's banner) and http://www.kitnet.jp/icpc/ ('Kanazawa Regional Contest: Nov. 3rd, 2002. "
        "Kanazawa Institute of Technology Campus')",
        "the problem set as sat and the results on the host's site; the record had only the domestic preliminary's "
        "entry (Japan); KIT's campus is at Ōgigaoka, Nonoichi (GeoNames 1854979), next to Kanazawa"),
    "japan-2019": (
        [("set", "jp-yokohama", "jp-yokohama-sanbo-hall", "Asia Yokohama OnSite")], "Yokohama Sanbo Hall, Yokohama",
        "https://icpc.jp/2019/regional/ (the edition's page, copy of 2026-09-04, with the judges' commentaries and data: "
        "'Nov. 16 (Sat) Yokohama Sanbo Hall (横浜産貿ホール)', 'Nov. 17 (Sun) Yokohama Sanbo Hall') and the contest "
        "programme (Sanbo Hall, host Keio University)",
        f"{EDITION} (as japan-2024 and japan-2025 were placed); the one site is at Yokohama"),
    "japan-2022": (
        [("set", "jp-yokohama", "jp-yokohama-sanbo-hall", "Asia Yokohama OnSite")], "Yokohama Sanbo Hall, Yokohama",
        "https://icpc.jp/2022/regional/ (the edition's page, copy of 2026-09-04, with its standings: 'Venue Yokohama Sanbo "
        "Hall (横浜産貿ホール)') and the contest programme (Sanbo Hall, host Keio University)",
        f"{EDITION}; the one site is at Yokohama"),
    "kanpur-2008": (
        [("set", "in-kanpur", "in-kanpur-iitk", "Asia Kanpur 2008 Regional On Site Contest")],
        "Indian Institute of Technology Kanpur, Kanpur",
        "https://www.cse.iitk.ac.in/users/acm/archive/acm2008/files/Director_report.pdf (the director's report: 'the "
        "second round that was held on 15th and 16th December 2008 at IIT, Kanpur')",
        "past tense; the onsite site is at Kanpur"),
    "kanpur-2022": (
        [("set", "in-mathura", "in-mathura-gla", "GLA University, Mathura"),
         ("set", "in-kanpur", "in-kanpur-csjmu", "CSJM University, Kanpur")],
        "GLA University, Mathura; Chhatrapati Shahu Ji Maharaj University (CSJMU), Kanpur",
        "https://kanpurarchive2022.indiaicpc.in/?page_id=724 (the onsite results page: 'How To Reach GLA University, "
        "Mathura', 'How To Reach CSJM University, Kanpur') and https://kanpurarchive2022.indiaicpc.in/?page_id=698 (the "
        "team list, each team at Mathura or Kanpur)",
        f"{EDITION}; its two sites were at the two cities"),
    "kanpur-2024": (
        [("add", "in-kanpur-csjmu")], "Chhatrapati Shahu Ji Maharaj University (CSJMU), Kanpur",
        "https://kanpur.indiaicpc.in/?page_id=1250 (the results page, Wayback 2024-12-25: 'Result of Kanpur Onsite 2024 | "
        "ICPC Kanpur Site | CSJMU, Kanpur', under the university's banner)",
        f"{EDITION}; the record had no site"),
    "north-russia-qualification-2019": (
        [("add", "ru-saint-petersburg"), ("add", "ru-petrozavodsk"), ("add", "ru-murmansk"),
         ("add", "ru-velikiy-novgorod")],
        "Saint Petersburg, Petrozavodsk, Murmansk, Novgorod",
        f"http://nerc.itmo.ru/archive/2019/northern/nwq-2019-statements.pdf ({NWQ} 'Санкт-Петербург, Петрозаводск, "
        "Мурманск, Новгород, 6 октября 2019 года')",
        "the problem set as sat; the record had no site"),
    "north-russia-qualification-2022": (
        [("add", "ru-saint-petersburg"), ("add", "ru-murmansk"), ("add", "ru-velikiy-novgorod"), ("add", "ru-pskov"),
         ("add", "ru-petrozavodsk")],
        "Saint Petersburg, Murmansk, Novgorod, Pskov, Petrozavodsk",
        f"https://neerc.ifmo.ru/archive/2022/northern/nwq-2022-statements.pdf ({NWQ} 'Санкт-Петербург, Мурманск, "
        "Новгород, Псков, Петрозаводск, 8 октября 2022')",
        "the problem set as sat; the record had no site"),
    "north-russia-qualification-2023": (
        [("online", None)], "online",
        f"http://neerc.ifmo.ru/archive/2023/northern/nwq-2023-statements.pdf ({NWQ} 'Онлайн, 14 октября 2023')",
        "the contest's own problem set says it ran online; an online site, no place"),
    "north-russia-qualification-2024": (
        [("add", "ru-saint-petersburg-itmo"), ("add", "ru-saint-petersburg-spbu"), ("add", "ru-petrozavodsk-petrsu"),
         ("add", "ru-murmansk-mau"), ("online", None)],
        "ITMO University and Saint Petersburg State University, Saint Petersburg; Petrozavodsk State University; "
        "Murmansk Arctic University; online",
        f"http://neerc.ifmo.ru/archive/2024/northern/nwq-2024-statements-en.pdf ({NWQ} 'ITMO, SPb SU, PetrSU, MAU, "
        "Online, October 27, 2024')",
        "the problem set as sat; four physical sites and an online one; the record had no site"),
    "nkp-1997": (
        [("set", "nl-groningen", "nl-groningen-rug", "Groningen")],
        "Rijksuniversiteit Groningen, Instituut voor Wiskunde en Informatica, Groningen",
        "http://www.wing.rug.nl/~nkp/ (the contest's site, Wayback 2005-09-13, with its results ('uitslagen'): 'vindt "
        "dit jaar plaats aan de Rijksuniversiteit Groningen. De wedstrijd wordt gehouden op het Instituut voor "
        "Wiskunde en Informatica (IWI)')",
        f"{EDITION}; the one site is at Groningen"),
    "nkp-2001": (
        [("set", "nl-delft", "nl-delft-university-technology", "Delft")], "TU Delft, Delft",
        "https://chipcie.wisv.ch/archive/2001/nkp/nk01.pdf (the problem set's cover: 'Opgaven NKP 2001, 6 oktober 2001, "
        "TU Delft')",
        "the problem set as sat; the one site is at Delft"),
    "nkp-2004": (
        [("set", "nl-utrecht", "nl-utrecht-university", "Utrecht")], "Universiteit Utrecht, Utrecht",
        "http://2004.nkp.nl/ (the contest's site, Wayback 2005-12-15: its scoreboard is headed '23 oktober 2004, "
        "Universiteit Utrecht'; the rules: 'gehouden op zaterdag 23 oktober 2004 aan de faculteit Wiskunde en "
        "Informatica van de Universiteit Utrecht')",
        "the results name the university; the one site is at Utrecht"),
    "pacnw-1996": (
        [("add", "us-seattle-washington")], "University of Washington, Seattle",
        "news:E1Gt7o.Crn@undergrad.math.uwaterloo.ca (a UBC professor's mail of 25 November 1996: 'the Pacific Region "
        "Contest held at the UW in Seattle last Saturday')",
        "past tense; the standings show a second site that no document names, which is not added; the record had no "
        "site"),
    "pacnw-1998": (
        [("set", "us-corvallis", "us-corvallis-oregon-state", "Oregon State @ Corvallis")],
        "Oregon State University, Corvallis (California State University, Chico already on record)",
        "http://www.acmicpc-pacnw.org/Standings/1998/98Results.htm (the final standings, Wayback 2008-11-20, headed "
        "'Saturday November 14, 1998, Oregon State University, California State University, Chico')",
        "the results name both sites; the Oregon one was at the city"),
    "pacnw-2011": (
        [("set", "ca-fraser", "ca-burnaby-sfu", "Canada - Simon Fraser"),
         ("set", "us-stockton", "us-stockton-pacific", "N. California - U of Pacific in Stockton")],
        "Simon Fraser University, Burnaby; University of the Pacific, Stockton",
        "http://www.acmicpc-pacnw.org/Standings/2011_Pacific_Northwest_Regional_Contest.htm (the scoreboard, Wayback "
        "2013-01-27, per-site standings for 'Canada - Simon Fraser' and 'N. California - U of Pacific in Stockton')",
        "the results name the sites; the CMS's label 'Canada - Simon Fraser' had been read as the town of Fraser, "
        "Alberta; the Stockton site was at the city ('Logos Software, Bellingham' stays at its city with its name)"),
    "pacnw-2018": (
        [("set", "us-cheney-ewu", "us-spokane-whitworth", "Eastern Washington - Whitworth University")],
        "Whitworth University, Spokane",
        "http://www.acmicpc-pacnw.org/scoreboard/2018/index1.html (the scoreboard, Wayback 2018-11-09: per-site "
        "standings for 'Eastern Washington - Whitworth University')",
        "the results name the site; the CMS's 'Eastern Washington' group had been placed at Eastern Washington "
        "University, Cheney"),
    "pacnw-2019": (
        [("set", "us-cheney-ewu", "us-spokane-whitworth", "Eastern Washington - Whitworth University")],
        "Whitworth University, Spokane",
        "http://www.acmicpc-pacnw.org/scoreboard/2019/index1.html (the scoreboard, Wayback 2019-11-30: per-site "
        "standings for 'Eastern Washington - Whitworth University')",
        "the results name the site; the CMS's 'Eastern Washington' group had been placed at Eastern Washington "
        "University, Cheney"),
    "pacnw-2026": (
        [("set", "us-or", "us-newberg-george-fox", "Oregon - D1"), ("set", "us-or", "us-newberg-george-fox", "Oregon - D2"),
         ("set", "us-ca", "us-san-jose-sjsu", "California - D1"), ("set", "us-ca", "us-san-jose-sjsu", "California - D2")],
        "George Fox University, Newberg (Oregon); San José State University, San Jose (California)",
        "https://pnw.na.icpc.global/ (the region's site, copy of 2026-12-04, with the final scoreboard "
        "https://pnw.na.icpc.global/scoreboard/2026/real/index_D1.html: 'Sites for the November 14 regional are: UW "
        "Tacoma (Washington) ... George Fox (Oregon) ... University of British Columbia ... BYU Hawaii ... San Jose "
        "State University (California)')",
        f"{EDITION}; the Oregon and California sites were at their states; UW Tacoma, UBC and BYU Hawaii are on record; "
        "the micro-sites at Whitworth and CSU Humboldt, which the scoreboard folds into the Washington and California "
        "sites, are not added"),
    "pakistan-2015": (
        [("set", "pk-lahore", "pk-lahore-fast-nu", "Asia Lahore Onsite Regional Contest")], "FAST-NU Lahore Campus, Lahore",
        "http://lhr.nu.edu.pk/icpc/ (the contest's site, Wayback 2016-05-23: 'has taken place, the Final (On-Site) Round "
        "was held at the FAST-NU Lahore Campus. The result is out')",
        "past tense; the onsite site is at Lahore"),
    "qingdao-2018": (
        [("set", "cn-qingdao", "cn-qingdao-upc", "The 2018 ACM-ICPC Asia QingDao Onsite Contest")],
        "China University of Petroleum (East China), Qingdao",
        "http://acm.upc.edu.cn (the host's site, Wayback 2018-11-06, with the final standings posted 5 November: the "
        "handbook post '第43届ACM国际大学生程序设计竞赛亚洲区域赛（青岛）将在中国石油大学举行', the Wi-Fi post naming "
        "中国石油大学（华东）, the seat lookup for the contest floor)",
        f"{EDITION} (the host's own); the one site is at Qingdao"),
    "rmc-1996": (
        [("add", "us-salt-lake-city")], "Salt Lake City, Utah",
        "news:848642650.17724@news.Colorado.EDU (cu.cs.grads, November 1996: 'last weekend we attended the acm mountain "
        "regional programming contest in salt lake, utah')",
        "past tense, a participant's report; the record had no site"),
    "syria-2014": (
        [("set", "sy-damascus", "sy-damascus-university", None), ("set", "sy-latakia", "sy-latakia-tishreen", None)],
        "Damascus University, Damascus; Tishreen University, Latakia",
        "http://acmacpc.org/syria (Wayback 2014-09-24: 'The 2014 ACM SCPC Syrian Collegiate Programming Contest was "
        "held as multisite contest in Damascus university and Tishreen university between 21st and 23rd September')",
        "past tense; the two sites were at the two cities"),
    "tehran-2002": (
        [("set", "ir-tehran", "ir-tehran-sut", "Tehran Site/ Asia, Regional Contest")],
        "Sharif University of Technology, Tehran",
        "https://icpc.sharif.edu/2002/finalcontest/problems/A.DOC (every statement headed 'Asia Region, Tehran Site, "
        "Sharif University of Technology, 15 Nov. 2002')",
        "the problem set as sat; the onsite site is at Tehran"),
    "turkmenistan-2025": (
        [("set", "tm-ashgabat", "tm-ashgabat-iuhd", "Turkmenistan Regional Contest")],
        "International University for the Humanities and Development, Ashgabat",
        "http://neerc.ifmo.ru/subregions/turkmenistan.html (Wayback 2026-01-18: 'Host University: International "
        "University for the Humanities and Development', with the 2025 standings)",
        f"{EDITION}; the one site is at Ashgabat"),
    "vietnam-national-2012": (
        [("add", "vn-ho-chi-minh-city"), ("add", "vn-da-nang-dtu"), ("add", "vn-can-tho"), ("add", "vn-nha-trang"),
         ("add", "vn-haiphong")],
        "Ho Chi Minh City; Duy Tan University, Da Nang; Can Tho; Nha Trang; Haiphong (Hanoi already on record)",
        "https://files02.duytan.edu.vn/svruploads/news-duytan/uploads/files/trai-nghiem-cung-lap-trinh-acmicpc.pdf "
        "(Duy Tan University's news after the round: '160 đội tuyển trên toàn quốc đã dự thi tại các điểm cầu: Hà Nội, "
        "Tp. Hồ Chí Minh, Đà Nẵng, Cần thơ, Nha Trang (Khánh Hòa), Hưng Yên - Hải Dương, Hải Phòng...', the central "
        "region's teams at Duy Tan University)",
        "past tense (đã dự thi, competed); 'Hưng Yên - Hải Dương', one site named for two towns, is not added; Haiphong "
        "(GeoNames 1581298) is new"),
    "vietnam-national-2013": (
        [("add", "vn-da-nang-dtu"), ("add", "vn-nha-trang"), ("add", "vn-ho-chi-minh-city")],
        "Duy Tan University, Da Nang; Nha Trang; Ho Chi Minh City (Hanoi already on record)",
        "https://files02.duytan.edu.vn/svruploads/news-duytan/uploads/files/"
        "4-doi-tuyen-duy-tan-gianh-tam-ve-chinh-thuc-tham-du-acmicpc-chau-a.pdf (Duy Tan University's news: 'Sáng ngày "
        "26/10/2013, 165 đội tuyển ... đã hội tụ tại 4 điểm cầu gồm Thủ đô Hà Nội, Tp. Đà Nẵng, Nha Trang (Khánh Hòa) "
        "và Tp. Hồ Chí Minh', the central teams at Duy Tan University)",
        "past tense; the record had only Hanoi"),
    "west-neerc-2026": (
        [("set", "by-minsk", "by-minsk-bsu", "Belarus Regional Contest")], "Belarusian State University, Minsk",
        "https://nerc.itmo.ru/subregions/western.html (copy of 2026-12-04: 'Host University: Belarusian State "
        "University', with the 2026 standings)",
        f"{EDITION}; the one site is at Minsk"),
    "west-siberia-2023": (
        [("set", "ru-novosibirsk", "ru-novosibirsk-nstu", "West Siberian Regional Contest")],
        "Novosibirsk State Technical University (NSTU), Novosibirsk",
        "https://olymp.nstu.ru/contests/downloadproblems/1060 (the problem set as sat, Wayback 2023-12-08: every page "
        "headed 'Novosibirsk 2023, NSTU', titled 'The 2023 ICPC West Siberian Regional Contest, Novosibirsk, November "
        "18, 2023')",
        "the problem set as sat (as west-siberia-2019 and 2022 were placed); the one site is at Novosibirsk"),
    "west-siberia-2025": (
        [("set", "ru-novosibirsk", "ru-novosibirsk-nstu", "West Siberian Regional Contest")],
        "Novosibirsk State Technical University (NSTU), Novosibirsk",
        "https://olymp.nstu.ru/contests/downloadproblems/3064 (the problem set as sat, Wayback 2025-12-08: every page "
        "headed 'Novosibirsk 2025, NSTU', titled 'The 2025 ICPC West Siberian Regional Contest, Novosibirsk, November "
        "22, 2025')",
        "the problem set as sat; the one site is at Novosibirsk"),
    "wf-2016": (
        [("set", "th-phuket", "th-phuket-sports-arena", None)], "Phuket Sports Arena, Phuket",
        f"{CPHOF}2016 (the standings, Wayback 2021-10-23: 'Venue: Phuket Sports Arena, Phuket, Thailand')",
        "the results name the venue; the row named the host, Prince of Songkla University, which the solutions slides "
        "(https://www.csc.kth.se/~austrin/icpc/finals2016solutions.pdf) give as host, not as the contest floor"),
    "wf-2017": (
        [("set", "us-rapid-city", "us-rapid-city-rushmore-plaza", None)], "Rushmore Plaza Civic Center, Rapid City, SD",
        f"{CPHOF}2017 (the standings, Wayback 2021-10-23: 'Venue: Rushmore Plaza Civic Center, Rapid City, SD, United "
        "States')",
        "the results name the venue; the one site is at Rapid City"),
    "wf-2018": (
        [("set", "cn-beijing", "cn-beijing-peking", None)],
        "Peking University (its Khoo Teck Puat Gymnasium), Beijing",
        f"{CPHOF}2018 (the standings, Wayback 2021-10-23: 'Venue: Peking University's Khoo Teck Puat Gymnasium, Beijing, "
        "China')",
        "the results name the venue, on Peking University's campus; the one site is at Beijing"),
    "wf-2019": (
        [("set", "pt-porto", "pt-porto-alfandega", None)], "Alfândega do Porto Congress Centre, Porto",
        f"{CPHOF}2019 (the standings, Wayback 2021-10-23: 'Venue: Alfândega Congress Centre, Porto, Portugal'); "
        "https://worldfinals.icpc.global/2019/ names the host, the University of Porto",
        "the results name the venue; the one site is at Porto"),
    "wf-2020": (
        [("set", "ru-moscow", "ru-moscow-manege", None)], "Moscow Manege, Moscow",
        f"{CPHOF}2020 (the standings, Wayback 2021-10-06: 'Venue: Moscow Manege, Moscow, Russia')",
        "the results of the contest of 5 October 2021 name its venue, so it was held onsite there; the one site is at "
        "Moscow"),
    "wf-2021": (
        [("set", "bd-dhaka", "bd-dhaka-iccb", None)], "International Convention City Bashundhara (ICCB), Dhaka",
        f"{CPHOF}2021 (the standings, Wayback 2022-11-19: 'Venue: International Convention City Bashundhara, Dhaka, "
        "Bangladesh'); the host was the University of Asia Pacific",
        "the results of the contest of 10 November 2022 name its venue, so it was held onsite there; the one site is at "
        "Dhaka"),
    "wf-2022": (
        [("set", "eg-luxor", "eg-luxor-jolie-ville", None)], "Jolie Ville Resort & Spa Kings Island Luxor, Luxor",
        f"{CPHOF}2022 (the standings, Wayback 2024-05-22: 'Venue: Jolie Ville Resort & SPA Kings Island Luxor, Luxor, "
        "Egypt'); the problem set's banner: 'hosted by AASTMT'",
        "the results name the venue; the one site is at Luxor"),
    "wf-2025": (
        [("set", "az-baku", "az-baku-convention-center", None)], "Baku Convention Center, Baku",
        f"{CPHOF}2025 (the standings, Wayback 2025-09-05: 'Venue: Baku Convention Center, Baku, Azerbaijan')",
        "the results name the venue (the row's medium confidence: the reader cited the ICPC News page, the venue is "
        "cphof's); the one site is at Baku"),
}

# ------------------------------------------------------------------------------------------- no change needed
# (contest, fact): (check, why); check is a tuple of location ids that must all be on record, ("online",) for an
# online site, or ("date", day)
ON = ("online",)
SHARM = "Sharm el-Sheikh is already on record (the CMS's 'unofficial' group's place)"
SAME = {
    ("acpc-2006", "location"): (("ma-ifrane-aui",), "already at Al Akhawayn University, Ifrane"),
    ("acpc-2008", "location"): (("eg-alexandria-aast",), "already at the Arab Academy for Science and Technology, Alexandria"),
    ("acpc-2014", "location"): (("eg-sharm-el-sheikh",), f"already at Sharm el-Sheikh"),
    ("acpc-2016", "location"): (("eg-sharm-el-sheikh",), SHARM),
    ("acpc-2017", "location"): (("eg-sharm-el-sheikh",), SHARM),
    ("acpc-2018", "location"): (("eg-sharm-el-sheikh",), SHARM),
    ("aec-2022", "date"): (("date", "2023-03-25"), "the record already has 25 March 2023"),
    ("armenia-2019", "location"): (("am-yerevan-ysu",), "already at Yerevan State University; the faculty adds nothing"),
    ("azerbaijan-2019", "location"): (("az-baku-engineering",), "already at Baku Engineering University"),
    ("azerbaijan-2021", "location"): (ON, "already online (the online site at Baku Engineering University)"),
    ("brazil-2007", "location"): (("br-belo-horizonte-ufmg",), "the final's site at UFMG is already on record"),
    ("brazil-2014", "location"): (("br-fortaleza-unifor",), "already at UNIFOR, Fortaleza"),
    ("brazil-2019", "location"): (("br-campina-grande-unifacisa",), "already at UNIFACISA, Campina Grande"),
    ("brazil-2024", "location"): (("br-joao-pessoa-ifpb",), "already at IFPB, João Pessoa"),
    ("brazil-2026", "location"): (("br-uberlandia",), "already at Uberlândia (the SBC page only announces the city)"),
    ("brazil-first-phase-2021", "location"): (ON, "already online, by state"),
    ("bulgaria-2011", "location"): (("bg-shumen-university",), "already at Shumen University"),
    ("central-russia-2018", "location"): (("ru-yaroslavl-ysu",), "already at Yaroslavl State University"),
    ("central-russia-2019", "location"): (("ru-yaroslavl-ysu",), "already at Yaroslavl State University"),
    ("cerc-2005", "location"): (("hu-budapest-bme",), "already at BME, Budapest"),
    ("cerc-2012", "location"): (("pl-krakow-jagiellonian",), "already at the Jagiellonian University, Kraków"),
    ("cerc-2013", "location"): (("pl-krakow-jagiellonian",), "already at the Jagiellonian University, Kraków"),
    ("cerc-2014", "location"): (("pl-krakow-jagiellonian",), "already at the Jagiellonian University; the building adds nothing"),
    ("changchun-2015", "location"): (("cn-changchun-northeast-normal",), "already at Northeast Normal University"),
    ("dhaka-2022", "location"): (("bd-dhaka-green-university",), "already at Green University of Bangladesh; its permanent "
                                 "campus is at Rupganj, Narayanganj, outside Dhaka: a question for the node, not this contest"),
    ("ecna-1996", "location"): (("us-notre-dame-university",), "already at the University of Notre Dame"),
    ("erc-1989", "location"): (("nl-eindhoven-tue",), "already at Eindhoven University of Technology"),
    ("georgia-2017", "location"): (("ge-tbilisi-freeuni",), "already at the Free University of Tbilisi, whose campus the "
                                   "Kakha Bendukidze campus is"),
    ("georgia-2022", "location"): (("ge-tbilisi-freeuni", "ge-kutaisi-atsu"), "already at the Free University of Tbilisi "
                                   "(the Kakha Bendukidze campus) and Akaki Tsereteli State University"),
    ("india-2016", "location"): (("in-gwalior-abv-iiitm",), "ABV-IIITM Gwalior is already one of its sites"),
    ("jakarta-2012", "location"): (("id-jakarta-binus",), "already at BINUS University"),
    ("jakarta-2014", "location"): (("id-jakarta-binus",), "already at BINUS University"),
    ("jakarta-2015", "location"): (("id-jakarta-binus",), "already at BINUS University"),
    ("jordan-2014", "location"): (("jo-amman-asu",), "already at Applied Science Private University, Amman"),
    ("kunming-2021", "location"): (ON, "already online"),
    ("kyrgyzstan-2019", "location"): (("kg-bishkek-krsu",), "already at the Kyrgyz-Russian Slavic University"),
    ("lac-2025", "location"): (("br-salvador-ufba",), "already at UFBA, Salvador"),
    ("nena-1994", "location"): (("us-oswego-suny",), "already at SUNY Oswego"),
    ("nena-2014", "location"): (("us-rochester-rit",), "already at RIT; the building adds nothing (and the page announces it)"),
    ("nena-atlantic-1999", "location"): (("ca-st-johns-memorial-newfoundland",), "already at Memorial University, St. John's"),
    ("nena-central-2002", "location"): (("us-springfield-ma-western-new-england",), "already at Western New England College"),
    ("nkp-1996", "location"): (("nl-eindhoven",), "already at Eindhoven; the page names the organisers, not the venue"),
    ("nkp-2002", "location"): (("nl-amsterdam-vrije",), "already at the Vrije Universiteit Amsterdam"),
    ("north-russia-2021", "location"): (ON, "already online (organised from Saint Petersburg)"),
    ("nwerc-1994", "location"): (("nl-amsterdam-vrije",), "already at the Vrije Universiteit; the building adds nothing"),
    ("nwerc-2000", "location"): (("de-darmstadt-technische",), "already at TU Darmstadt"),
    ("nwerc-2001", "location"): (("de-darmstadt-technische",), "already at TU Darmstadt"),
    ("nwerc-2003", "location"): (("se-lund-institute-technology",), "already at Lund Institute of Technology"),
    ("nwerc-2004", "location"): (("se-lund-institute-technology",), "already at Lund Institute of Technology"),
    ("nwerc-2005", "location"): (("se-stockholm-kth",), "already at KTH"),
    ("nwerc-2006", "location"): (("se-stockholm-kth",), "already at KTH"),
    ("nwerc-2007", "location"): (("nl-utrecht-university",), "already at Utrecht University"),
    ("nwerc-2008", "location"): (("nl-utrecht-university",), "already at Utrecht University"),
    ("nwerc-2009", "location"): (("de-nuremberg-fau",), "already at Friedrich-Alexander University"),
    ("nwerc-2010", "location"): (("de-bremen-jacobs",), "already at Jacobs University Bremen"),
    ("nwerc-2011", "location"): (("de-bremen-jacobs",), "already at Jacobs University Bremen"),
    ("nwerc-2026", "location"): (("de-karlsruhe-kit",), "already at the Karlsruhe Institute of Technology"),
    ("qatar-2026", "location"): (("qa-doha-carnegie-mellon-qatar",), "already at Carnegie Mellon University in Qatar"),
    ("rmc-1998", "location"): (("us-boulder-colorado", "us-salt-lake-city-utah", "ca-lethbridge-university"),
                               "the three sites are already on record"),
    ("rmc-2003", "location"): (("ca-lethbridge-university", "us-bozeman-montana", "us-salt-lake-city-utah",
                                "us-colorado-springs-uccs", "us-tucson-arizona"), "the five host sites are already on record"),
    ("rmc-2005", "location"): (("ca-saskatoon-saskachewan", "us-orem-uvu", "us-boulder-colorado",
                                "us-socorro-new-mexico-tech"), "the four host sites are already on record"),
    ("rmc-2006", "location"): (("ca-saskatoon-saskatchewan", "us-salt-lake-city-utah", "us-boulder-colorado",
                                "us-socorro-new-mexico-tech"), "the four host sites are already on record"),
    ("rmc-2007", "location"): (("ca-saskatoon-saskatchewan", "us-salt-lake-city-utah", "us-tucson-arizona"),
                               "the three host sites are already on record"),
    ("rmc-2010", "location"): (("ca-saskatoon-saskatchewan", "us-salt-lake-city-utah", "us-fort-collins-csu",
                                "us-tucson-arizona"), "the four host sites are already on record"),
    ("rmc-2011", "location"): (("ca-edmonton-alberta", "us-south-jordan-neumont-computer", "us-fort-collins-csu",
                                "us-tucson-arizona"), "the four host sites are already on record"),
    ("seerc-1998", "location"): (("ro-bucharest-upb",), "already at University Politehnica of Bucharest"),
    ("seusa-2002", "location"): (("us-daytona-beach-embry-riddle",), "already at Embry-Riddle, Daytona Beach"),
    ("seusa-2026", "location"): (("us-atlanta-georgia", "us-dahlonega-ung", "us-birmingham-samford", "us-tallahassee-fsu",
                                  "us-charleston-college", "us-miami-fiu", "us-pensacola-uwf"),
                                 "the seven sites are already on record"),
    ("singapore-2001", "location"): (("sg-singapore-nanyang-technological",), "already at Nanyang Technological "
                                     "University; the auditorium is inside it"),
    ("socal-2008", "location"): (("us-riverside-rcc",), "already at Riverside City College"),
    ("socal-2009", "location"): (("us-riverside-rcc",), "already at Riverside City College"),
    ("socal-2010", "location"): (("us-riverside-rcc",), "already at Riverside City College"),
    ("socal-2011", "location"): (("us-riverside-rcc",), "already at Riverside City College"),
    ("south-africa-2002", "location"): (("za-pretoria-university", "za-cape-town-uct", "za-grahamstown-rhodes"),
                                        "the three sites are already on record"),
    ("south-america-south-2016", "location"): (("ar-buenos-aires", "pe-lima", "cl-santiago", "bo-la-paz"),
                                               "the four sites are already on record"),
    ("south-pacific-2015", "location"): (("nz-auckland-aut",), "already at AUT"),
    ("south-pacific-2022", "location"): (("au-sydney-unsw",), "the regional final at UNSW is already on record"),
    ("south-pacific-2025", "location"): (("au-sydney-unsw",), "the regional final at UNSW is already on record"),
    ("south-pacific-2026", "location"): (("au-sydney-unsw",), "the regional final at UNSW is already on record"),
    ("swiss-subregional-2024", "location"): (("ch-lausanne-epfl",), "already at EPFL; the rooms add nothing"),
    ("tap-2015", "location"): (("ar-buenos-aires", "ar-cordoba", "ar-rosario", "ar-la-plata", "ar-resistencia",
                                "ar-chilecito", "ar-neuquen", "ar-rio-cuarto-universidad-nacional", "ar-bahia-blanca"),
                               "the nine sites are already on record"),
    ("thailand-national-2026", "location"): (("th-bangkok-kasetsart",), "already at Kasetsart University"),
    ("urals-2002", "location"): (("ru-chelyabinsk-susu",), "already at South Ural State University"),
    ("vietnam-national-2016", "location"): (ON, "already online, hosted by Nha Trang University"),
    ("vietnam-national-2017", "location"): (("vn-hanoi-vnu-engineering", "vn-hanoi-hust", "vn-ho-chi-minh-city-hcmus",
                                             "vn-ho-chi-minh-city-uit", "vn-da-nang", "vn-nha-trang",
                                             "vn-can-tho-university"),
                                            "the team list's sites are already on record (as the CMS typed them)"),
    ("vietnam-national-2018", "location"): (("vn-hanoi-ptit", "vn-hanoi-vnu-engineering", "vn-ho-chi-minh-city-hcmus",
                                             "vn-ho-chi-minh-city-uit", "vn-da-nang", "vn-nha-trang"),
                                            "the team list's sites are already on record (as the CMS typed them)"),
    ("vietnam-national-2019", "location"): (("vn-hanoi-ptit", "vn-hanoi-hust", "vn-hanoi-vnu-engineering",
                                             "vn-ho-chi-minh-city-hcmus", "vn-ho-chi-minh-city-uit",
                                             "vn-ho-chi-minh-city-iuh", "vn-da-nang-university-science-technology",
                                             "vn-can-tho-university"),
                                            "the standings' sites are already on record (as the CMS typed them)"),
    ("werc-1992", "location"): (("be-gent-university",), "already at Ghent University"),
    ("west-neerc-2021", "location"): (ON, "already online, at Minsk; BSU is the host, and no place is added to an online "
                                      "contest"),
    ("wf-2004", "location"): (("cz-prague-obecni-dum",), "already at the Municipal House (applied 2026-12-12)"),
    ("xian-2014", "location"): (("cn-xian-nwpu",), "already at Northwestern Polytechnical University"),
}

# ------------------------------------------------------------------------------------------------------ held
ANN = "announced venue only"
ANNR = "announced venues are left as they are (Fredrik, 2026-12-12)"
NOREP = "the page names the host but does not report the contest as held (no 'took place', no results of this edition)"
Y2021 = ("a 2020-21 contest: an onsite place is held unless a document reports it held onsite there, and whether the "
         "record's onsite sites become online is the open question to Fredrik")
# (contest, fact): (why, ruling wanted)
HELD = {
    # dates
    ("angola-2024", "date"): ("a calendar entry of the Africa and Arab region (acpc.global, 'Start: October 10, 2024 @ 12:00 "
                              "am End: October 11, 2024 @ 12:00 am'): a plan, not a report; one day from the CMS's 11 "
                              "October, which stays", False),
    ("azerbaijan-2007", "date"): ("announcement only: 'Azerbaijan subregional contest will take place in Baku on November 4, "
                                  "2007'; the date stays blank until a report names the day", False),
    ("hungary-2024", "date"): ("announcement only: the ELTE post of 2024-09-22 says the contest 'will be held on October 19'; "
                               "no report after it is held", False),
    ("hungary-2025", "date"): ("announcement only: the ELTE post of 2025-09-18 says the contest 'will be held on October 11'; "
                               "no report after it is held", False),
    ("japan-2002", "date"): ("every statement of the problem set as sat is headed 'Asia Regional Contest, Kanazawa, "
                             "2002-11-04' (http://www.kitnet.jp/icpc/problems/problems.pdf, seen), which by DEFINITIONS.md "
                             "makes 4 November the contest day (the front page: held on 'November 3rd (Sun) and 4th "
                             "(M)'); but decision 38 of 2026-11-26 moved the record from 4 to 3 November on the front "
                             "page's 'Kanazawa Regional Contest: Nov. 3rd, 2002': whether to move it back is Fredrik's",
                             True),
    ("lebanon-2024", "date"): ("a calendar entry (acpc.global/event/lcpc2024: 'Start: October 4, 2024'): a plan, not a "
                               "report; five weeks from the CMS's 9 November, and no document of the contest names a day",
                               False),
    ("nanchang-2019", "date"): ("a third party: the Luogu/XCPCIO replay board's start time (2019-11-11 01:00 UTC); the record "
                                "now has 10 November (the row's 29 November is gone); a third party does not change a day",
                                False),
    ("ncna-2013", "date"): ("the problem set's footer reads 'NCNA Programming Contest - November 7, 2013', a Thursday; NCNA "
                            "runs on a Saturday at all its sites (2012: 3 November, 2014: 8 November, both Saturdays), so "
                            "the footer is by all signs the day the set was finished; the CMS's Saturday 9 November stays",
                            False),
    ("south-pacific-1993", "date"): ("the only document naming 11 November 1993 (a Thursday) is a scanned last page of the "
                                     "problem set, a Problem H that is not among the set's seven; ACM's list of 1993-94 "
                                     "regionals planned 4 December; a gap of over three weeks and no report names the "
                                     "day", True),
    ("south-pacific-division-2025", "date"): ("announcement only: 'The Preliminary Contest will be held on 14th September "
                                              "2025'; no report after it is held", False),
    ("turkey-2020", "date"): ("two rounds: inzva's report says the Qualification Round ran on 12 December and the Final on 26 "
                              "December 2020 (both boards are cited by the contest); which round turkey-2020 is (or whether "
                              "they are two contests, rounds being contests by the ruling of 2026-11-24) is a ruling", True),
    ("urals-2002", "date"): ("the schedule has two main rounds, 24 and 26 April 2002, whose results are added up; the record "
                             "has the last of them, the day DEFINITIONS.md gives a contest held over several days", False),
    ("urals-2003", "date"): ("the schedule has two main rounds, 23 and 25 April 2003, whose results are added up; the record "
                             "has the last of them, the day DEFINITIONS.md gives a contest held over several days", False),
    ("werc-1992", "date"): ("ACM's list of 1992 regionals dated 10/6/92, before the contest ('CONTEST DATE: 11/14/92'): a "
                            "plan; one day from the record's 15 November", False),
    # locations
    ("amritapuri-2022", "location"): (f"{ANN}: 'to be held at Amritapuri & Bangalore campuses' (copy of 2023-03-22, before "
                                      f"the contest of 1-2 April 2023); {ANNR}", False),
    ("amritapuri-2023", "location"): (f"{ANN}: 'to be held at Amritapuri, Coimbatore & Bengaluru campuses' (copy of "
                                      f"2023-12-02, before the contest of 27-28 January 2024); {ANNR}", False),
    ("awc-2024", "location"): (f"{ANN}: 'will be held at Mathura, Dhaka, Topi, and Tehran on March 7-8, 2025', and the team "
                               "list's venue column; no results name the venues; the record's one site (Kolkata, the CMS's) "
                               f"stays; {ANNR}", False),
    ("azerbaijan-2026", "location"): ("the subregion page names two host universities in one city (Azerbaijan Technical "
                                      "University, ADA University) for the contest of 8 November and the record has one "
                                      "site at Baku: it cannot be set to one (as georgia-2022 in run7)", True),
    ("caribbean-2026", "location"): (f"{ANN}: the 'Convocatoria' (call for participation) lists the SEDES; {ANNR}", False),
    ("central-russia-2026", "location"): (f"{NOREP}: the page's archive has only the 2026 qualification for this season; "
                                          "'Host University: Yaroslavl State University'", False),
    ("cerc-2021", "location"): ("the site says the contest 'will take place online from 22. April to 24. April 2022, in local "
                                "proctored environments' (final, 31 March 2022); the record has a physical site at "
                                f"Ljubljana; {Y2021}", True),
    ("colombia-maraton-2025", "location"): (f"{ANN}: 'se llevará a cabo el próximo 18 de octubre' with the host "
                                            f"universities of the six cities; the six cities are on record; {ANNR}", False),
    ("east-siberia-2022", "location"): (f"{NOREP} (copy of 2023-01-29: 'Host city: Krasnoyarsk', 'Host university: Siberian "
                                        "Federal University')", False),
    ("far-east-russia-2023", "location"): (f"{NOREP} (copy of 2023-11-28: 'Host university: Far-Eastern Federal "
                                           "University')", False),
    ("far-east-russia-2024", "location"): ("the copy (2024-11-02) is from before the contest of 24 November: an announced "
                                           f"host; {ANNR}", False),
    ("far-east-russia-2026", "location"): (f"{ANN}: the CATS page says the stage 'will be held' at FEFU on 29 November 2026; "
                                           f"{ANNR}", False),
    ("georgia-2023", "location"): (f"{NOREP} (copy of 2023-12-03: two host cities and universities, Tbilisi Free University "
                                   "and Akaki Tsereteli State University)", False),
    ("georgia-2024", "location"): (f"{NOREP} (copy of 2025-05-15: two host universities)", False),
    ("hungary-2019", "location"): (f"{ANN}: 'Az országos verseny időpontja és helye: Lovarda, 2019. október 20.' with what "
                                   "'will be' handed out; the record has only the CMS's online site", False),
    ("hungary-2024", "location"): (f"{ANN}: the post of 2024-09-22 says the contest is held in ELTE's 'Lovarda' laboratory; "
                                   f"{ANNR}", False),
    ("hungary-2025", "location"): (f"{ANN}: the post of 2025-09-18 says the contest is held in ELTE's 'Lovarda' laboratory; "
                                   f"{ANNR}", False),
    ("japan-2003", "location"): ("the University of Aizu comes only from pages copied before the contest (2003-10-17/22: "
                                 "'The Aizu Regional Contest will be November 1-3, 2003 in the University of Aizu'); the "
                                 "problem set as sat names only Aizu ('Asia Regional Contest, Aizu, 2003-11-02'), which is "
                                 "on record", False),
    ("jordan-2016", "location"): (f"{ANN}: 'JCPC2016 will be hosted by The University of Jordan (JU) 30/9-1/10/2016'; "
                                  f"{ANNR}", False),
    ("kolkata-kanpur-2018", "location"): (f"{ANN}: the guide says the contest at the Kolkata centre 'will be held' at GNIT; "
                                          f"{ANNR}", False),
    ("lac-2026", "location"): (f"{ANN}: 'the third edition will take place in Santiago, Chile, hosted by Pontificia "
                               "Universidad Católica de Chile and Universidad Técnica Federico Santa María' (two hosts, no "
                               "venue); Santiago is on record", False),
    ("mcpc-2020", "location"): (f"the home page says 'This will be an online contest'; the record has nine physical sites; "
                                f"{Y2021}", True),
    ("morocco-2013", "location"): (f"{ANN}: 'will be hosted by ... (ENSIAS), Rabat'; {ANNR}", False),
    ("neerc-2003", "location"): ("announcement only ('will take place in St. Petersburg, Barnaul and Tbilisi'); the problem "
                                 "set as sat names 'St Petersburg – Barnaul – Yerevan', which run8 applied (Barnaul) and "
                                 "the record has", False),
    ("nena-2019", "location"): (f"{ANN}: the finals page ('will be held') names the satellite contest at Mount Allison "
                                "University, Sackville; no results name it", False),
    ("nena-east-2001", "location"): ("the results page's heading names the three colleges that ran the distributed Boston "
                                     "Preliminary, not where its teams sat; the record has the BOSPRE node", False),
    ("nena-east-2002", "location"): ("the results page's heading names the three colleges that ran the distributed Boston "
                                     "Preliminary, not where its teams sat; the record has the BOSPRE node", False),
    ("shanghai-2021", "location"): ("a planned venue: the PKU page says the onsite contest is to be held at Shanghai "
                                    "University's Baoshan campus, with an online fallback; announced venues are left as they "
                                    "are, and 2021", False),
    ("south-america-south-2015", "location"): ("the edition's page lists the Bolivian site at Yacuiba; the record's (the "
                                               "CMS's) is at Oruro, which would have to go: a ruling", True),
    ("south-america-south-2026", "location"): (f"{ANN}: 'UTN Facultad Regional Santa Fe will be the Sudamérica-Sur site'; "
                                               f"{ANNR}", False),
    ("south-russia-2021", "location"): ("announcement only: 'will take place in Online on October 10, 2021; November 16, "
                                        "2021' ('Host city: Online', host Saratov State University); the record has no site",
                                        False),
    ("south-russia-2026", "location"): ("the organisers' site names Saratov State University as organiser (page titles, "
                                        "footer), not the venue; Saratov is on record", False),
    ("swerc-1996", "location"): (f"{ANN}: the call for participation ('two sites ... ETH Zuerich ... and Universidad da "
                                 f"Valladolid'), written before the contest; {ANNR}", False),
    ("tajikistan-2023", "location"): (f"{NOREP} (copy of 2024-05-19: 'Host city: Dushanbe')", False),
    ("tap-2021", "location"): (f"the registration post says 'Sede: Virtual'; the record has thirteen physical sites; {Y2021}",
                               True),
    ("tunisia-2017", "location"): ("the edition's page (Wayback 2017-04-29, with a Scoreboard) names Sup'Com at the El "
                                   "Ghazala Technopark in Ariana, a city of its own next to Tunis; the record has three "
                                   "entries at Tunis (the CMS's 'tun', 'unofficial' and one unnamed): moving them is a "
                                   "ruling", True),
    ("turkey-2019", "location"): ("inzva's report: 'We held the Turkish Programming Contest 2019 in our home, Beykoz Kundura' "
                                  "(Istanbul); the record's one site, the CMS's 'Turkey Site', is at Ankara, which would "
                                  "have to go: a ruling", True),
    ("vietnam-2015", "location"): ("already at HUBT (Hanoi); the final report puts the contest floor at 'the main contest venue "
                                   "in HUBT - Bac Ninh campus', in another province; whether the campus becomes a node of "
                                   "its own (and in which town) is a ruling", True),
    ("vietnam-2021", "location"): (f"{ANN}: 'will be held on March 24-25, 2022 at the FPT University' (Hoa Lac); the record "
                                   "has an online site; 2021", False),
    ("vietnam-2022", "location"): ("the front page (Wayback 2023-02-21) only says 'Hosted by HCMC University of Technology and "
                                   "Education', with no report or results; the record has no site", False),
    ("vietnam-2023", "location"): ("the copy (2023-12-07) is from before the contest of 8 December: an announced host and "
                                   f"venue; {ANNR}", False),
    ("vietnam-2024", "location"): ("the copy (2024-12-08) is from before the contest of 13 December: an announced host and "
                                   f"venue; {ANNR}", False),
    ("west-neerc-2008", "location"): ("the BSU page (Wayback 2008-10-22) is from before the contest: '23-25 октября 2008 года "
                                      "состоятся' (will take place), the FAMCS named as organiser", False),
    ("west-neerc-2023", "location"): (f"{NOREP} (copy of 2023-11-28: 'Host city: Minsk', 'Host university: Belarusian "
                                      "State University')", False),
    ("west-siberia-2021", "location"): ("the problem set as sat is headed 'Novosibirsk 2021, NSTU', but no document reports "
                                        f"the contest held onsite; the record has no site; {Y2021}", True),
    ("west-siberia-2026", "location"): (f"{NOREP} (copy of 2026-12-04: 'Host University: Novosibirsk State Technical "
                                        "University'; no 2026 standings)", False),
}


class Stale(Exception):
    pass


def apply_ops(c: dict, ops: list) -> list[str]:
    """add / set / online on contest c in place; what changed. `set` is matched by (location, CMS name) so a contest
    with two entries at one place (D1, D2) is set entry by entry; raises Stale when the record no longer has the
    site a `set` expects."""
    if "sites" not in c:
        put(c, "sites", [])
    sites = c["sites"]
    done = []
    for op in ops:
        phys = [s for s in sites if not s.get("type")]
        if op[0] == "add":
            if op[1] not in {s.get("location") for s in phys}:
                sites.append({"location": op[1]})
                done.append(f"add {op[1]}")
        elif op[0] == "set":
            was, new, name = op[1], op[2], op[3]
            if any(s.get("location") == new and s.get("name") == name for s in phys):
                continue
            hit = [s for s in phys if s.get("location") == was and s.get("name") == name]
            if len(hit) != 1:
                raise Stale(f"{len(hit)} physical sites at {was} named {name!r}")
            hit[0]["location"] = new
            done.append(f"set {was} -> {new}" + (f" ({name})" if name else ""))
        elif op[0] == "online":
            loc = op[1]
            if any(s.get("type") == "online" and s.get("location") == loc for s in sites):
                continue
            sites.append({"location": loc, "type": "online"} if loc else {"type": "online"})
            done.append(f"online {loc or '(no place)'}")
        else:
            raise ValueError(op)
    if not sites:
        del c["sites"]
    return done


def check_same(c: dict, check: tuple) -> str | None:
    """None when the record has what the row says, else what it lacks."""
    if check[0] == "date":
        return None if str(c.get("date") or "") == check[1] else f"date is {c.get('date')}, not {check[1]}"
    sites = c.get("sites") or []
    if check == ON:
        return None if any(s.get("type") == "online" for s in sites) else "no online site"
    have = {s.get("location") for s in sites}
    missing = [x for x in check if x not in have]
    return f"not on record: {missing}" if missing else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    rows = []
    for run in RUNS:
        for r in json.loads((ROOT / "data" / "describe" / run / "contest-facts.json").read_text()):
            if r["class"] in ("conflict", "fills-blank"):
                rows.append({**r, "run": run})
    keyed = {(r["contest"], r["fact"]): r for r in rows}
    assert len(keyed) == len(rows) == 216, (len(keyed), len(rows))
    table = {(k, "date") for k in DATES} | {(k, "location") for k in PLACE}
    parts = [table, set(SAME), set(HELD)]
    for i in range(3):
        for j in range(i + 1, 3):
            assert not parts[i] & parts[j], sorted(parts[i] & parts[j])
    decided = table | set(SAME) | set(HELD)
    if set(keyed) != decided:
        print("not decided:", sorted(set(keyed) - decided), "not a row:", sorted(decided - set(keyed)))
        return 1
    LOC = load_locations()
    new_ids = {n[0] for n in NEW}
    for nid, _n, _t, parent, _g, _a in NEW:
        assert parent in LOC or parent in new_ids, parent
    series = load_series()
    where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    applied, same, touched, skipped = [], [], set(), []

    for cid, (day, kind, was, said, why) in DATES.items():
        r = keyed[(cid, "date")]
        assert r["value"] == day, (cid, r["value"], day)
        assert abs(int(day[:4]) - int(cid.rsplit("-", 1)[1])) <= 1, cid
        sid, c = where[cid]
        have = str(c.get("date") or "")
        if kind == "fill" and have and have != day:
            skipped.append({"contest": cid, "fact": "date", "why": f"no longer blank: {have}"}); continue
        if kind == "correct" and have not in (was, day):
            skipped.append({"contest": cid, "fact": "date", "why": f"the record now has {have}, not {was}"}); continue
        line = (f"date {day} read from {said} {tail(r['run'])}" if kind == "fill"
                else f"date {day} (was {was}) read from {said} {tail(r['run'])}")
        before = json.dumps(c, sort_keys=True, ensure_ascii=False)
        put(c, "date", day)
        cleared = []
        for s in c.get("sites") or []:
            if s.get("date") == day:
                del s["date"]
                cleared.append(s.get("location") or s.get("name"))
        add_line(c, line)
        if json.dumps(c, sort_keys=True, ensure_ascii=False) != before:
            touched.add(sid)
            applied.append({"contest": cid, "fact": "date", "kind": kind, "value": day, "was": have or None,
                            "from": r["from"], "run": r["run"], "why": why, "line": line,
                            **({"site_dates_cleared": cleared} if cleared else {})})

    for cid, (ops, value, said, why) in PLACE.items():
        r = keyed[(cid, "location")]
        for op in ops:
            target = op[2] if op[0] == "set" else op[1]
            assert target is None or target in LOC or target in new_ids, (cid, op)
            if op[0] == "set":
                assert op[1] in LOC, (cid, op)
        sid, c = where[cid]
        trial = copy.deepcopy(c)
        try:
            changed = apply_ops(trial, ops)
        except Stale as e:
            skipped.append({"contest": cid, "fact": "location", "why": str(e)}); continue
        line = f"location {value} read from {said} {tail(r['run'])}"
        if changed:
            add_line(trial, line)
        if json.dumps(trial, sort_keys=True, ensure_ascii=False) != json.dumps(c, sort_keys=True, ensure_ascii=False):
            c.clear()
            c.update(trial)
            touched.add(sid)
            applied.append({"contest": cid, "fact": "location", "kind": "place", "value": r["value"], "operations": changed,
                            "from": r["from"], "run": r["run"], "why": why, "line": line})

    for (cid, fact), (check, why) in sorted(SAME.items()):
        r = keyed[(cid, fact)]
        lack = check_same(where[cid][1], check)
        if lack:
            skipped.append({"contest": cid, "fact": fact, "why": f"no change needed was decided, but {lack}"})
            continue
        same.append({"contest": cid, "fact": fact, "value": r["value"], "run": r["run"], "why": why})

    held = [{"contest": k[0], "fact": k[1], "value": keyed[k]["value"], "catalogue": keyed[k]["catalogue"],
             "from": keyed[k]["from"], "confidence": keyed[k]["confidence"], "run": keyed[k]["run"], "why": w,
             "ruling": rl} for k, (w, rl) in sorted(HELD.items())]
    new_nodes = [n for n in NEW if n[0] not in LOC]
    ops_n = {"add": 0, "set": 0, "online": 0}
    for x in applied:
        for o in x.get("operations") or []:
            ops_n[o.split()[0]] += 1
    dates = [x for x in applied if x["fact"] == "date"]
    places = [x for x in applied if x["fact"] == "location"]
    print(f"{len(keyed)} rows: {len(applied)} applied ({sum(x['kind'] == 'fill' for x in dates)} dates filled, "
          f"{sum(x['kind'] == 'correct' for x in dates)} corrected; {len(places)} contests placed: {ops_n['add']} sites "
          f"added, {ops_n['set']} set, {ops_n['online']} online); {len(same)} no change needed; {len(held)} held "
          f"({sum(h['ruling'] for h in held)} want a ruling); {len(new_nodes)} new nodes; {len(touched)} series files"
          + (f"; skipped {len(skipped)}: {skipped}" if skipped else ""))
    if not a.write:
        for x in applied:
            print(" ", x["contest"], x["fact"], "|",
                  x["value"] if x["fact"] == "date" else "; ".join(x["operations"]),
                  "|", f"was {x['was']}" if x.get("was") else "",
                  f"site dates cleared {x['site_dates_cleared']}" if x.get("site_dates_cleared") else "")
        for n in new_nodes:
            print("  new", n[0], "|", n[1])
        for h in held:
            if h["ruling"]:
                print("  ruling", h["contest"], h["fact"], "|", h["why"][:150])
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
    if applied or not OUT.exists():
        OUT.write_text(json.dumps({"runs": list(RUNS), "applied": applied, "same": same, "held": held,
                                   "skipped": skipped, "new_nodes": [n[0] for n in new_nodes]},
                                  indent=1, ensure_ascii=False) + "\n")
    print(f"written: {'locations.yaml, ' if new_text != text else ''}{len(touched)} series files"
          + (f", {OUT.relative_to(ROOT)}" if applied else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
