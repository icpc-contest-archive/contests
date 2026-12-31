#!/usr/bin/env python3
"""Venues of contests with several sites (Fredrik, 2026-12-31: "Yes" to going on with them).

Two kinds of evidence, both of that very edition: the site's own label names the university or company (LABELS; a label
that says only that is dropped, one that says more is kept), or a page in the held copy of the contest's website says which
institution had the city (PAGES). Nothing is carried over from one year to the next. Also repaired: sites the label had been
geocoded wrongly for (George Washington University in Washington state, Griffith University's Brisbane site in Griffith NSW,
Launceston on the Hobart campus, Boa Vista in Estácio).
Left out, listed in reports/names-and-venues-2026-12-31.md in the project: registration groups, cities with two hosts, city-only labels.
A second run changes nothing.
"""
import copy
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_facts_run7_2026_12_11 import add_line  # noqa: E402
from apply_facts_run8_2026_12_12 import insert_nodes  # noqa: E402
from catalogue import Dumper, dump_series, load_series  # noqa: E402

DAY = "2026-12-31"


def inst(city: str, slug: str, name: str, *aliases: str) -> tuple:
    return (f"{city}-{slug}", name, "institution", city, None, list(aliases) or None)


NEW = [
    ("us-lawrence", "Lawrence", "city", "us-ks", 4274277, None),
    ("hu-debrecen", "Debrecen", "city", "hu", 721472, None), ("hu-szeged", "Szeged", "city", "hu", 715429, None),
    ("hu-eger", "Eger", "city", "hu", 721239, None),
    inst("us-lawrence", "kansas", "University of Kansas"),
    inst("us-minneapolis", "minnesota", "University of Minnesota Twin Cities"),
    inst("us-platteville", "wisconsin", "University of Wisconsin-Platteville"),
    inst("us-menomonie", "wisconsin-stout", "University of Wisconsin-Stout"),
    inst("us-verona", "epic", "Epic Systems"), inst("us-olathe", "garmin", "Garmin"),
    inst("us-lenexa", "perceptive-software", "Perceptive Software"), inst("us-shawnee", "perceptive-software", "Perceptive Software"),
    inst("us-martin", "ut-martin", "University of Tennessee at Martin"),
    inst("us-arkadelphia", "obu", "Ouachita Baptist University"),
    inst("us-bellingham", "logos", "Logos Software"), inst("gb-london", "recraft-ai", "Recraft AI"),
    inst("be-namur", "unamur", "University of Namur", "UNamur"),
    inst("br-campinas", "metrocamp", "Metrocamp"), inst("br-campo-grande", "unaes", "UNAES"),
    inst("br-caxias-do-sul", "ftec", "FTEC - Faculdade de Tecnologia TecBrasil"), inst("br-florianopolis", "unisul", "UNISUL"),
    inst("br-jaboatao-dos-guararapes", "faculdades-guararapes", "Faculdades Guararapes"),
    inst("br-sao-paulo", "uninove", "Universidade Nove de Julho", "UNINOVE"),
    inst("br-ariquemes", "faar", "Faculdades Associadas de Ariquemes", "FAAr"),
    inst("hu-debrecen", "university", "University of Debrecen"), inst("hu-szeged", "university", "University of Szeged", "SZTE"),
    inst("hu-eger", "ekf", "Eszterházy Károly College", "EKF"),
    inst("ro-iasi", "uaic", "Alexandru Ioan Cuza University of Iași", "UAIC"),
    inst("ve-maracaibo", "luz", "Universidad del Zulia", "LUZ"), inst("ni-managua", "uca", "Universidad Centroamericana", "UCA"),
    inst("ar-bahia-blanca", "uns", "Universidad Nacional del Sur", "UNS"),
    inst("ar-chilecito", "undec", "Universidad Nacional de Chilecito", "UNdeC"),
    inst("ar-cordoba", "unc", "Universidad Nacional de Córdoba", "UNC"),
    inst("ar-la-plata", "unlp", "Universidad Nacional de La Plata", "UNLP"),
    inst("ar-neuquen", "uncoma", "Universidad Nacional del Comahue", "UNComa"),
    inst("ar-resistencia", "utn", "Universidad Tecnológica Nacional, Facultad Regional Resistencia"),
    inst("ar-rosario", "unr", "Universidad Nacional de Rosario", "UNR"),
    inst("ar-rosario", "utn", "Universidad Tecnológica Nacional, Facultad Regional Rosario"),
    inst("ar-san-miguel-de-tucuman", "unt", "Universidad Nacional de Tucumán", "UNT"),
    inst("ar-san-salvador-de-jujuy", "unju", "Universidad Nacional de Jujuy", "UNJu"),
    inst("ar-la-rioja", "unlar", "Universidad Nacional de La Rioja", "UNLaR"),
    inst("ar-rio-turbio", "unpa", "Universidad Nacional de la Patagonia Austral", "UNPA"),
    inst("ar-campana", "utn", "Universidad Tecnológica Nacional, Facultad Regional Delta"),
    inst("ar-salta", "unsa", "Universidad Nacional de Salta", "UNSa"),
    inst("co-bogota", "poligran", "Politécnico Grancolombiano"), inst("co-cali", "javeriana", "Pontificia Universidad Javeriana Cali"),
    inst("co-medellin", "udem", "Universidad de Medellín"),
    inst("au-perth", "murdoch", "Murdoch University"), inst("au-launceston", "utas", "University of Tasmania"),
    inst("ru-saint-petersburg", "anichkov-palace", "Anichkov Palace"),
    inst("ru-saint-petersburg", "history-park", "History Park \"Russia - My History\""),
    inst("ru-saint-petersburg", "mts-live-hall", "MTS Live Hall", "Tinkoff Arena", "M1 Arena"),
    inst("ru-saint-petersburg", "daa-expo", "DAA Expo"),
    inst("ru-novosibirsk", "nsu", "Novosibirsk State University"),
    inst("ge-tbilisi", "seu", "Georgian National University SEU"), inst("ge-tbilisi", "alte", "Alte University"),
    inst("ge-tbilisi", "skillwill", "SKILLWILL Swiss College"),
    inst("jp-aizu-wakamatsu", "aizu", "University of Aizu"),
    inst("de-aachen", "rwth", "RWTH Aachen University"), inst("de-bochum", "rub", "Ruhr University Bochum"),
    inst("de-dortmund", "tu", "TU Dortmund University"), inst("de-dusseldorf", "hhu", "Heinrich Heine University Düsseldorf"),
    inst("de-gottingen", "university", "University of Göttingen"), inst("de-kiel", "haw", "Kiel University of Applied Sciences"),
    inst("de-koln", "university", "University of Cologne"), inst("de-passau", "university", "University of Passau"),
    inst("de-potsdam", "hpi", "Hasso Plattner Institute", "HPI"),
]
# three nodes were called only "University of Wisconsin"
NAMES = {"us-eau-claire-wisconsin": "University of Wisconsin-Eau Claire", "us-la-crosse-wisconsin": "University of Wisconsin-La Crosse",
         "us-kenosha-wisconsin": "University of Wisconsin-Parkside"}

