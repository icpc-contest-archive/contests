#!/usr/bin/env python3
"""Venues assumed from the editions around a gap (Fredrik, 2026-12-31: "Yes" to filling a city where the same institution hosted both
before and after the gap, marked unconfirmed, and to leaving a city alone where the host changed).

Within one series, a physical site known only to its city gets the institution that hosted that city in the nearest earlier and the
nearest later edition with a known venue, when it is the same one and the only one in both. Venues that are themselves assumed
(`unconfirmed: [place]`) are no evidence. A contest with a single site is a regional that can move every year, so it needs more:
either no other institution was ever known in that city for the series (three editions or more), or the two editions are at most four
years apart and no other host is known within five years of the gap.
Never: editions of 2020 and 2021 (the pandemic; teams may have competed from home), the German contest (its own ruling), NEERC's
subregion groups, north-russia and moscow-2014 to 2016 (their own pages name two or three hosts in the city), a contest with two
unplaced sites in one city.
A second run changes nothing.
"""
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_facts_run7_2026_12_11 import add_line  # noqa: E402
from catalogue import dump_series, load_locations, load_series  # noqa: E402

DAY = "2026-12-31"
SKIP_SERIES = {"germany", "neerc", "north-russia"}
SKIP = {"moscow-2014", "moscow-2015", "moscow-2016"}
ASSUMED = "venues assumed, not read: "
READ = {  # the edition's own page names the host: a fact, not an assumption
    "armenia-2025": "NERC's page of the subregion: 'Host University: Yerevan State University'",
    "central-russia-2001": "NEERC's page of the subregion: 'Host university: Rybinsk SAAT'",
}


def main() -> int:
    series = load_series()
    node = load_locations()
    filled, contests, touched = 0, 0, set()
    for sid, d in series.items():
        if sid in SKIP_SERIES:
            continue
        known = defaultdict(lambda: defaultdict(set))   # city -> (date, contest) -> institutions
        for c in d["contests"]:
            assumed = " ".join(x for x in c.get("provenance") or [] if x.startswith(ASSUMED))
            if "place" in (c.get("unconfirmed") or []) and not assumed:
                continue
            for s in c.get("sites") or []:
                n = node.get(s.get("location"))
                if n and n["name"] + " (" not in assumed and not s.get("type") and n["type"] == "institution":
                    known[n["parent"]][(str(c.get("date") or c["id"][-4:]), c["id"])].add(n["id"])
        for c in d["contests"]:
            when = str(c.get("date") or c["id"][-4:])
            if c["id"] in SKIP or c["id"][-4:] in ("2020", "2021") or "2020-03" <= when < "2022":
                continue
            phys = [s for s in c.get("sites") or [] if not s.get("type")]
            hit = []
            for s in phys:
                city = s.get("location")
                if city not in known or node[city]["type"] != "city" or sum(x.get("location") == city for x in phys) > 1:
                    continue
                k = known[city]
                before, after = [x for x in k if x[0] < when], [x for x in k if x[0] > when]
                if not before or not after or any(x[1] == c["id"] for x in k):
                    continue
                a, b = max(before), min(after)
                if k[a] != k[b] or len(k[a]) != 1:
                    continue
                to = next(iter(k[a]))
                y, ya, yb = int(when[:4]), int(a[0][:4]), int(b[0][:4])
                if len(phys) == 1:
                    sole = len(k) >= 3 and all(v == {to} for v in k.values())
                    near = yb - ya <= 4 and all(v == {to} for x, v in k.items() if ya - 5 <= int(x[0][:4]) <= yb + 5)
                    if not (sole or near):
                        continue
                s["location"] = to
                hit.append(f"{node[to]['name']} ({a[1]} and {b[1]})")
            if hit and c["id"] in READ:
                add_line(c, f"venue {hit[0].split(' (')[0]}: read from the held copy of the contest's website, {READ[c['id']]} ({DAY})")
            elif hit:
                c["unconfirmed"] = sorted({*(c.get("unconfirmed") or []), "place"})
                add_line(c, ASSUMED + "the same institution hosted the city in the nearest earlier and later editions "
                            f"with a known venue (Fredrik, {DAY}): {'; '.join(hit)}")
            if hit:
                filled += len(hit)
                contests += 1
                touched.add(sid)
    for sid in sorted(touched):
        dump_series(sid, series[sid], Path(__file__).name)
    print(filled, "sites in", contests, "contests;", len(touched), "series")
    return 0


if __name__ == "__main__":
    sys.exit(main())
