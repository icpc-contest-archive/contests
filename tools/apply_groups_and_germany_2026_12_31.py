#!/usr/bin/env python3
"""Two answers of Fredrik's, 2026-12-31.

1. "Yes": sites that are registration groups, not places, become `type: group`. They stay in the data and count for nothing: they are
   not listed as sites and are not wanted as venues (rulings of 2026-11-24 and 2026-12-12: groups are not locations). A group here is
   a label for a kind of team ("Unofficial site", "Střední školy", "Taiwan National Category A Contest") or for another contest or an
   earlier round that the CMS files under this one (campus and provincial contests, preliminaries).
   A contest never loses its place: nothing is marked if only groups would be left, or if the group is the only entry that names the
   city. NEERC's subregions of 1999 to 2007 are left as they are: "Northern Subregion" is all that puts those finals in Saint Petersburg.
2. The German contest: "I can't confirm ... extremely likely, I think we should make that assumption": each site is at the local
   university. Set for the cities with one candidate, 2010 to 2025, and the place is marked `unconfirmed`. Not for 2020 and 2021 (the
   pandemic years: teams may have competed from home), Berlin (three universities) and Kiel 2024 (two).
A second run changes nothing.
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_facts_run7_2026_12_11 import add_line  # noqa: E402
from apply_facts_run8_2026_12_12 import insert_nodes  # noqa: E402
from catalogue import Dumper, dump_series, load_series  # noqa: E402

DAY = "2026-12-31"
UNOFF = r"unofficial"
GROUPS = {  # series: (years or None, pattern the whole label must match)
    "ctuo": (None, r"Unofficial site|Střední školy"),
    **{s: (None, UNOFF) for s in ("oman", "palestine", "syria", "lebanon", "kuwait", "morocco", "egypt", "acpc")},
    "jordan": (None, r"unofficial|PSUT-LOCAL"),
    "tunisia": (None, r"unofficial|.* Without Qualification"),
    "bapc-prelims": (None, r"EAPC Spectators"),
    "taiwan": (None, r"Taiwan Nation(al|wide) .*|Asia- Taipei - Nationwide Preliminaries|National Programming Contest|National Taiwan University Campus Programming Contest"),
    "tehran": (None, r".*Internet Programming Contest|.*Prelimin.*|1st Iran High-School Programming Contest"),
    "ukraine": (None, r"The 20\d\d AUCPC High School Programming Contest"),
    "gran-premio-mexico": (None, r"Masters.*|Olimpiada Mexicana de Informatica|Universidades Tecnológicas y Politécnicas"),
    "swerc": (None, r"AdaByron Spanish National Contest"),
    "cerc": (None, r"Preliminary - .*"),
    "nena": ((2006,), r".* Preliminary \(.*\)"),
    "romania": (None, r".* Subregion Contest"),
    "bombay": (None, r"Asia - Bombay - Preliminaries"),
    "amritapuri": (None, r"Disqualified|Holding|Nonparticipant|Preliminary Site|South India Multi-Provincial Prog Contest|Univ of Amrita - All Amrita Programming Contest"),
    "dhaka": (None, r"Dhaka Preliminary|Asia-Dhaka- Nationwide Preliminaries|Asia Preliminary Dhaka Nationwide Internet Contest Site|Asia - Dhaka National Computer Programming Contest"
                    r"|Daffodil Pre-ACM .*|EWU Inter-university Programming Contest|NSU Computer Programming Contest 2007|ULABNCPC 2008"),
    "japan": (None, r"Asia - Japan Nationwide Preliminaries|(Preliminary Site: )?Japan Nationwide (Contest|Preliminary Site)"),
    "jakarta": ((2012,), r"All Contest"),
    "kanpur": (None, r"MultiProvincial : .*|The Overnite ACM-ICPC 2008 Multi Provincial Prog Contest|Western India Provincial 09 Contest"),
    "korea": (None, r"Soongsil University.*"),
    "kuala-lumpur": (None, r"Malaysia al-Khawarizmi National Programming Contest 2010|Philippines National Programming Contest"),
    "manila": (None, r"Asia Nationwide Manila Contest Site|Phillipines 2009 National Contest|Vietnam Nationwide Programming Contest"),
    "singapore": ((2007,), r"Indonesia National .*|Malaysia al-Khawarizmi .*|Philippine National .*"),
    "vietnam": ((2008,), r"Vietnam National University, HoChiMinh Contest"),
    "hefei": ((2008,), r"University Contest - Nanjing U Campus"),
    "xian": ((2006,), r".*Campus Programming Contest"),
    "harbin": ((2008,), r".*(CPC ?2008|Campus).*"),
}
# the Chinese regionals of 2005 to 2008 list the region's campus, provincial and invitational contests as sites; the regional's own site stays
CN = ("beijing", "changchun", "chengdu", "hangzhou", "nanjing", "shanghai")
CN_OWN = re.compile(r"(2008 )?Asia .*(On.?Site|Regional).*|2007 ACM Asia Programming Contest - Changchun|The Asia Chengdu Regional On-Site Contest", re.I)
CN_OTHER = re.compile(r".*(Campus|Provinc|Collegiate|CPC|University|Univ\.|Friendship|Internet|Invitational|Metropolitan|HeLongJiang).*", re.I)

NEW = [
    ("de-harburg-tuhh", "Hamburg University of Technology", "institution", "de-harburg", None, ["TUHH"]),
    ("de-hannover-leibniz", "Leibniz University Hannover", "institution", "de-hannover", None, None),
    ("de-kaiserslautern-rptu", "University of Kaiserslautern-Landau", "institution", "de-kaiserslautern", None, ["RPTU", "Technische Universität Kaiserslautern"]),
    ("de-oldenburg-university", "University of Oldenburg", "institution", "de-oldenburg", None, None),
    ("de-osnabruck-university", "Osnabrück University", "institution", "de-osnabruck", None, None),
    ("de-paderborn-university", "Paderborn University", "institution", "de-paderborn", None, None),
    ("de-rostock-university", "University of Rostock", "institution", "de-rostock", None, None),
    ("de-schweinfurt-thws", "Technical University of Applied Sciences Würzburg-Schweinfurt", "institution", "de-schweinfurt", None, ["THWS"]),
    ("de-trier-university", "Trier University", "institution", "de-trier", None, None),
    ("de-wurzburg-jmu", "University of Würzburg", "institution", "de-wurzburg", None, None),
]
DE = {n[3]: n[0] for n in NEW} | {
    "de-aachen": "de-aachen-rwth", "de-bochum": "de-bochum-rub", "de-bonn": "de-bonn-university", "de-dortmund": "de-dortmund-tu",
    "de-dusseldorf": "de-dusseldorf-hhu", "de-erlangen": "de-erlangen-fau", "de-gottingen": "de-gottingen-university",
    "de-halle": "de-halle-martin-luther-wittenberg", "de-karlsruhe": "de-karlsruhe-kit", "de-lubeck": "de-lubeck-university",
    "de-passau": "de-passau-university", "de-potsdam": "de-potsdam-hpi", "de-saarbrucken": "de-saarbrucken-saarland", "de-ulm": "de-ulm-uni",
}
PRECISION = {"country": 1, "region": 1, "city": 2, "institution": 3}
KIEL = {2023: "de-kiel-christian-albrechts-zu", 2025: "de-kiel-haw"}  # the only university from Kiel in that year's team list


def is_group(sid: str, year: int, name: str) -> bool:
    if sid in CN:
        return 2005 <= year <= 2008 and not CN_OWN.fullmatch(name) and bool(CN_OTHER.fullmatch(name)) \
            or bool(re.fullmatch(r"Asia (Preliminary Internet ChengDu Site|(Changchun|ChengDu) First Round On-Line Internet Contest)", name))
    if sid not in GROUPS:
        return False
    years, pat = GROUPS[sid]
    return (years is None or year in years) and bool(re.fullmatch(pat, name, re.I))


def main() -> int:
    series = load_series()
    p = ROOT / "locations.yaml"
    text = p.read_text()
    doc = yaml.safe_load(text)
    if insert_nodes(doc["locations"], NEW):
        hdr = "".join(x for x in text.splitlines(True) if x.startswith("#"))
        p.write_text(hdr + yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100))
    node = {n["id"]: n for n in doc["locations"]}
    touched, marked, contests, kept = set(), 0, 0, []
    for sid, d in series.items():
        for c in d["contests"]:
            year = int(re.search(r"(\d{4})", c["id"]).group(1)) if re.search(r"\d{4}", c["id"]) else 0
            sites = c.get("sites") or []
            g = [s for s in sites if s.get("type") != "group" and s.get("name") and is_group(sid, year, s["name"])
                 and s.get("type") != "online"]
            if not g:
                continue
            if not [s for s in sites if s not in g and s.get("type") != "group" and (s.get("location") or s.get("type") == "online")]:
                kept.append((c["id"], [s["name"] for s in g]))
                continue
            rest = [s for s in sites if s not in g and s.get("type") != "group" and s.get("location")]
            fine = max((PRECISION[node[s["location"]]["type"]] for s in rest if not s.get("type")), default=0)
            stay = [s for s in g if s.get("location") and PRECISION[node[s["location"]]["type"]] > fine and rest and fine < 2]
            if sid == "acpc" and not any(s["location"].startswith("eg-") for s in rest):
                stay = g
            if stay:
                kept.append((c["id"], [s["name"] for s in stay]))
            g = [s for s in g if s not in stay]
            if not g:
                continue
            for s in g:
                s["type"] = "group"
            add_line(c, "registration groups, not places, marked `type: group`: " + "; ".join(s["name"] for s in g) + f" (Fredrik, {DAY})")
            touched.add(sid)
            marked += len(g)
            contests += 1
    placed = years = 0
    for c in series["germany"]["contests"]:
        y = int(c["id"][-4:])
        if not 2010 <= y <= 2025 or y in (2020, 2021):
            continue
        hit = []
        for s in c.get("sites") or []:
            to = KIEL.get(y) if s.get("location") == "de-kiel" else DE.get(s.get("location"))
            if to and not s.get("type"):
                s["location"] = to
                hit.append(node[to]["name"])
        if hit:
            c["unconfirmed"] = sorted({*(c.get("unconfirmed") or []), "place"})
            add_line(c, "venues assumed, not read: each site taken to be at the local university (Fredrik, "
                        f"{DAY}: \"extremely likely, I think we should make that assumption\"): {', '.join(hit)}")
            touched.add("germany")
            placed += len(hit)
            years += 1
    for sid in sorted(touched):
        dump_series(sid, series[sid], Path(__file__).name)
    print(f"{marked} groups in {contests} contests; {placed} German sites in {years} contests; {len(touched)} series")
    print("left, only groups would remain:", kept)
    return 0


if __name__ == "__main__":
    sys.exit(main())