# (series, start of the label, location before, venue, keep the label)
LABELS = [
    ("ncna", "U. Manitoba", "ca-winnipeg", "ca-winnipeg-manitoba", 0), ("ncna", "Lakehead U", "ca-thunder-bay", "ca-thunder-bay-lakehead", 0),
    ("ncna", "U. Northern Iowa", "us-cedar-falls", "us-cedar-falls-uni", 0),
    ("ncna", "U. Minnesota", "us-duluth", "us-duluth-minnesota", 0), ("ncna", "U. Minnesota", "us-morris", "us-morris-minnesota", 0),
    ("ncna", "U", "us-eau-claire", "us-eau-claire-wisconsin", 0), ("ncna", "U", "us-kenosha", "us-kenosha-wisconsin", 0),
    ("ncna", "U", "us-la-crosse", "us-la-crosse-wisconsin", 0), ("ncna", "U", "us-oshkosh", "us-oshkosh-wisconsin", 0),
    ("ncna", "U", "us-platteville", "us-platteville-wisconsin", 0), ("ncna", "U", "us-menomonie", "us-menomonie-wisconsin-stout", 0),
    ("ncna", "U. Wisconsin - Stout", "us-wi", "us-menomonie-wisconsin-stout", 0), ("ncna", "U", "us-minneapolis", "us-minneapolis-minnesota", 0),
    ("ncna", "U. Nebraska", "us-lincoln", "us-lincoln-unl", 0), ("ncna", "U", "us-vermillion", "us-vermillion-south-dakota", 0),
    ("ncna", "University of Kansas, Lawrence", "us-ks", "us-lawrence-kansas", 0),
    ("ncna", "Perceptive Software", "us-lenexa", "us-lenexa-perceptive-software", 0),
    ("ncna", "Perceptive Software", "us-shawnee", "us-shawnee-perceptive-software", 0),
    ("ncna", "Garmin", "us-olathe", "us-olathe-garmin", 0), ("ncna", "Epic Systems", "us-verona", "us-verona-epic", 0),
    ("ncna", "Macalester", "us-saint-paul", "us-saint-paul-macalester", 0), ("ncna", "Briar Cliff U", "us-sioux-city", "us-sioux-city-briar-cliff", 0),
    ("mcpc", "Tennessee Martin Div", "us-martin", "us-martin-ut-martin", 1), ("mcpc", "Tennessee Martin", "us-martin", "us-martin-ut-martin", 0),
    ("mcpc", "Southwest Missouri State", "us-springfield", "us-springfield-smsu", 0),
    ("mcpc", "Ouachita Baptist", "us-arkadelphia", "us-arkadelphia-obu", 0),
    ("mausa", "George Washington University", "us-wa", "us-washington-gwu", 0), ("scusa", "Baylor", "us-waco", "us-waco-baylor", 0),
    ("nena", "St. Francis Xavier", "ca-antigonish", "ca-antigonish-stfx", 0), ("nena", "McGill", "ca-montreal", "ca-montreal-mcgill", 0),
    ("pacnw", "Puget Sound - Logos Software", "us-bellingham", "us-bellingham-logos", 1),
    ("ukiepc", "Recraft AI", "gb-london", "gb-london-recraft-ai", 0),
    ("australia", "Sydney-UniSyd", "au", "au-sydney-university", 0),
    ("south-pacific-division", "Brisbane", "au-griffith", "au-brisbane-griffith", 1),
    ("bapc-prelims", "UNamur", "be-namur", "be-namur-unamur", 0), ("bapc-prelims", "Rijksuniversiteit Groningen", "nl-groningen", "nl-groningen-rug", 0),
    ("bapc-prelims", "Universiteit van Amsterdam", "nl-amsterdam", "nl-amsterdam-university", 0),
    ("bapc", "Rijksuniversiteit Groningen", "nl-groningen", "nl-groningen-rug", 0), ("swerc", "U de Valladolid", "es-valladolid", "es-valladolid-universidad", 0),
    ("brazil", "Metrocamp", "br-campinas", "br-campinas-metrocamp", 0), ("brazil", "Unaes", "br-campo-grande", "br-campo-grande-unaes", 0),
    ("brazil", "Faculdades", "br-caraguatatuba", "br-caraguatatuba-unimodulo", 0), ("brazil", "Unioeste", "br-cascavel", "br-cascavel-unioeste", 0),
    ("brazil-first-phase", "Unioeste", "br-cascavel", "br-cascavel-unioeste", 0), ("brazil", "FTecBrasil", "br-caxias-do-sul", "br-caxias-do-sul-ftec", 0),
    ("brazil", "Unisul", "br-florianopolis", "br-florianopolis-unisul", 0),
    ("brazil", "Faculdades Guararapes", "br-jaboatao-dos-guararapes", "br-jaboatao-dos-guararapes-faculdades-guararapes", 0),
    ("brazil", "Universo", "br-juiz-de-fora", "br-juiz-de-fora-salgado-oliveira", 0), ("brazil", "Unime", "br-lauro-de-freitas", "br-lauro-de-freitas-unime", 0),
    ("brazil", "Faculdades Seama", "br-macapa", "br-macapa-seama", 0), ("brazil", "Faculdades COC", "br-ribeirao-preto", "br-ribeirao-preto-coc", 1),
    ("brazil", "Mackenzie", "br-sao-paulo", "br-sao-paulo-mackenzie", 0), ("brazil", "Uninove", "br-sao-paulo", "br-sao-paulo-uninove", 0),
    ("brazil-first-phase", "Uninove", "br-sao-paulo", "br-sao-paulo-uninove", 0), ("brazil", "Unitau", "br-taubate", "br-taubate-universidade", 0),
    ("brazil", "FAAr", "br-ariquemes", "br-ariquemes-faar", 0), ("south-america", "UFMS", "br", "br-campo-grande-ufms", 0),
    ("brazil-first-phase", "RR - Boa Vista", "br-estacio", "br-boa-vista", 1),
    ("hungary", "University of Szeged", None, "hu-szeged-university", 0), ("hungary", "University of Debrecen", None, "hu-debrecen-university", 0),
    ("hungary", "Eszterházy", None, "hu-eger-ekf", 0), ("hungary", "Eötvös", None, "hu-budapest-elte", 0),
    ("romania", "Alexandru Ioan Cuza", "ro-iasi", "ro-iasi-uaic", 1), ("south-america", "Venezuela: Universidad del Zulia", "ve", "ve-maracaibo-luz", 0),
    ("egypt", "Cairo U", "eg", "eg-cairo-university", 1), ("lebanon", "AUST", "lb", "lb-beirut-aust", 0),
    ("kuwait", "arabou", "kw", "kw-ardiya-aou", 0), ("jordan", "PSUT-LOCAL", "jo", "jo-amman-psut", 1),
    ("hong-kong-chapter", "Cyberport", "hk-hong-kong", "hk-hong-kong-cyberport", 0),
    ("vietnam-national", "Site 5 - Hanoi University of Industry", "vn", "vn-hanoi-haui", 1),
    ("vietnam-national", "Site 6 - Hanoi University of Industry", "vn", "vn-hanoi-haui", 1),
    ("central-america", "ITESO", "mx", "mx-guadalajara-iteso-jesuita", 0), ("gran-premio-mexico", "ITESO", "mx", "mx-guadalajara-iteso-jesuita", 1),
    ("gran-premio-mexico", "Benemerita", "mx", "mx-puebla-benemerita", 0), ("gran-premio-mexico", "Instituto Tecnológico Superio de Calkiní", "mx", "mx-calkini-superior", 0),
    ("gran-premio-mexico", "InstitutoTecnológico Superior Zacatecas Norte", "mx", "mx-rio-grande-superior-zacatecas-norte", 0),
    ("gran-premio-mexico", "Universidad Autónoma de Yucatán", "mx", "mx-merida-uady", 1),
    ("gran-premio-mexico", "Universidad Nacional Autónoma de México - Centro de Nano", "mx", "mx-ensenada-centro-nanociencias-nanotecnologia-unam", 0),
    ("gran-premio-mexico", "Universidad Nacional Autónoma de México - Facultad de Ciencias", "mx", "mx-mexico-city-unam-ciencias", 0),
    ("gran-premio-mexico", "Universidad Nacional Autónoma de México - Facultad de Ingeniería", "mx", "mx-mexico-city-unam-ingenieria", 0),
    ("gran-premio-mexico", "Universidad Nacional Autónoma de México - Instituto", "mx", "mx-mexico-city-unam", 1),
    ("gran-premio-mexico", "UNAM Instituto", "mx", "mx-mexico-city-unam", 1), ("gran-premio-mexico", "Instituto de Investigaciones", "mx", "mx-mexico-city-unam", 1),
    ("gran-premio-mexico", "Universidad Centroamericana UCA", "ni", "ni-managua-uca", 0),
]

