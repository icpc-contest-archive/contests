#!/usr/bin/env python3
"""hungary-2005 from its sg.hu press article (Wayback snapshot of 2006-07-14, captured 2026-12-12).
SG.hu, 2 November 2005, "Lezajlott az ACM programozóverseny előválogatója" (the ACM programming contest's
preliminary has taken place): the national round ran on 29 October 2005, in parallel at the University of
Szeged, the University of Debrecen, Eszterházy Károly College, ELTE and BME; 37 teams (7 at BME); problems by
Dániel Marx (BME) and Gyula Horváth (SZTE), chief organiser Balázs Benedek; won by an ELTE team ahead of a BME
team and another ELTE team; the best three teams of each university go on to CERC at BME from 18 November.
The date was 15 October 2005, from the CMS record of cerc-2005's site "Preliminary - Hungary"; the article,
written four days after the contest, names 29 October. Idempotent. Usage: python3 tools/apply_hungary_2005_article_2026_12_12.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "apply_hungary_2005_article_2026_12_12.py"
doc = cat.load_series()["hungary"]
c = next(c for c in doc["contests"] if c["id"] == "hungary-2005")
s = cat.find_source(c, "http://www.sg.hu/cikkek/40507")
s["note"] = s["note"].replace("; not read yet", "; checked 2026-12-12: SG.hu, 2 November 2005, “Lezajlott az ACM "
    "programozóverseny előválogatója” (the ACM programming contest's preliminary has taken place): the national round on "
    "29 October 2005 at SZTE, the University of Debrecen, Eszterházy Károly College, ELTE and BME, 37 teams, won by an ELTE team")
c["date"] = "2005-10-29"
c["location"] = ("University of Szeged; University of Debrecen; Eszterházy Károly College; Eötvös Loránd University; "
                 "Budapest University of Technology and Economics")
c["sites"] = [{"name": "University of Szeged (SZTE)"}, {"name": "University of Debrecen"},
              {"name": "Eszterházy Károly College (EKF)"}, {"name": "Eötvös Loránd University (ELTE)"},
              {"location": "hu-budapest-bme", "name": "Budapest University of Technology and Economics (BME)"}]
prov = c["provenance"]
old = next((i for i, p in enumerate(prov) if p.startswith("date:")), None)
new = ("date and sites: the SG.hu article of 2 November 2005 (http://www.sg.hu/cikkek/40507): 29 October 2005, at SZTE, "
       "the University of Debrecen, Eszterházy Károly College, ELTE and BME, 37 teams; the CMS record of cerc-2005's site "
       "\"Preliminary - Hungary\" (record 1235) has 15 October 2005, the date given until 2026-12-12")
if old is None:
    prov.append(new)
else:
    prov[old] = new
cat.dump_series("hungary", doc, TOOL)
print("hungary-2005:", c["date"], len(c["sites"]), "sites")
