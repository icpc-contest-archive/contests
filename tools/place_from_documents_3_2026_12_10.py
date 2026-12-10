#!/usr/bin/env python3
"""Place the contests whose document names several places, or says the contest ran online (Fredrik, 2026-12-10:
"Please update the locations when we have proper data"; the facts place_from_documents_2026_12_10.py listed as
"several places or online", "several places", "several sites on record", "several cities", "the contest ran online"
and "no place resolved", read one by one against the documents we hold).

Each row below was read against the fact (data/describe/*/contest-facts.json, the newest reading, high confidence),
the contest's sites and the document's copy in ../archive. The operations:
  add     the document's place becomes a physical site (appended; nothing on record corresponds to it);
  set     the one physical site on record at `was` (city or country level; picked by its CMS name when the contest
          has several there) becomes the node the document names;
  setall  every physical site at `was` becomes the node (the CMS's division entries, all held at that place);
  online  an online site at the organiser the document names;
  oset    the online site on record at `was` (or with no location) is placed at the organiser;
  retype  the physical site on record at that node becomes an online site (the document says the contest ran
          online, organised from there).
Sites on record are never removed, administrative entries never touched. New institutions go under the city they
are in (new cities carry their GeoNames id). Each placed contest gets one provenance line naming the document; the
free-text `location` is filled only when empty. Not applied, in the report with the reason: places already on
record, and what a document does not settle. Idempotent.

Usage: python3 tools/place_from_documents_3_2026_12_10.py [--write]
"""
from __future__ import annotations

import argparse
import glob
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import Dumper, dump_series, load_locations, load_series  # noqa: E402

TOOL = "place_from_documents_3_2026_12_10.py"

NEW = [  # (id, name, type, parent, geonameid, aliases)
    ("ca-banff-fairmont-banff-springs", "Fairmont Banff Springs", "institution", "ca-banff", None,
     ["Fairmont Banff Springs Hotel", "Banff Springs Hotel"]),
    ("cn-kunming-kust", "Kunming University of Science and Technology", "institution", "cn-kunming", None, ["KUST", "昆明理工大学"]),
    ("hr-zagreb-university", "University of Zagreb", "institution", "hr-zagreb", None, ["Sveučilište u Zagrebu"]),
    ("hr-osijek", "Osijek", "city", "hr", 3193935, None),
    ("hr-osijek-university", "Josip Juraj Strossmayer University of Osijek", "institution", "hr-osijek", None,
     ["University of Osijek", "Sveučilište u Osijeku", "Sveučilište Josipa Jurja Strossmayera u Osijeku"]),
    ("hr-dubrovnik", "Dubrovnik", "city", "hr", 3201047, None),
    ("hr-dubrovnik-university", "University of Dubrovnik", "institution", "hr-dubrovnik", None, ["Sveučilište u Dubrovniku"]),
    ("hr-rijeka", "Rijeka", "city", "hr", 3191648, None),
    ("hr-rijeka-university", "University of Rijeka", "institution", "hr-rijeka", None, ["Sveučilište u Rijeci"]),
    ("hr-pula", "Pula", "city", "hr", 3192224, None),
    ("hr-pula-university", "Juraj Dobrila University of Pula", "institution", "hr-pula", None,
     ["University of Pula", "Sveučilište Jurja Dobrile u Puli", "Sveučilište u Puli"]),
    ("pk-karachi", "Karachi", "city", "pk", 1174872, None),
    ("pk-karachi-fast-nu", "FAST-NU Karachi", "institution", "pk-karachi", None, ["FAST-NUCES Karachi", "NU-FAST Karachi"]),
    ("pk-karachi-iba", "Institute of Business Administration, Karachi", "institution", "pk-karachi", None, ["IBA Karachi"]),
    ("pk-lahore-pucit", "Punjab University College of Information Technology", "institution", "pk-lahore", None,
     ["PUCIT", "PUCIT Lahore"]),
    ("ru-chita-zabgu", "Transbaikal State University", "institution", "ru-chita", None,
     ["Zabaikalsky State University", "Забайкальский государственный университет", "Transbaikal SU"]),
    ("ru-irkutsk-isu", "Irkutsk State University", "institution", "ru-irkutsk", None,
     ["Иркутский государственный университет", "Irkutsk SU"]),
    ("ru-izhevsk", "Izhevsk", "city", "ru", 554840, None),
    ("ru-izhevsk-istu", "Izhevsk State Technical University", "institution", "ru-izhevsk", None,
     ["Kalashnikov Izhevsk State Technical University", "Ижевский государственный технический университет", "Izhevsk STU"]),
    ("ru-norilsk-nsii", "Norilsk State Industrial Institute", "institution", "ru-norilsk", None,
     ["Норильский государственный индустриальный институт", "Norilsk SII"]),
    ("ru-ulan-ude-bsu", "Buryat State University", "institution", "ru-ulan-ude", None,
     ["Бурятский государственный университет", "Buryat SU"]),
    ("tr-istanbul", "Istanbul", "city", "tr", 745044, ["İstanbul"]),
    ("tr-istanbul-beykoz-kundura", "Beykoz Kundura", "institution", "tr-istanbul", None, None),
]
ALIASES = {"jp-tokyo-olympics-memorial-youth-center": ["National Olympic Memorial Youth Center"]}