UNS, UBA, UNDEC, UNC, UNLP, UNCO, UTN, UNR, UNT, UNJU, UNLAR = (
    "ar-bahia-blanca-uns", "ar-buenos-aires-uba", "ar-chilecito-undec", "ar-cordoba-unc", "ar-la-plata-unlp", "ar-neuquen-uncoma",
    "ar-resistencia-utn", "ar-rosario-unr", "ar-san-miguel-de-tucuman-unt", "ar-san-salvador-de-jujuy-unju", "ar-la-rioja-unlar")
SEDES = "the site list 'Sedes: Bahía Blanca (UNS), Buenos Aires (UBA), …'"
SP = ["au-adelaide-flinders", "nz-auckland-aut", "au-brisbane-qut", "au-canberra-anu", "nz-dunedin-otago", "au-melbourne-rmit",
      "au-perth-murdoch", "au-sydney-university", "au-launceston-utas"]
SPW = "'hosted by Flinders University, Adelaide. AUT, Auckland. QUIT, Brisbane. The ANU, Canberra. …'"
UWA = "the 2007 site report: 'For the fourth year running, The University of Western Australia hosted the Perth site'"
AUT = "'teams competing at the Auckland University of Technology this year'"
ANICH = "'All events will take place at Anichkov Palace complex'"
ITMO = "the schedule: 'All events will take place at' ITMO University"
LEVELS = "the schedule of the finals, city by city: 'all events will take place at …'"
COL = "the list of cities: 'BOGOTÁ: Universidad Politécnico Grancolombiano BUCARAMANGA: Universidad Pontificia Bolivariana …'"
PAGES = {
    "tap-2013": ([UNS, UBA, UNC, UNLP, UNCO, "ar-rio-turbio-unpa", "ar-santa-fe-unl"], SEDES),
    "tap-2015": ([UNS, UBA, UNDEC, UNC, UNLP, UNCO, UTN, UNR], SEDES),
    "tap-2016": ([UNS, UBA, UNDEC, UNC, UNLP, UNCO, UTN, UNR, UNT], SEDES),
    "tap-2017": ([UNS, UBA, UNDEC, UNC, UNLP, UNCO, UTN, UNR, UNT], SEDES),
    "tap-2018": ([UNS, UBA, UNDEC, UNC, UNJU, UNLP, UNCO, UNR, UNT], SEDES),
    "tap-2019": ([UNS, UBA, UNDEC, UNC, UNJU, UNLP, UNLAR, UNR, UNT], SEDES),
    "tap-2026": (["ar-campana-utn", UNDEC, UNC, UNJU, UNLP, UTN, "ar-rosario-utn", "ar-salta-unsa", UNT],
                 "the site list 'Campana – Universidad Tecnológica Nacional, Chilecito – Universidad Nacional de Chilecito, …'"),
    "colombia-maraton-2011": (["co-bogota-andes"], "'Bogotá, quien tendrá como sede el campus de la Universidad de Los Andes'"),
    "colombia-maraton-2012": (["co-bogota-andes"], "'La sede de Bogotá compite en Uniandes'"),
    "colombia-maraton-2024": (["co-bogota-poligran", "co-bucaramanga-upb", "co-cali-javeriana", "co-medellin-eafit", "co-manizales-uam", "co-barranquilla-norte"], COL),
    "colombia-maraton-2025": (["co-bogota-poligran", "co-bucaramanga-upb", "co-cali-javeriana", "co-medellin-udem", "co-manizales-uam", "co-barranquilla-norte"], COL),
    "south-pacific-2000": (SP, SPW), "south-pacific-2001": (SP, SPW),
    "south-pacific-2002": (["nz-auckland-aut"], AUT), "south-pacific-2003": (["nz-auckland-aut"], AUT),
    "south-pacific-2004": (["au-perth-uwa"], UWA),
    "south-pacific-2005": (["au-perth-uwa", "au-brisbane-qut"], f"the site report 'QUT hosted 14 teams', and for Perth {UWA}"),
    "south-pacific-2006": (["au-perth-uwa", "au-brisbane-qut", "nz-auckland-aut"], f"the site reports 'QUT hosted 10 teams' and 'on behalf of the hosts, AUT University', and for Perth {UWA}"),
    "south-pacific-2007": (["au-perth-uwa", "nz-auckland-aut"], f"the site report 'the hosts, AUT University', and for Perth {UWA}"),
    **{f"neerc-{y}": (["ru-saint-petersburg-anichkov-palace"], ANICH) for y in (2008, 2009, 2010)},
    **{f"neerc-{y}": (["ru-saint-petersburg-itmo"], ITMO) for y in range(2011, 2017)},
    "nerc-2018": (["ru-saint-petersburg-itmo"], ITMO),
    "nerc-2019": (["ru-saint-petersburg-history-park"], "'All events will take place at History Park \"Russia - My History\"'"),
    "nerc-2020": (["ru-saint-petersburg-history-park"], "'All events will take place at History Park \"Russia - My History\"' (3-4 April 2021)"),
    "nerc-2021": (["ru-saint-petersburg-mts-live-hall", "kz-almaty-kbtu", "am-yerevan-ysu"], f"{LEVELS} (12-13 April 2022; the page is held with moscow-2021; the hall was then called Tinkoff Arena)"),
    "nerc-2022": (["ru-saint-petersburg-mts-live-hall"], "the schedule: 'all events will take place at M1 Arena (M1), Primorsky pr, 80' (the page is held with north-russia-2022)"),
    "nerc-2023": (["ru-saint-petersburg-mts-live-hall", "ru-novosibirsk-nsu", "kz-astana-it-university", "ge-kutaisi-atsu"], LEVELS),
    "nerc-2024": (["ru-saint-petersburg-mts-live-hall", "ru-novosibirsk-nsu", "kz-astana-it-university", "ge-tbilisi-seu"], f"{LEVELS} (Saint Petersburg by its address, Primorsky pr, 80)"),
    "nerc-2025": (["ru-novosibirsk-nsu", "ge-tbilisi-alte"], LEVELS),
    "nerc-2026": (["ru-saint-petersburg-daa-expo", "ru-novosibirsk-nsu", "kz-almaty-kaznu", "ge-tbilisi-skillwill"], f"{LEVELS} (the page is held with armenia-2026 and others)"),
    "georgia-2006": (["ge-tbilisi-tsu"], "NERC's page of the subregion: 'Host university: I.Javakhishvili Tbilisi State University'"),
    "georgia-2007": (["ge-tbilisi-sokhumi", "ge-batumi-bsu"], "NERC's page of the subregion: 'Host universities: Sokhumi University, Shota Rustaveli Batumi State University'"),
    "kazakhstan-2024": (["kz-almaty-kaznu"], "NERC's page of the subregion: 'Host university: Kazakhstan National University'"),
    "east-siberia-2022": (["ru-krasnoyarsk-sfu"], "NERC's page of the subregion: 'Host university: Siberian Federal University'"),
    **{f"moscow-{y}": (["ru-dolgoprudnyy-mipt"], "NERC's page of the subregion names the Moscow Institute of Physics and Technology as one of the hosts") for y in (2015, 2016)},
    "bapc-prelims-2007": (["nl-enschede-twente", "nl-utrecht-university", "nl-delft-university-technology"], "the list of preliminaries: 'Universiteit Twente: Twents Kampioenschap Programmeren, Universiteit Utrecht: …'"),
    "bapc-prelims-2021": (["nl-eindhoven-tue", "nl-utrecht-university"], "'Locations of preliminaries: … Technische Universiteit Eindhoven (EAPC) … Universiteit van Utrecht (UKP)'"),
    "bapc-prelims-2025": (["nl-eindhoven-tue", "nl-groningen-rug"], "the list of universities organising a preliminary: 'BAPC Preliminaries Groningen (University of Groningen)', 'Eindhoven Algorithm Programming Contest (TU Eindhoven)'"),
    "germany-2026": (["de-karlsruhe-kit", "de-erlangen-fau", "de-potsdam-hpi", "de-kiel-haw", "de-passau-university", "de-ulm-uni", "de-lubeck-university", "de-aachen-rwth", "de-saarbrucken-saarland", "de-bochum-rub", "de-gottingen-university", "de-dortmund-tu", "de-dusseldorf-hhu", "de-koln-university"], "the map of contest sites"),
    **{f"amritapuri-{y}": (["in-bengaluru-amrita", "in-coimbatore-amrita-tamil-nadu-india"], "the campuses of Amrita University at Amritapuri, Bengaluru and Coimbatore") for y in (2012, 2013)},
    "japan-2003": (["jp-aizu-wakamatsu-aizu"], "'in the University of Aizu (Aizu-Wakamatsu, Japan)'"),
    "japan-2008": (["jp-aizu-wakamatsu-aizu"], "'Place: Auditorium of The University of Aizu'"),
    "japan-2013": (["jp-aizu-wakamatsu-aizu"], "'Hosted by the University of Aizu'"),
    "harbin-2008": (["cn-harbin-hrbeu"], "'will be held by Harbin Engineering University'"),
    "kuala-lumpur-2008": (["my-kuala-lumpur-iium"], "'Hosted by: International Islamic University Malaysia'"),
    "kuala-lumpur-2019": (["my-kuala-lumpur-iium"], "'All events take place at the premise of Kulliyyah (Faculty) of Information and Communication Technology'"),
    "dhaka-2004": (["bd-dhaka-nsu"], "the report: 'held on Friday 8 October 2004 at North South University'"),
    "dhaka-2008": (["bd-dhaka-nsu"], "'Hosted by North South University'"),
    **{f"south-america-south-{y}": (["ar-buenos-aires-uba"], "'The contest will be held in Building 1, Ciudad Universitaria'") for y in (2008, 2012)},
}
PICK = {"japan-2008": "Final Round"}  # two sites in the same city
DROP = {("tap", "Jujuy")}  # the label says only the city


