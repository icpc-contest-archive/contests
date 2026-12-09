#!/usr/bin/env python3
"""Rulings of 2026-12-09 (Fredrik), second batch.

1. The rounds of the Gran Premio de México are contests of their own (data/gran-premio-rounds-2026-12-09.yaml):
   gran-premio-mexico-round-N-<year> and gran-premio-mexico-repechaje-<year>, with the yearly entry as
   their parent. The yearly entry keeps the overall ranking, has no problem set, and takes the date of its
   last dated round. A source about one round moves to it; held copies stay where they are.
   - A round that was the Brazilian first phase is a member of brazil-first-phase-<year>.
   - The sets gran-premio-mexico-2023 and -2026 are the first round's and are renamed to it.
   - A round with a Codeforces gym of the organisers gets the gym as a problem set source.
   "Fecha 0" of 2026 does not count toward the ranking and is not a contest here.
2. seusa-1996: short names; the two Kattis names lose their "oldkattis." prefix.

A second run changes nothing.

    python3 tools/apply_gran_premio_rounds_2026_12_09.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_rounds_2026_12_09 import PS, RULING, retire  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_gran_premio_rounds_2026_12_09.py"
BASE = "gran-premio-mexico"
BRAZIL_URLS = ("maratona.sbc.org.br", "scorelatam.naquadah.com.br/subbr")


def ids(r, year):
    ser = f"{BASE}-repechaje" if r == "rep" else f"{BASE}-round-{r}"
    return ser, f"{ser}-{year}", ("Repechaje" if r == "rep" else f"Round {r}")


def main() -> int:
    data = yaml.safe_load((ROOT / "data" / "gran-premio-rounds-2026-12-09.yaml").read_text())
    series = load_series()
    touched = set()
    for year in range(2015, 2027):
        y = data[year]
        base_id = f"{BASE}-{year}"
        base = next(c for c in series[BASE]["contests"] if c["id"] == base_id)
        made = []
        for rd in y["rounds"]:
            ser, cid, rname = ids(rd["r"], year)
            made.append(cid)
            if ser in series and any(c["id"] == cid for c in series[ser]["contests"]):
                continue
            gym = rd.get("gym")
            keys = [f"gym/{gym}"] if gym else []
            keys += rd.get("move", [])
            if rd.get("set") == "brazil":
                keys += list(BRAZIL_URLS)
            moved = [s for s in base.get("sources") or [] if any(k in s["url"] for k in keys)]
            base["sources"] = [s for s in base["sources"] if s not in moved]
            if gym and not any(s["url"] == f"https://codeforces.com/gym/{gym}" for s in moved):
                moved.append({"url": f"https://codeforces.com/gym/{gym}", "roles": ["problemset"], "contains": ["names"],
                              "note": f"the organisers' upload of the round's problems, named '{rd['gym_name']}' in "
                                      "Codeforces's gym list (read 2026-12-09)"})
            entry = {"id": cid, "season": base["season"], "name": f"{base['name']}, {rname}"}
            if rd.get("date"):
                entry["date"] = rd["date"]
            entry.update({"cms_ids": [], "parent": base_id, "sources": moved})
            prov = [f"{rname.lower()} of {base_id}, which keeps the overall ranking ({RULING}); "
                    + (f"date from the series' page for the year, {y['page']}" if rd.get("date") else "no date found")]
            if rd.get("host"):
                prov.append(f"the round was {rd['host']}, by the series' page; that contest's problems are not in the catalogue")
            if rd.get("remark"):
                prov.append(rd["remark"])
            kind = rd.get("set")
            if kind == "brazil":
                sid = f"brazil-first-phase-{year}"
                f = PS / f"{sid}.yaml"
                doc = yaml.safe_load(f.read_text())
                old = next((m for m in doc["contests"] if m["contest"] == base_id), None)
                if old:
                    old["contest"] = cid
                    doc["provenance"].append(f"member {base_id} is now its round {cid} ({RULING})")
                else:
                    doc["contests"].append({"contest": cid, "letters": doc["contests"][0]["letters"]})
                    doc["provenance"].append(f"member {cid} added: the series' page for {year} gives this round as the Brazilian "
                                             f"first phase ({y['page']}, read 2026-12-09)")
                f.write_text(dump_set(doc))
                entry["problems"] = {"set": sid}
            elif kind == "own":
                f = PS / f"{base_id}.yaml"
                doc = yaml.safe_load(f.read_text())
                new = {}
                for k, v in doc.items():
                    new[k] = cid if k == "id" else v
                    if k == "id":
                        new["aliases"] = sorted(set(doc.get("aliases") or []) | {base_id})
                new["repo"] = f"icpc-problem-archive/{cid}"
                for m in new["contests"]:
                    if m["contest"] == base_id:
                        m["contest"] = cid
                new.setdefault("provenance", []).append(f"was the set {base_id}; it is the first round's problems (Codeforces gym "
                                                        f"{gym}, '{rd['gym_name']}'), so set and repo take the round's id ({RULING})")
                (PS / f"{cid}.yaml").write_text(dump_set(new))
                retire(base_id)
                entry["problems"] = {"set": cid}
            entry["provenance"] = prov
            series.setdefault(ser, {"series": {"id": ser, "name": f"ICPC Gran Premio de México, {rname}", "tier": "subregional",
                                               "region": "Latin America", "naming": "season-start"}, "contests": []})
            series[ser]["contests"].append(entry)
            series[ser]["contests"].sort(key=lambda c: c["id"][-4:])
            touched |= {ser, BASE}
        line = (f"the rounds are contests of their own: {', '.join(made)}; this entry is the event and its overall ranking, "
                f"with no problem set of its own ({RULING})")
        if line not in base.setdefault("provenance", []):
            last = max(rd["date"] for rd in y["rounds"] if rd.get("date"))
            was = base.get("date")
            base.pop("problems", None)
            base["date"] = last
            base["provenance"].append(line)
            base["provenance"].append(f"date {last} is the last dated round's ({y['page']}); it was {was}")
            if "problems" in base:
                raise SystemExit("unexpected")
            touched.add(BASE)
    for s in sorted(touched):
        dump_series(s, series[s], TOOL)

    f = PS / "seusa-1996.yaml"
    doc = yaml.safe_load(f.read_text())
    names = data["seusa-1996"]
    if any(p.get("short_name") != names[p["name"]] for p in doc["problems"]):
        for i, p in enumerate(doc["problems"]):
            new = {}
            for k, v in p.items():
                if k == "short_name":
                    continue
                new[k] = v
                if k == "name":
                    new["short_name"] = names[p["name"]]
            doc["problems"][i] = new
        doc["provenance"].append("short names: Kattis's for Cops and Robbers and Cutting Up (oldkattis.copsrobbers, "
                                 "oldkattis.cuttingup, without the prefix; ruling of 2026-12-09: never 'oldkattis.' and never "
                                 "a '.' in a short name), the others made from the titles")
        f.write_text(dump_set(doc))
        print("seusa-1996 short names set")
    print("series changed:", sorted(touched))
    return 0


if __name__ == "__main__":
    sys.exit(main())