WHY = ("several places or online", "several places", "several sites on record", "several cities", "the contest ran online",
       "no place resolved")
HR = {y: f"https://hsin.hr/studenti{y}/najava.php" for y in range(2015, 2021)}
ZG, OS, DU, RI, PU = (f"hr-{c}-university" for c in ("zagreb", "osijek", "dubrovnik", "rijeka", "pula"))
CZ = ["cz-prague-ctu", "cz-ostrava", "sk-bratislava"]
SEERC = "https://seerc.icpc.global/{}/report.htm"

# contest: (operations, why, document (None: the fact's own), free-text location when empty (None: the fact's value))
PLACE = {
    "amritapuri-2014": ([("add", "in-coimbatore-amrita-tamil-nadu-india")],
                        "two onsite sites, Amrita's Amritapuri campus (on record) and its Ettimadai campus, Coimbatore", None, None),
    "croatia-2015": ([("set", "hr-zagreb", ZG), ("add", OS), ("add", DU)],
                     "the announcement: held at the universities in Zagreb, Osijek and Dubrovnik; the CMS's one site, in Zagreb, is Zagreb's", HR[2015], None),
    "croatia-2016": ([("set", "hr", ZG), ("add", OS), ("add", DU), ("add", RI), ("add", PU)],
                     "the announcement: at the universities in Zagreb, Osijek, Dubrovnik, Rijeka and Pula; the CMS's one site, "
                     "at country level, becomes Zagreb's (the organisers HSIN and FER's X.fer are in Zagreb)", HR[2016], None),
    "croatia-2017": ([("set", "hr", ZG), ("add", OS), ("add", RI), ("add", PU)],
                     "the announcement: at the universities in Zagreb, Osijek, Rijeka and Pula; the CMS's one site, at country "
                     "level, becomes Zagreb's", HR[2017], None),
    "croatia-2018": ([("add", ZG), ("add", OS), ("add", RI), ("add", PU)],
                     "the announcement: at the universities in Zagreb, Osijek, Rijeka and Pula", HR[2018], None),
    "croatia-2019": ([("add", ZG), ("add", OS), ("add", RI), ("add", PU)],
                     "the announcement: at the universities in Zagreb, Osijek, Rijeka and Pula", HR[2019], None),
    "croatia-2020": ([("add", ZG), ("add", OS), ("add", RI), ("add", PU)],
                     "the announcement: at the universities in Zagreb, Osijek, Rijeka and Pula (the registration page does not "
                     "say online, as it does from 2021)", HR[2020], None),
    "ctuo-1997": ([("add", "cz-prague-ctu")], "held at CTU Prague, FEE, Department of Computer Science and Engineering", None, None),
    "ctuo-1998": ([("add", "cz-prague-ctu")], "held at CTU Prague, FEE, Department of Computer Science and Engineering", None, None),
    "ctuo-2002": ([("add", x) for x in CZ], "the contest at CTU in Prague ran in Prague, Ostrava and Bratislava; "
                  "no venue named in Ostrava and Bratislava", None, None),
    "ctuo-2003": ([("add", x) for x in CZ], "the contest at CTU in Prague ran in Prague, Ostrava and Bratislava; "
                  "no venue named in Ostrava and Bratislava", None, None),
    "ctuo-2004": ([("add", x) for x in CZ], "the contest at CTU in Prague ran in Prague, Ostrava and Bratislava; "
                  "no venue named in Ostrava and Bratislava", None, None),
    "ctuo-2005": ([("add", x) for x in ["cz-prague-ctu", "cz-ostrava", "cz-brno", "sk-bratislava"]],
                  "Prague part in the CTU FEE building (Karlovo náměstí); also Ostrava, Brno and Bratislava, no venue named", None, None),
    "ctuo-2006": ([("add", x) for x in ["cz-prague-ctu", "cz-ostrava", "cz-brno", "sk-bratislava"]],
                  "Prague part in the CTU FEE building (Karlovo náměstí); also Ostrava, Brno and Bratislava, no venue named", None, None),
    "east-siberia-2017": ([("add", "ru-krasnoyarsk-sfu"), ("add", "ru-irkutsk-isu")],
                          "two sites: Krasnoyarsk at SibFU's Institute of Space and Information Technologies, Irkutsk at Irkutsk "
                          "State University", None, None),
    "east-siberia-2018": ([("add", "ru-krasnoyarsk-sfu"), ("add", "ru-ulan-ude-bsu"), ("add", "ru-irkutsk-isu")],
                          "three sites: SibFU (ИКИТ СФУ), Buryat State University, Irkutsk State University", None, None),
    "east-siberia-2019": ([("add", x) for x in ["ru-krasnoyarsk-sfu", "ru-ulan-ude-bsu", "ru-irkutsk-isu", "ru-chita-zabgu",
                                                "ru-norilsk-nsii"]],
                          "five sites: SibFU, Buryat SU, Irkutsk SU, Transbaikal SU, Norilsk State Industrial Institute", None, None),
    "east-siberia-2020": ([("online", "ru-krasnoyarsk-sfu")],
                          "held remotely (season rules), organised by SibFU, whose Krasnoyarsk site was remote only; the other four "
                          "sites (Irkutsk, Ulan-Ude, Chita, Norilsk) could run on site at their directors' discretion, so they are "
                          "not placed", None, None),
    "jakarta-2012": ([("set", "id-jakarta", "id-jakarta-binus", "Asia Jakarta On-Site Regional Contest")],
                     "the report: the final round of 17 October was held at BINUS University (the CMS's 1 October site is the "
                     "national contest, left as it is)", None, None),
    "jakarta-2022": ([("add", "id-jakarta-binus")],
                     "the rundown: onsite contest at BINUS University's Anggrek Campus (the CMS's online entry is left)", None, None),
    "japan-2007": ([("set", "jp-tokyo", "jp-tokyo-olympics-memorial-youth-center", "The 2007 ACM Asia Programming Contest - Tokyo")],
                   "contest site: National Olympic Memorial Youth Center, hosted by the University of Tokyo", None, None),
    "japan-2009": ([("set", "jp-tokyo", "jp-tokyo-olympics-memorial-youth-center", "Final Round: The 2009 Tokyo Regional Contest")],
                   "site: National Olympics Memorial Youth Center, host Waseda University", None, None),
    "kunming-2020": ([("oset", "cn-kunming", "cn-kunming-kust")],
                     "the participation notes: a team online contest (团队线上赛), place KUST's Chenggong campus, hosted by KUST",
                     "https://ac.nowcoder.com/acm/contest/12548", None),
    "macau-2021": ([("set", "hk-hong-kong", "hk-hong-kong-cuhk"), ("set", "mo-macau", "mo-macau-university-of-macau"),
                    ("online", "mo-macau-university-of-macau")],
                   "venue: University of Macau (online); the schedule's sites: Macau (UM, room N1) and Hong Kong (CUHK)", None, None),
    "nerc-2024": ([("set", "kz", "kz-astana")], "the statements name St. Petersburg, Novosibirsk, Astana and Tbilisi; the "
                  "Kazakhstan site was in Astana", None, None),
    "pakistan-2024": ([("add", "pk-lahore-fast-nu"), ("add", "pk-karachi-fast-nu")],
                      "held simultaneously at GIK Institute (on record), FAST-NUCES Lahore and FAST-NUCES Karachi", None, None),
    "pakistan-2025": ([("add", "pk-karachi-iba"), ("add", "pk-lahore-pucit")],
                      "the event report's sites: GIK Institute, Topi (on record), IBA Karachi and PUCIT Lahore",
                      "https://giki.edu.pk/wp-content/uploads/2026/07/Event-Report_Regionals-2025.pdf", None),
    "poland-1998": ([("add", "pl-warsaw-university")], "held at the Institute of Informatics, University of Warsaw", None, None),
    "seerc-2021": ([("retype", "ro-bucharest-upb"), ("retype", "ua-vinnytsya-vntu")],
                   "the report: organised online by UPB and VNTU, the CMS's two sites", SEERC.format(2021), None),
    "seerc-2022": ([("retype", "ro-bucharest-upb"), ("retype", "ua-vinnytsya-vntu")],
                   "the report: organised online by UPB and VNTU, the two sites of its schedule", SEERC.format(2022), None),
    "seerc-2023": ([("retype", "ro-bucharest-upb"), ("retype", "ua-vinnytsya-vntu"), ("online", "ua-lviv-ivan-franko")],
                   "the report: organised online by UPB, VNTU and Ivan Franko Lviv National University (the Ukraine site)",
                   SEERC.format(2023), None),
    "south-africa-1999": ([("add", "za-pretoria-university"), ("add", "za-grahamstown-rhodes"), ("add", "za-cape-town-uct")],
                          "hosted by the University of Pretoria, additional locations at Rhodes University and UCT", None,
                          "University of Pretoria; Rhodes University; University of Cape Town"),
    "south-america-1998": ([("set", "br-sao-paulo", "br-sao-paulo-universidade-de-sao-paulo")],
                           "the University of São Paulo runs the São Paulo site, one of three with Antofagasta and Caracas (no venue "
                           "named there)", None, "Antofagasta, Chile; Caracas, Venezuela; Universidade de São Paulo, São Paulo, Brazil"),
    "sweden-1996": ([("add", "se-lund"), ("add", "se-lulea")], "held in parallel in Lund and Luleå (no venue named)", None, None),
    "sweden-1997": ([("add", "se-lund"), ("add", "se-lulea")], "held in parallel in Lund and Luleå (no venue named)", None, None),
    "sweden-1998": ([("add", "se-lulea"), ("add", "se-lund"), ("add", "se-umea")],
                    "held in parallel in Luleå, Lund and Umeå (no venue named)", None, None),
    "taiwan-ncpc-2012": ([("setall", "tw-kaohsiung", "tw-kaohsiung-nsysu"), ("add", "tw-taipei-ntnu")],
                         "run by NSYSU (south region) and NTNU (north region) at once, every group in both; the CMS's three group "
                         "entries in Kaohsiung are NSYSU's", None, None),
    "tehran-online-2022": ([("oset", None, "ir-tehran-sut")],
                           "the 19th Iran Internet Programming Contest, Tehran site, Sharif University of Technology",
                           "https://icpcarchive.github.io/Asia-West-Continent/Iran/Tehran-Online-Regional-Contest/"
                           "The-2023-ICPC-Asia-Tehran-Online-Regional-Contest/statements_fa.pdf", "Sharif University of Technology, Tehran"),
    "turkey-2026": ([("add", "tr-istanbul-beykoz-kundura")], "the final round of 11 October at Beykoz Kundura, Istanbul", None, None),
    "urals-2014": ([("set", "ru-yekaterinburg", "ru-yekaterinburg-ural"), ("add", "ru-izhevsk-istu")],
                   "organised by UrFU (Yekaterinburg) and Izhevsk State Technical University (Izhevsk), a site in each city", None, None),
    "wf-2008": ([("set", "ca-banff", "ca-banff-fairmont-banff-springs")],
                "held at the Fairmont Banff Springs Hotel, hosted by the University of Alberta", None, None),
}
HELD = {
    "angola-2020": "the problem set says Virtual and names no organiser; the record's one site is a physical CMS site at ISUTIC, "
                   "Luanda: whether it becomes an online site is a ruling",
    "bapc-2018": "already at UCLouvain, Louvain-la-Neuve (UMONS co-organised; the contest was at Louvain-la-Neuve)",
    "cerc-2001": "already at Warsaw University",
    "croatia-2021": "the registration page says held online, the announcement 'at the universities in Zagreb, Osijek, Rijeka and "
                    "Pula': whether teams sat at the universities is not settled",
    "croatia-2022": "the registration page says held online, the announcement 'at the universities in Zagreb, Osijek, Rijeka and "
                    "Pula': whether teams sat at the universities is not settled",
    "croatia-2023": "the registration page says held online, the announcement 'at the universities in Zagreb, Rijeka and Pula': "
                    "whether teams sat at the universities is not settled",
    "croatia-2024": "the registration page says held online, the announcement 'at the universities in Zagreb, Rijeka, Pula and "
                    "Osijek': whether teams sat at the universities is not settled",
    "croatia-2025": "the registration page says held online, the announcement 'at the universities in Zagreb, Rijeka and Osijek': "
                    "whether teams sat at the universities is not settled",
    "japan-2020": "held fully online (完全オンライン); the page names no organising institution, and the record's one site is a "
                  "physical CMS site 'Asia Yokohama OnSite' at Yokohama: whether it becomes an online site is a ruling",
    "kolkata-roorkee-2003": "both sites already on record (IIT Roorkee, Jadavpur University; IIT Kanpur as the administrative host)",
    "nerc-2020": "all four cities already on record; the statements name cities only",
    "nerc-2025": "all four cities already on record; the statements name cities only",
    "nordic-2002": "the page is the Swedish championship's and names its four Swedish sites only; the Nordic results list teams "
                   "from Norway and Denmark, whose sites no document names",
    "nordic-2003": "the page is the Swedish championship's and names its four Swedish sites only; the Nordic results list teams "
                   "from NTNU, UiB and Aarhus, whose sites no document names",
    "pacnw-2003": "all three sites already on record",
    "seusa-2006": "both sites already on record",
    "seusa-2009": "all three sites already on record",
    "seusa-2010": "all three sites already on record",
    "seusa-2020": "held online, each team member in their own space, no organising institution named; the record has four "
                  "physical CMS sites (FIU, College of Charleston, UWF, Kennesaw State): whether they become online sites is a ruling",
    "slovenia-2014": "Koper (the final's host) already on record, beside Ljubljana and Maribor, the universities of the earlier rounds",
    "slovenia-2015": "Maribor (the final's host) already on record, beside Ljubljana and Koper, the universities of the earlier rounds",
    "swerc-2020": "online, contestants at their own computers, organised by Institut Polytechnique de Paris (streaming set at "
                  "Télécom Paris); the record has eleven physical CMS university sites: retyping them and an online site at the "
                  "organiser is a ruling",
    "tap-2013": "all eight places already on record",
}