def main() -> int:
    series = load_series()
    by = {c["id"]: (sid, c) for sid, d in series.items() for c in d["contests"]}
    p = ROOT / "locations.yaml"
    text = p.read_text()
    doc = yaml.safe_load(text)
    changed = bool(insert_nodes(doc["locations"], NEW))
    node = {n["id"]: n for n in doc["locations"]}
    for nid, name in NAMES.items():
        if node[nid]["name"] != name:
            node[nid]["name"] = name
            changed = True
    if changed:
        hdr = "".join(x for x in text.splitlines(True) if x.startswith("#"))
        p.write_text(hdr + yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100))
    lines: dict[str, list[str]] = {}
    pages, sites = set(), 0
    used = set()
    for sid, d in series.items():
        for c in d["contests"]:
            if c.get("sites"):
                c["sites"] = copy.deepcopy(c["sites"])  # hong-kong-chapter-2016 and 2017 shared one list
            for s in c.get("sites") or []:
                if s.get("type") or not s.get("name"):
                    continue
                for i, (ser, lab, frm, to, keep) in enumerate(LABELS):
                    if ser == sid and s.get("location") == frm and s["name"].startswith(lab):
                        assert to in node, to
                        used.add(i)
                        lines.setdefault(c["id"], []).append(f"'{s['name']}' at {node[to]['name']}")
                        new = {"location": to, **{k: v for k, v in s.items() if k != "location"}}
                        if not keep:
                            new.pop("name")
                        s.clear()
                        s.update(new)
                        sites += 1
                        break
    for cid, x in lines.items():
        add_line(by[cid][1], f"venues from the sites' own labels: {'; '.join(x)} ({DAY})")
    for cid, (tos, why) in PAGES.items():
        sid, c = by[cid]
        hit = []
        for to in tos:
            city = node[to]["parent"]
            m = [s for s in c["sites"] if s.get("location") == city and not s.get("type") and PICK.get(cid, "") in s.get("name", "")]
            if not m:
                assert any(s.get("location") == to for s in c["sites"]), (cid, to)
                continue
            assert len(m) == 1, (cid, to, m)
            m[0]["location"] = to
            if (sid, m[0].get("name")) in DROP:
                m[0].pop("name")
            hit.append(node[to]["name"])
        if hit:
            add_line(c, f"venues read from the held copy of the contest's website, {why}: {', '.join(hit)} ({DAY})")
            pages.add(cid)
            sites += len(hit)
    moved = []
    for cid in [f"south-pacific-{y}" for y in (2004, 2005, 2006)]:
        for s in by[cid][1]["sites"]:
            if s.get("location") == "au-hobart-utas" and s.get("name") == "Launceston":
                s["location"] = "au-launceston-utas"
                s.pop("name")
                add_line(by[cid][1], f"the Launceston site moved from the University of Tasmania in Hobart to Launceston, as its own label and the site report say ({DAY})")
                moved.append(cid)
    touched = {by[c][0] for c in [*lines, *pages, *moved]}
    for sid in sorted(touched):
        dump_series(sid, series[sid], Path(__file__).name)
    print(sites, "sites placed in", len(set(lines) | pages), "contests;", len(moved), "moved;", len(touched), "series;",
          "labels not found:", [LABELS[i][:2] for i in range(len(LABELS)) if i not in used] if lines else "-")
    return 0


if __name__ == "__main__":
    sys.exit(main())
