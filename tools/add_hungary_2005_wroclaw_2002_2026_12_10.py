#!/usr/bin/env python3
"""Two contests from Fredrik's rulings of 2026-12-10. Idempotent.

hungary-2005 ("we have pretty good proof that hungary-2005 *did* run. Then we should absolutely add it. A
contest in the system with no sources is a marker that we believe it happened but we lack sources"):
- the CMS record of cerc-2005 (1235) has the site "Preliminary - Hungary" on 15 October 2005;
- the organisers' news page (http://icpc.cs.bme.hu/main.php?p=2, held copies) says on 8 Nov 2005 "There were
  two articles about the Hungarian National Contest 2005" and links them (itport.hu/hir/544, sg.hu/cikkek/40507);
- the 2006 national contest's press release says its problems were made "just like last year".
The news page and the two articles are its sources (the articles are third-party press, `report`).

wroclaw-qualifier-2002 (registry; "Agree, A."): the University of Wrocław's internal qualifier for AMPPZ 2002
("Zadania z wewnętrznych eliminacji", problems of the internal qualifier, zawody.ii.uni.wroc.pl/2002/
zadania.phtml): five statements in PostScript; its test archive (testy.tar.gz) has no repo and is left.
Usage: python3 tools/add_hungary_2005_wroclaw_2002_2026_12_10.py"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "add_hungary_2005_wroclaw_2002_2026_12_10.py"
series = cat.load_series()
doc = series["hungary"]
ids = [c["id"] for c in doc["contests"]]
if "hungary-2005" not in ids:
    doc["contests"].insert(ids.index("hungary-2006"), {
        "id": "hungary-2005", "season": 2006, "name": "2005 Hungarian National Contest", "date": "2005-10-15",
        "location": "Hungary", "sites": [{"location": "hu", "name": "Hungary"}],
        "cms_ids": [], "parent": "cerc-2005", "next": "hungary-2006",
        "sources": [
            {"url": "http://icpc.cs.bme.hu/main.php?p=2", "roles": ["web"],
             "note": "the organisers' news page: \"There were two articles about the Hungarian National Contest 2005\" "
                     "(8 Nov 2005) (added 2026-12-10)"},
            {"url": "http://www.itport.hu/hir/544", "roles": ["report"],
             "note": "press article on the Hungarian National Contest 2005, linked from the organisers' news page "
                     "(third party; added 2026-12-10); not read yet"},
            {"url": "http://www.sg.hu/cikkek/40507", "roles": ["report"],
             "note": "press article on the Hungarian National Contest 2005, linked from the organisers' news page "
                     "(third party; added 2026-12-10); not read yet"},
        ],
        "provenance": [
            "ran: the organisers' news page (icpc.cs.bme.hu/main.php?p=2) names \"the Hungarian National Contest 2005\" and "
            "links two press articles about it; the 2006 national contest's press release says its problems were made "
            "\"just like last year\"",
            "date: the site \"Preliminary - Hungary\" of cerc-2005 in the CMS (record 1235), 15 October 2005",
            "advances to cerc-2005: the CMS files it as that regional's Hungarian preliminary site",
            "added by Fredrik's ruling of 2026-12-10 (a contest with no documents marks one we want sources for)",
        ],
    })
    cat.dump_series("hungary", doc, TOOL)
    print("hungary-2005 added")

REG = ROOT / "registry" / "non-mainline.yaml"
t = REG.read_text()
if "- id: wroclaw-qualifier-2002\n" not in t:
    base = "http://zawody.ii.uni.wroc.pl/2002/"
    lines = ["- id: wroclaw-qualifier-2002",
             "  name: University of Wrocław internal qualifier 2002 (wewnętrzne eliminacje)",
             "  cms_ids: []", "  sources:",
             "  - url: " + base + "zadania.phtml", "    roles:", "    - web",
             "    note: 'the page \"Zadania z wewnętrznych eliminacji\" (problems of the internal qualifier) on the AMPPZ 2002 site (added 2026-12-10)'"]
    for f in ("kadrowa", "krsa", "mrowki", "pionek", "wykopki"):
        lines += ["  - url: " + base + f"zadel/{f}.ps", "    roles:", "    - problem", "    contains:", "    - statement",
                  "    note: 'published on the organisers'' site, linked from " + base + "zadania.phtml (added 2026-12-10); not read yet'"]
    lines.append("  reason: 'outside the advancement hierarchy: the University of Wrocław''s own selection contest for AMPPZ 2002 "
                 "(university-local contests are non-mainline, rulings 2026-12-08 and 2026-12-10); its test archive "
                 "2002/testy.tar.gz is not a source (no repo)'")
    REG.write_text(t.rstrip("\n") + "\n" + "\n".join(lines) + "\n")
    print("wroclaw-qualifier-2002 added")
