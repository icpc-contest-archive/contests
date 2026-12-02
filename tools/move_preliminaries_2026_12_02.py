#!/usr/bin/env python3
"""Second batch of preliminaries with ICPC standings on disk (ruling of 2026-12-02 on the 36 held back).

Created here: the nine whose kind and target are clear. CMS 4317 becomes a second id of
south-pacific-2020 (its Division 2). The other 26 wait for a list (data/preliminaries-moved-2026-12-02.json).
Registry rows are removed by text edit. Run once from the contests repo root; then
tools/bake_icpc_standings.py --write makes the copies.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402

SLUG = json.loads((ROOT / "data" / "cms-shortnames.json").read_text())
TOOL = "move_preliminaries_2026_12_02.py"
SERIES = {
    "bangladesh-national": ("Bangladesh National Collegiate Programming Contest", "Asia West"),
    "pakistan-national": ("Pakistan National Programming Contest", "Asia West"),
    "afghanistan-national": ("Afghanistan National Programming Contest", "Asia West"),
    "taiwan-preliminary-1": ("Asia Taichung Preliminary 1", "Asia Pacific"),
    "taiwan-preliminary-2": ("Asia Taichung Preliminary 2", "Asia Pacific"),
}
# cms id: (series, year, name, date, parent, schools in common with the parent's ICPC standings, schools, teams)
NEW = {
    1918: ("bangladesh-national", 2013, "2013 ACM-ICPC Bangladesh National Programming Contest", "2013-02-22", "dhaka-2013", 22, 26, 70),
    3054: ("bangladesh-national", 2016, "2016 ACM-ICPC Bangladesh National Collegiate Programming Contest", "2016-03-11", "dhaka-2016", 52, 53, 119),
    3524: ("bangladesh-national", 2018, "2018 ICPC Bangladesh IUBAT NCPC National Programming Contest", "2018-08-03", "dhaka-2018", 67, 75, 149),
    3078: ("pakistan-national", 2016, "2016 ACM-ICPC Pakistan National Programming Contest", "2016-03-19", "pakistan-2016", 7, 9, 24),
    3382: ("afghanistan-national", 2017, "2017 ACM-ICPC Afghanistan National Contest", "2017-08-04", "kabul-2017", 3, 7, 15),
    4099: ("afghanistan-national", 2019, "2019 ICPC Afghanistan National Programming Contest", "2019-09-19", "kabul-2019", 6, 9, 28),
    1928: ("indonesia-national", 2013, "Asia Jakarta - Indonesia National Contest", "2013-10-13", "jakarta-2013", 14, 24, 364),
    2736: ("taiwan-preliminary-1", 2014, "Asia Taichung Preliminary 1 sub-contest", "2014-11-08", "taiwan-2014", 2, 3, 10),
    2612: ("taiwan-preliminary-2", 2014, "Asia Taichung Preliminary 2 sub-contest", "2014-11-15", "taiwan-2014", 12, 15, 35),
}
WAITING = {
    "the Iranian internet contests hosted by one university each (2014, 2015): no parent in the CMS, and a nationwide "
    "internet contest ran beside them": [2718, 2719, 2723, 2730, 2735, 2934, 2935, 2936, 2937, 2938, 2939],
    "kind or series to settle": [4584, 3013, 3453, 4248, 8944, 9413, 3494, 3690, 4205, 9128, 3221, 4297, 1500, 3418, 5532],
}


def main() -> int:
    ser = load_series()
    touched = set()
    for cid, (sid, year, name, date, parent, common, schools, teams) in sorted(NEW.items(), key=lambda kv: (kv[1][0], kv[1][1])):
        if sid not in ser:
            sname, region = SERIES[sid]
            ser[sid] = {"series": {"id": sid, "name": sname, "tier": "subregional", "region": region, "naming": "season-start"}, "contests": []}
        doc = ser[sid]
        new_id = f"{sid}-{year}"
        assert all(c["id"] != new_id for c in doc["contests"]), new_id
        round_ = sid.startswith("taiwan-preliminary")
        why = ("one of two preliminary rounds of the 2014 Taichung regional, held a week apart; different days are different "
               "contests (ruling of 2026-11-24)") if round_ else \
              ("advances to the country's regional that followed it; inferred, by decision 19 of 2026-11-25")
        c = {"id": new_id, "season": year + 1, "name": name, "date": date, "cms_ids": [cid], "parent": parent,
             "sources": [{"url": f"https://icpc.global/regionals/finder/{SLUG[str(cid)]}/standings", "roles": ["standings"]}],
             "provenance": [
                 f"name and date from the ICPC CMS record {cid}; {teams} teams in its ICPC standings",
                 f"{why}: {common} of its {schools} schools are in the ICPC standings of {parent}",
                 "in the triage registry as a preliminary until 2026-12-02 (rulings: a round is a contest, and it enters the catalogue "
                 "when we hold something of it)",
             ]}
        doc["contests"].append(c)
        doc["contests"].sort(key=lambda x: int(x["id"].rsplit("-", 1)[1]))
        touched.add(sid)
    for sid in touched:
        cs = ser[sid]["contests"]
        for a, b in zip(cs, cs[1:]):
            a["next"] = b["id"]
        for c in cs:   # key order: next after parent
            if "next" in c:
                nxt = c.pop("next")
                items = list(c.items())
                i = next(k for k, (key, _) in enumerate(items) if key == "parent") + 1
                c.clear()
                c.update(items[:i] + [("next", nxt)] + items[i:])
        dump_series(sid, ser[sid], TOOL)
    # the South Pacific regional of 2020: its Division 2 has a CMS record of its own
    sp = ser["south-pacific"]
    c = next(c for c in sp["contests"] if c["id"] == "south-pacific-2020")
    assert c["cms_ids"] == [4316]
    c["cms_ids"] = [4316, 4317]
    i = next(k for k, s in enumerate(c["sources"]) if s["url"].endswith("/SouthPacific-2021/standings"))
    c["sources"].insert(i + 1, {"url": f"https://icpc.global/regionals/finder/{SLUG['4317']}/standings", "roles": ["standings"], "scope": "Division 2"})
    c.setdefault("provenance", []).append(
        "cms id 4317 ('The 2020 South Pacific Independent Regional Contest Division 2', 2021-01-23, 42 teams in its ICPC standings) is "
        "the regional's second division, not a preliminary: same day, and the contest's own scoreboards and problem sets are per "
        "division (ruling of 2026-12-02; in the triage registry as a preliminary until then)")
    dump_series("south-pacific", sp, TOOL)
    p = ROOT / "registry" / "cms-triage.yaml"
    blocks = re.split(r"(?m)(?=^- cms_id: \d+$)", p.read_text())
    gone = set(NEW) | {4317}
    kept = [b for b in blocks[1:] if int(re.match(r"- cms_id: (\d+)", b).group(1)) not in gone]
    assert len(blocks) - 1 - len(kept) == len(gone), (len(blocks) - 1 - len(kept), len(gone))
    p.write_text(blocks[0] + "".join(kept))
    (ROOT / "data" / "preliminaries-moved-2026-12-02.json").write_text(json.dumps({
        "about": "Second batch of the preliminaries with ICPC standings on disk (ruling of 2026-12-02). moved: cms id -> contest; "
                 "second_id: a record that is another id of a catalogue contest; waiting: still in the registry, a list goes to Fredrik first.",
        "moved": {str(cid): f"{v[0]}-{v[1]}" for cid, v in sorted(NEW.items())},
        "second_id": {"4317": "south-pacific-2020"},
        "waiting": WAITING}, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(NEW)} contests created in {len(touched)} series ({len([s for s in touched if s in SERIES])} new); 1 second id; "
          f"{sum(map(len, WAITING.values()))} waiting")
    return 0


if __name__ == "__main__":
    sys.exit(main())
