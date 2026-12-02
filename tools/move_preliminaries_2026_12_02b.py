#!/usr/bin/env python3
"""Third batch of preliminaries with ICPC standings on disk: the list ruled on 2026-12-02.

13 contests; CMS 5532 (Masters Mexico Preliminar) becomes `special` in the registry; 4297 (Davao
Region 2020) and the 11 Iranian internet contests of 2014 and 2015 stay in the registry as they are.
Run once from the contests repo root; then tools/bake_icpc_standings.py --write.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_contests, load_series, normalise_contest  # noqa: E402

SLUG = json.loads((ROOT / "data" / "cms-shortnames.json").read_text())
TOOL = "move_preliminaries_2026_12_02b.py"
SERIES = {
    "venezuela-national": ("Venezuela Finals", "Latin America"),
    "kazakhstan-octafinal": ("ICPC Kazakhstan Octafinal", "Northern Eurasia"),
    "kharagpur-north-india": ("Asia Kharagpur - North India Area Programming Contest", "Asia West"),
}
# cms id: (series, year, name, date, parent, why it is filed so)
NEW = {
    3494: ("moscow-qualification", 2017, "2017 Moscow Programming Contest", "2017-10-08", "moscow-2017", "moscow"),
    3690: ("moscow-qualification", 2018, "2018 Moscow Programming Contest", "2018-10-07", "moscow-2018", "moscow"),
    4205: ("moscow-qualification", 2019, "2019 Moscow Programming Contest", "2019-10-06", "moscow-2019", "moscow"),
    3013: ("venezuela-national", 2016, "Venezuela Finals", "2016-07-08", "south-america-north-2016", "national"),
    3453: ("venezuela-national", 2017, "Venezuela Finals", "2017-09-20", "south-america-north-2017", "national"),
    4248: ("venezuela-national", 2019, "Venezuela Finals", "2019-10-01", "south-america-north-2019", "national"),
    8944: ("venezuela-national", 2024, "2024 ICPC Venezuela Finals", "2024-06-30", "south-america-north-2024", "national"),
    9413: ("venezuela-national", 2025, "2025 ICPC Venezuela Finals", "2025-07-01", "south-america-north-2025", "national"),
    9128: ("kazakhstan-octafinal", 2024, "2024 ICPC Kazakhstan Octafinal", "2024-11-03", "kazakhstan-2024", "octafinal"),
    4584: ("tehran-first-round", 2020, "Asia Tehran - Internet Online Programming Contest", "2020-12-10", "tehran-2020", "tehran"),
    3221: ("myanmar-mcpc", 2016, "2016 Asia Yangon National Programming Contest", "2016-06-24", "yangon-2016", "myanmar"),
    3418: ("philippines-national", 2017, "Asia Manila - Philippine National Programming Contest (Online)", "2017-10-14", "manila-2017", "national"),
    1500: ("kharagpur-north-india", 2012, "Asia Kharagpur - North India Area Programming Contest", "2012-11-11", "kharagpur-2012", "area"),
}
WHY = {
    "moscow": "filed in moscow-qualification, inferred: two weeks before the Moscow subregional, as the 'Moscow Qualification' of "
              "2022 to 2025 is; no page we hold names it a qualification",
    "national": "a national final under the regional it advances to; the parent is the CMS's",
    "octafinal": "a second round, a week after kazakhstan-qualification-2024 (CMS short name 'kaz-icpc-qual-two-2025'): a round is a "
                 "contest, so it has a series of its own",
    "tehran": "filed in tehran-first-round by its CMS short name, 'Tehran-First-Round-2021'; tehran-online-2020 is another record "
              "(CMS 4499, 'Online Regional Contest', 2020-12-31)",
    "myanmar": "filed in myanmar-mcpc, inferred: Myanmar's national contest the year before that series' first edition (CMS short name "
               "'Myanmar-National-Contest-2017')",
    "area": "an area contest a month before the Kharagpur regional; a series of its own with this one edition",
}


def schools(dumps: dict, cid) -> set:
    e = dumps.get(str(cid))
    return {(r.get("institution") or "").strip().lower() for r in e["standings"] if r.get("institution")} if e else set()


def main() -> int:
    dumps = {}
    for f in ("icpc_all_standings.json", "icpc_new_standings_from_db.json", "icpc_standings_topup.json"):
        p = ROOT.parent / f
        if p.exists():
            dumps.update(json.loads(p.read_text()))
    cs = load_contests()
    ser = load_series()
    touched = set()
    for cid, (sid, year, name, date, parent, why) in sorted(NEW.items(), key=lambda kv: (kv[1][0], kv[1][1])):
        if sid not in ser:
            sname, region = SERIES[sid]
            ser[sid] = {"series": {"id": sid, "name": sname, "tier": "subregional", "region": region, "naming": "season-start"}, "contests": []}
        doc = ser[sid]
        new_id = f"{sid}-{year}"
        assert all(c["id"] != new_id for c in doc["contests"]), new_id
        a = schools(dumps, cid)
        b = set().union(*(schools(dumps, x) for x in cs[parent].get("cms_ids") or []))
        teams = len(dumps[str(cid)]["standings"])
        prov = [f"name and date from the ICPC CMS record {cid}; {teams} teams in its ICPC standings",
                WHY[why] + (f"; {len(a & b)} of its {len(a)} schools are in the ICPC standings of {parent}" if a and b else ""),
                "in the triage registry as a preliminary until 2026-12-02 (rulings: a round is a contest, and it enters the catalogue "
                "when we hold something of it; the list of 2026-12-02)"]
        doc["contests"].append({"id": new_id, "season": year + 1, "name": name, "date": date, "cms_ids": [cid], "parent": parent,
                                "sources": [{"url": f"https://icpc.global/regionals/finder/{SLUG[str(cid)]}/standings", "roles": ["standings"]}],
                                "provenance": prov})
        doc["contests"].sort(key=lambda x: int(x["id"].rsplit("-", 1)[1]))
        touched.add(sid)
    for sid in touched:
        cs_ = ser[sid]["contests"]
        for a, b in zip(cs_, cs_[1:]):
            a["next"] = b["id"]
        ser[sid]["contests"] = [normalise_contest(c) for c in cs_]
        dump_series(sid, ser[sid], TOOL)
    p = ROOT / "registry" / "cms-triage.yaml"
    blocks = re.split(r"(?m)(?=^- cms_id: \d+$)", p.read_text())
    out = [blocks[0]]
    n_gone = n_special = 0
    for b in blocks[1:]:
        i = int(re.match(r"- cms_id: (\d+)", b).group(1))
        if i in NEW:
            n_gone += 1
            continue
        if i == 5532:
            b2 = b.replace("  reason: preliminary\n", "  reason: special\n", 1)
            b2 = re.sub(r'  reason_note: ".*"\n', '  reason_note: "ruling of 2026-12-02: 5 teams the day before the Mexico Finals; not a round '
                        'teams advance from as far as its record shows (it had been filed as a preliminary by the data scan of 2026-11-23)"\n', b2, count=1)
            assert b2 != b
            b = b2
            n_special += 1
        out.append(b)
    assert n_gone == len(NEW) and n_special == 1, (n_gone, n_special)
    p.write_text("".join(out))
    q = ROOT / "data" / "preliminaries-moved-2026-12-02.json"
    d = json.loads(q.read_text())
    d["moved"].update({str(cid): f"{v[0]}-{v[1]}" for cid, v in sorted(NEW.items())})
    d["waiting"] = {}
    d["stay_in_registry"] = {
        "the Iranian internet contests hosted by one university each (2014, 2015): no parent in the CMS, a nationwide internet contest "
        "ran beside them, and nothing held says a team advanced from them": [2718, 2719, 2723, 2730, 2735, 2934, 2935, 2936, 2937, 2938, 2939],
        "Davao Region 2020: dated after the national contest it is filed under": [4297],
        "Masters Mexico Preliminar 2023: now `special`": [5532]}
    q.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(NEW)} contests created in {len(touched)} series ({len([s for s in touched if s in SERIES])} new); 5532 is special")
    return 0


if __name__ == "__main__":
    sys.exit(main())
