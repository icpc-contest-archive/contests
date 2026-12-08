#!/usr/bin/env python3
"""Rulings of 2026-12-09 (Fredrik): rounds with their own problems are contests; the 1974 Texas contest.

  croatia-2014   The two rounds of the 2014 Croatian contest (19 and 26 October 2014, nine problems each)
                 become croatia-round-1-2014 and croatia-round-2-2014, each with its own set, results page
                 and problem set document. croatia-2014 stays as the event with the overall ranking and
                 has no problem set of its own; the 18-problem set croatia-2014 is retired.
  urals-2003     The same for the two rounds of the 7th Ural Championship (23 and 25 April 2003):
                 urals-round-1-2003 and urals-round-2-2003. Their problems are read off the repos'
                 status.yaml (data/rounds-and-texas-2026-12-09.yaml). The label-only set urals-2003 is retired.
  texas-1974     The archive's "wf-1974" is, by its own packages, the Texas Regional Programming Contest of
                 1974. It goes in the non-mainline registry as texas-1974 with a five-problem set.

A source moves to the round it is about; its held copies stay where they are in the contest archive.
Retired set files move to ../_to_delete/problemsets-2026-12-09/. A second run changes nothing.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_rounds_2026_12_09.py
"""
from __future__ import annotations

import hashlib
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import Dumper, dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_rounds_2026_12_09.py"
PS = ROOT / "problemsets"
TRASH = ROOT.parent / "_to_delete" / "problemsets-2026-12-09"
RULING = "ruling of 2026-12-09: rounds with different problems are separate contests"


def pid(u: str) -> str:
    return "p-" + hashlib.sha1(u.lower().encode()).hexdigest()[:8]


def retire(sid: str) -> None:
    f = PS / f"{sid}.yaml"
    if f.exists():
        TRASH.mkdir(parents=True, exist_ok=True)
        shutil.move(str(f), str(TRASH / f.name))


def split(series, base_series, base_id, rounds, series_name, tier, region):
    """rounds: [(n, date, round name, predicate on a source)]. Returns the new contest entries."""
    base = next(c for c in series[base_series]["contests"] if c["id"] == base_id)
    year = base_id.rsplit("-", 1)[1]
    made = {}
    for n, date, rname, mine in rounds:
        ser = f"{base_series}-round-{n}"
        cid = f"{ser}-{year}"
        if ser in series and any(c["id"] == cid for c in series[ser]["contests"]):
            continue
        moved = [s for s in base.get("sources") or [] if mine(s)]
        base["sources"] = [s for s in base["sources"] if not mine(s)]
        entry = {"id": cid, "season": base["season"], "name": f"{base['name']}, {rname}", "date": date}
        if base.get("location"):
            entry["location"] = base["location"]
        entry.update({"cms_ids": [], "parent": base_id, "sources": moved, "problems": {"set": cid},
                      "provenance": [f"{rname.lower()} of {base_id}, which keeps the overall ranking; the sources about this round "
                                     f"moved here from {base_id} ({RULING})"]})
        if base.get("sites"):
            entry["sites"] = base["sites"]
        series.setdefault(ser, {"series": {"id": ser, "name": f"{series_name}, {rname}", "tier": tier, "region": region,
                                           "naming": "season-start"}, "contests": []})["contests"].append(entry)
        made[n] = cid
    if made:
        base.pop("problems", None)
        line = (f"the rounds are contests of their own: {', '.join(made.values())}; this entry is the event and its overall "
                f"ranking, with no problem set of its own ({RULING})")
        if line not in base.setdefault("provenance", []):
            base["provenance"].append(line)
    return made