def clean(v):
    return re.sub(r"\s+", " ", v.replace('"', "")).strip()


def disp(v):
    return re.sub(r"\s+,", ",", re.sub(r"\s+", " ", re.sub(r"\([^()]*\)", "", v).replace('"', ""))).strip(" ,")


def put(c, key, value, after):
    """c[key] = value; a new key goes right after the first of `after` the entry has (in place)."""
    if key in c:
        c[key] = value
        return
    items = list(c.items())
    at = next((i + 1 for k in after for i, (kk, _) in enumerate(items) if kk == k), len(items))
    items.insert(at, (key, value))
    c.clear()
    c.update(items)


def apply(c, ops):
    """Apply the operations to contest c in place; the list of what changed."""
    if "sites" not in c:   # a new sites list goes after the free-text location, as elsewhere
        put(c, "sites", [], after=("location", "date"))
    sites = c["sites"]
    phys = lambda: [s for s in sites if not s.get("type")]  # noqa: E731
    onl = lambda: [s for s in sites if s.get("type") == "online"]  # noqa: E731
    done = []
    for op in ops:
        kind = op[0]
        if kind == "add":
            n = op[1]
            if n not in {s.get("location") for s in phys()}:
                sites.append({"location": n})
                done.append(f"add {n}")
        elif kind in ("set", "setall"):
            was, new = op[1], op[2]
            name = op[3] if len(op) > 3 else None
            hit = [s for s in phys() if s.get("location") == was and (name is None or s.get("name") == name)]
            if kind == "set":
                if not hit and new in {s.get("location") for s in phys()}:
                    continue
                assert len(hit) == 1, (c["id"], op, hit)
            for s in hit:
                s["location"] = new
                done.append(f"set {was} -> {new}" + (f" ({s['name']})" if s.get("name") else ""))
        elif kind == "online":
            n = op[1]
            if n not in {s.get("location") for s in onl()}:
                sites.append({"location": n, "type": "online"})
                done.append(f"online {n}")
        elif kind == "oset":
            was, new = op[1], op[2]
            if new in {s.get("location") for s in onl()}:
                continue
            hit = [s for s in onl() if s.get("location") == was]
            assert len(hit) == 1, (c["id"], op, hit)
            if was is None:   # keep the key order location, name, type
                rest = dict(hit[0])
                hit[0].clear()
                hit[0].update({"location": new, **rest})
            else:
                hit[0]["location"] = new
            done.append(f"online {was or '(no place)'} -> {new}")
        elif kind == "retype":
            n = op[1]
            hit = [s for s in phys() if s.get("location") == n]
            if not hit and n in {s.get("location") for s in onl()}:
                continue
            assert len(hit) == 1, (c["id"], op, hit)
            hit[0]["type"] = "online"
            done.append(f"retype {n} -> online")
        else:
            raise ValueError(op)
    if not sites:
        del c["sites"]
    return done


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    facts = {}
    for f in sorted(glob.glob(str(ROOT / "data" / "describe" / "*" / "contest-facts.json"))):
        run = Path(f).parent.name
        d = json.loads(Path(f).read_text())
        for r in (d if isinstance(d, list) else next(iter(d.values()))):
            if r.get("fact") == "location":
                facts[r["contest"]] = (run, r)
    assert not set(PLACE) & set(HELD)
    listed = json.loads((ROOT / "data" / "locations-from-documents-2026-12-10.json").read_text())["listed"]
    listed = {x["contest"] for x in listed if x["why"].startswith(WHY)}
    if listed != set(PLACE) | set(HELD):
        print("not in the table:", sorted(listed - set(PLACE) - set(HELD)), "not listed:", sorted(set(PLACE) | set(HELD) - listed))
    LOC = load_locations()
    new_ids = {n[0] for n in NEW}
    for nid, _, _, parent, _, _ in NEW:
        assert parent in LOC or parent in new_ids, parent
    for nid in ALIASES:
        assert nid in LOC, nid
    series = load_series()
    where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    done, touched = [], set()
    for cid, (ops, why, src, loc_text) in PLACE.items():
        run, r = facts[cid]
        assert r.get("confidence") == "high", cid
        for op in ops:
            target = op[2] if op[0] in ("set", "setall", "oset") else op[1]
            assert target in LOC or target in new_ids, (cid, op)
            if op[0] in ("set", "setall") or (op[0] == "oset" and op[1]):
                assert op[1] in LOC, (cid, op)
        sid, c = where[cid]
        before = json.dumps(c, sort_keys=True, ensure_ascii=False)
        changed = apply(c, ops)
        doc_url = src or r.get("from") or "a document we hold"
        day = re.search(r"\d{4}-\d{2}-\d{2}", run)
        line = (f"location {clean(r['value'])} read from {doc_url} "
                f"(description round {day.group(0) if day else run}; placed 2026-12-10)")
        loc_str = c.get("location") or ""
        if changed:
            if not loc_str:
                put(c, "location", loc_text or disp(r["value"]), after=("date", "name", "season"))
            if line not in (c.get("provenance") or []):
                c.setdefault("provenance", []).append(line)
        if json.dumps(c, sort_keys=True, ensure_ascii=False) == before:
            continue
        touched.add(sid)
        done.append({"contest": cid, "operations": changed, "why": why, "value": r["value"], "from": doc_url, "run": run,
                     "location": [loc_str, c["location"]] if not loc_str else None})
    new_nodes = [n for n in NEW if n[0] not in LOC]
    print(len(done), "placed;", len(HELD), "held;", f"{len(touched)} series files;", len(new_nodes), "new nodes")
    if not a.write:
        for x in done:
            print(" ", x["contest"], "|", "; ".join(x["operations"]), "|", x["location"] or "")
        for n in new_nodes:
            print("  new", n[0], "|", n[1])
        return 0
    p = ROOT / "locations.yaml"
    text = p.read_text()
    hdr = "".join(l for l in text.splitlines(True) if l.startswith("#"))
    doc = yaml.safe_load(text)
    L = doc["locations"]
    ids = {n["id"] for n in L}
    for nid, name, typ, parent, gid, aliases in NEW:   # tree order: before the first later sibling, else after the parent's subtree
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
    for nid, extra in ALIASES.items():
        n = next(n for n in L if n["id"] == nid)
        add = [x for x in extra if x not in (n.get("aliases") or [])]
        if add:
            n["aliases"] = (n.get("aliases") or []) + add
    new_text = hdr + yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100)
    if new_text != text:
        p.write_text(new_text)
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
    out = ROOT / "data" / "locations-from-documents-3-2026-12-10.json"
    held = [{"contest": k, "value": facts[k][1]["value"], "run": facts[k][0], "why": v} for k, v in HELD.items()]
    if done or not out.exists():
        out.write_text(json.dumps({"applied": done, "held": held, "new_nodes": [n[0] for n in new_nodes]},
                                  indent=1, ensure_ascii=False) + "\n")
    print(f"written: {'locations.yaml, ' if new_text != text else ''}{len(touched)} series files"
          + (f", {out.relative_to(ROOT)}" if done else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
