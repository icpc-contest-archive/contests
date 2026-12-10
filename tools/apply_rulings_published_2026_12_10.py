#!/usr/bin/env python3
"""Fredrik's rulings of 2026-12-10 on the fourth decision-56 round. Idempotent.

1. hungary-2006 enters the catalogue: the organisers' press release (icpc.cs.bme.hu/public_download/
   ACM_2006_press1_eng.pdf, 30.10.2006, read by OCR from the held copy) says the Hungarian national qualifying
   round was held on 29 October 2006 at four places (SZTE, Debrecen, ELTE, BME), 45 teams, eight problems, and
   that the best three teams of every university qualified for the regional (cerc-2006). Its documents become
   sources through plan zzr. (hungary-2005: only a news item and the 2006 release's "like last year"; not added.)
2. The BME billing-address lists of 2006: only the last version (v5) stays a source; v2 to v4 move to the
   plan's `left` and leave the catalogue.
3. The Ural Championship's zipped invitation and information letters (2002, 2003) are `report` sources
   (plan zzr), although they are archives.
8. SCUSA: the organisers' numbers 1 to 8 are the letters of scusa-2000, 2003 and 2004, and 5 is Deeper Blue
   in scusa-2001 (the problem sets and the organisers' pages, read 2026-12-10).
Usage: python3 tools/apply_rulings_published_2026_12_10.py, then tools/apply_published_documents_2026_12_08.py"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
import merge_problemsets as mp  # noqa: E402
TOOL = "apply_rulings_published_2026_12_10.py"
series = cat.load_series()
n = {}

# 1 hungary-2006
doc = series["hungary"]
ids = [c["id"] for c in doc["contests"]]
if "hungary-2006" not in ids:
    doc["contests"].insert(ids.index("hungary-2007"), {
        "id": "hungary-2006", "season": 2007,
        "name": "2006 Hungarian ACM-ICPC National Qualifying Contest",
        "date": "2006-10-29",
        "location": "University of Szeged; University of Debrecen; Eötvös Loránd University; Budapest University of Technology and Economics",
        "sites": [{"name": "University of Szeged (SZTE)"}, {"name": "University of Debrecen"},
                  {"name": "Eötvös Loránd University (ELTE)"},
                  {"location": "hu-budapest-bme", "name": "Budapest University of Technology and Economics (BME)"}],
        "cms_ids": [], "parent": "cerc-2006", "next": "hungary-2007",
        "sources": [{"url": "http://icpc.cs.bme.hu/main.php?p=2", "roles": ["web"],
                     "note": "the organisers' news page (CERC 2004 to 2006, Budapest), which links the 2006 national "
                             "contest's documents (added 2026-12-10)"}],
        "provenance": [
            "ran: the organisers' press release of 30.10.2006 (http://icpc.cs.bme.hu/public_download/ACM_2006_press1_eng.pdf): "
            "the national qualifying round on 29 October 2006 at SZTE, the University of Debrecen, ELTE and BME, 45 teams, "
            "eight problems (read 2026-12-10)",
            "advances to cerc-2006: the same release, \"From every university the best three teams achieved the right to "
            "participate the international regional round\"",
            "added by Fredrik's ruling of 2026-12-10",
        ],
    })
    n["hungary-2006"] = 1
    cat.dump_series("hungary", doc, TOOL)

# 2 billing addresses: v5 only
p = ROOT / "data" / "published-documents-2026-12-08zzl.json"
plan = json.loads(p.read_text())
drop = [a for a in plan["added"] if "billing_address_2006_v" in a["url"] and not a["url"].endswith("_v5.pdf")]
if drop:
    plan["added"] = [a for a in plan["added"] if a not in drop]
    plan["left"] += [{"contest": a["contest"], "url": a["url"],
                      "why": "an earlier version of the billing-address list; only v5 is kept (ruling 2026-12-10)"} for a in drop]
    p.write_text(json.dumps(plan, indent=1, ensure_ascii=False))
    for c in series["cerc"]["contests"]:
        if c["id"] == "cerc-2006":
            c["sources"] = [s for s in c["sources"] if s["url"] not in {a["url"] for a in drop}]
    cat.dump_series("cerc", series["cerc"], TOOL)
    n["billing"] = len(drop)

# 3 hungary-2006 documents and the Ural letters: plan zzr
p = ROOT / "data" / "published-documents-2026-12-08zzr.json"
if not p.exists():
    bme = "http://icpc.cs.bme.hu/public_download/"
    pg = "http://icpc.cs.bme.hu/main.php?p=2"
    added = [
        {"contest": "hungary-2006", "url": bme + "ACM_2006_press1_eng.pdf", "from": pg, "role": "report", "scope": "press release, English"},
        {"contest": "hungary-2006", "url": bme + "ACM_2006_press1_hun.pdf", "from": pg, "role": "report", "scope": "press release, Hungarian"},
        {"contest": "hungary-2006", "url": bme + "ACM_2006_HUN_MegoldasiGondolatok.pdf", "from": pg, "role": "editorial"},
        {"contest": "hungary-2006", "url": bme + "ACM_2006_HUN_MegoldasiGondolatok_v2.pdf", "from": pg, "role": "editorial",
         "scope": "second version"},
    ]
    left = [{"contest": "hungary-2006", "url": bme + "ACM_2006_HUN_testdata.zip",
             "why": "test data; no problem set or repo hungary-2006 yet (the problem statements are not held)"}]
    for y, f, what in ((2002, "inform.zip", "invitation for universities"), (2002, "inform2.zip", "invitation for schools"),
                       (2003, "inform.zip", "information letter for universities"),
                       (2003, "inform2.zip", "information letter for schools"), (2003, "letter2.zip", "invitation")):
        added.append({"contest": f"urals-{y}", "url": f"https://sp.urfu.ru/chu/{y}/{f}", "from": f"https://sp.urfu.ru/chu/{y}/",
                      "role": "report", "scope": f"{what} (one RTF in a zip)"})
    p.write_text(json.dumps({"about": "Rulings of 2026-12-10: hungary-2006's documents on icpc.cs.bme.hu (press releases; "
                             "\"Megoldási gondolatok\", solution ideas); the Ural Championship's zipped letters of 2002 and 2003.",
                             "added": added, "left": left}, indent=1, ensure_ascii=False))
    n["plan zzr"] = len(added)

# 8 SCUSA letters
sets = cat.load_sets()
LET = {"scusa-2000": None, "scusa-2003": ["Keep on Truckin'", "Blurred Vision", "The Door/Key Problem", "Exact Change Only",
                                          "Finding Nemo", "Series Determination", "T-Shirt Gumbo", "Window Pains"],
       "scusa-2004": None}
for sid in ("scusa-2000", "scusa-2003", "scusa-2004", "scusa-2001"):
    d = sets[sid]
    ent = next(e for e in d["contests"] if e["contest"] == sid)
    byname = {p["name"]: p["id"] for p in d["problems"]}
    order = LET.get(sid) or [p["name"] for p in d["problems"]]
    if sid == "scusa-2001":
        if "5" in (ent.get("letters") or {}):
            continue
        ent["letters"]["5"] = byname["Deeper Blue"]
        ent["letters"] = dict(sorted(ent["letters"].items()))
        line = "letter 5 is Deeper Blue: the organisers' Deeper_Blue.pdf is Problem #5 (read 2026-12-10)"
    else:
        if ent.get("letters"):
            continue
        ent.pop("labels", None)
        ent["letters"] = {str(i + 1): byname[t] for i, t in enumerate(order)}
        d.pop("letters", None)
        line = "letters 1 to 8 are the organisers' problem numbers (their pages and per-problem PDFs, read 2026-12-10)"
    d.setdefault("provenance", []).append(line)
    (ROOT / "problemsets" / f"{sid}.yaml").write_text(mp.dump_set(d))
    n[sid] = 1
print(n)