def main() -> int:
    data = yaml.safe_load((ROOT / "data" / "rounds-and-texas-2026-12-09.yaml").read_text())
    series = load_series()
    touched = set()

    # ---- Croatia 2014
    made = split(series, "croatia", "croatia-2014", [
        (1, "2014-10-19", "Round 1", lambda s: "rezultati1.php" in s["url"] or "prvi_krug" in s["url"]),
        (2, "2014-10-26", "Round 2", lambda s: "rezultati2.php" in s["url"] or "drugi_krug" in s["url"]),
    ], "ICPC Croatian Programming Contest", "subregional", "Europe")
    if made:
        touched |= {"croatia", "croatia-round-1", "croatia-round-2"}
        old = yaml.safe_load((PS / "croatia-2014.yaml").read_text())
        rows = {p["id"]: p for p in old["problems"]}
        for n, cid in made.items():
            letters = old["contests"][0]["divisions"][f"Round {n}"]
            doc = {"id": cid, "count": len(letters), "contests": [{"contest": cid, "letters": letters}],
                   "problems": [rows[i] for i in letters.values()],
                   "provenance": [f"round {n} of the set croatia-2014, which listed both rounds as one set of 18; "
                                  f"problem ids and letters unchanged ({RULING})"]}
            (PS / f"{cid}.yaml").write_text(dump_set(doc))
        retire("croatia-2014")

    # ---- Urals 2003
    def day(k):
        return lambda s: (f"day{k}" in s["url"] or f"results{k}.html" in s["url"] or f"problems{k}.pdf" in s["url"])
    made = split(series, "urals", "urals-2003", [
        (1, "2003-04-23", "Round 1", day(1)), (2, "2003-04-25", "Round 2", day(2)),
    ], "ICPC Ural Regional Contest", "subregional", "Northern Eurasia")
    if made:
        touched |= {"urals", "urals-round-1", "urals-round-2"}
        for n, cid in made.items():
            rows = data[cid]
            doc = {"id": cid, "count": 8, "contests": [{"contest": cid, "letters": {r["label"]: pid(r["uuid"]) for r in rows}}],
                   "problems": [{"id": pid(r["uuid"]), "uuid": r["uuid"], "name": r["name"], "short_name": r["short_name"]} for r in rows],
                   "provenance": [f"problems and letters read off icpc-problem-archive/{cid}/status.yaml (letters A-H are the statement's "
                                  f"numbers 1-8); new UUIDs; the round had 8 problems ({RULING})"]}
            if len(rows) < 8:
                doc["complete"] = False
            (PS / f"{cid}.yaml").write_text(dump_set(doc))
        retire("urals-2003")

    for s in sorted(touched):
        dump_series(s, series[s], TOOL)

    # ---- Texas 1974
    reg_f = ROOT / "registry" / "non-mainline.yaml"
    text = reg_f.read_text()
    if "- id: texas-1974\n" not in text:
        entry = [{"id": "texas-1974", "name": "Texas Regional Programming Contest 1974", "cms_ids": [], "sources": [],
                  "problems": {"set": "texas-1974"},
                  "reason": "before the ICPC's first finals (1977), so outside the advancement hierarchy (ruling 2026-12-09); the "
                            "problem archive filed its five problems as 'wf-1974', but their packages name the contest: "
                            "Texas Regional Programming Contest 1974"}]
        body = yaml.dump(entry, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100)
        reg_f.write_text(text.rstrip("\n") + "\n" + body)
        rows = data["texas-1974"]
        doc = {"id": "texas-1974", "count": len(rows), "letters": "unknown", "contests": [{"contest": "texas-1974"}],
               "problems": [{"id": pid(r["uuid"]), "uuid": r["uuid"], "name": r["name"], "short_name": r["short_name"]} for r in rows],
               "provenance": ["five problems with the UUIDs of the packages in icpc-problem-archive/texas-1974 (the repo was "
                              "wf-1974 until 2026-12-09); letters not known"]}
        (PS / "texas-1974.yaml").write_text(dump_set(doc))
    print("series changed:", sorted(touched))
    return 0


if __name__ == "__main__":
    sys.exit(main())
