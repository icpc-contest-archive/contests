#!/usr/bin/env python3
"""Ruling of 2026-12-09 (Fredrik) on the Gran Premio de Centroamérica: one contest a year.

The rounds of the Gran Premio de Centroamérica are the rounds of the Gran Premio de México, sat by Central
American teams at the same time on the same problems (the region's rules for 2026/27: four dates "coordinated
with the Gran Premio México"). gran-premio-centroamerica-<year> is the Central American ranking over those
rounds and has no problem set of its own.

- It leaves the Brazilian first-phase sets it was a member of (2020 to 2025); the member is México's round.
  Its copy of the booklet source goes to México's round if that round does not cite it yet (2022, 2023).
  For 2023 this makes gran-premio-mexico-repechaje-2023 the member of brazil-first-phase-2023.
- It takes the date of the year's last round, and a note names the round contests; they name it back.
- 2025: Centroamérica also counted the UTP Open of 17 May 2025 as a round (a note).
- The region's rules for 2026/27 (Reglamento2026.pdf) become a `report` source of
  gran-premio-centroamerica-2026 and central-america-2026.

A second run changes nothing.

    python3 tools/apply_gran_premio_centroamerica_2026_12_09.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_gran_premio_centroamerica_2026_12_09.py"
PS = ROOT / "problemsets"
CA, MX = "gran-premio-centroamerica", "gran-premio-mexico"
ROUNDS = [f"{MX}-round-{n}" for n in (1, 2, 3, 4)] + [f"{MX}-repechaje"]
RULING = "ruling of 2026-12-09: the Gran Premio de Centroamérica is one contest a year"
RULES = "http://icpccentroamerica.org/wp-content/uploads/2026/04/Reglamento2026.pdf"
SITE = "https://icpccentroamerica.org/"
BRAZIL_URLS = ("maratona.sbc.org.br", "scorelatam.naquadah.com.br/subbr")
EXTRA = {
    "2025": "by the region's site (read 2026-12-09, and Wayback copies of 2025-07-10 and 2025-12-05) its rounds of 2025 were "
            "3 May (México's round 1), 17 May (the UTP Open, not a round of México's), 21 June (México's round 2, moved "
            "from 31 May), 23 August (México's round 3) and the repechaje of 13 September (the Brazilian first phase)",
    "2026": "by the region's rules for 2026/27 its rounds of 2026 are four dates 'coordinated with the Gran Premio México': "
            "18 April, 16 May, 29 August and the repechaje of 12 September",
}


def main() -> int:
    series = load_series()
    touched = set()
    for c in series[CA]["contests"]:
        year = c["id"][-4:]
        line_key = f"({RULING})"
        if any(line_key in p for p in c.get("provenance") or []):
            continue
        rounds = [(s, r) for s in ROUNDS for r in series[s]["contests"] if r["id"].endswith(year)]
        names = ", ".join(r["id"] for _, r in rounds)
        # the Brazilian booklet: México's round is the member
        sid = (c.get("problems") or {}).get("set")
        booklet = [s for s in c["sources"] if any(k in s["url"] for k in BRAZIL_URLS)]
        c["sources"] = [s for s in c["sources"] if s not in booklet]
        if sid:
            f = PS / f"{sid}.yaml"
            doc = yaml.safe_load(f.read_text())
            member = next((r for _, r in rounds if (r.get("problems") or {}).get("set") == sid), None)
            how = f"member {c['id']} removed: its rounds are México's, and {{}} is the member ({RULING})"
            if member is None:
                ser, member = next((s, r) for s, r in rounds if s.endswith("repechaje"))
                member["problems"] = {"set": sid}
                member.setdefault("provenance", []).append(
                    f"member of {sid} in place of {c['id']}, whose booklet source was for the round of this date; that the "
                    f"repechaje of México and the round of Centroamérica were one sitting follows from the ruling, it is not "
                    f"confirmed by a page of 2023 ({RULING})")
                for m in doc["contests"]:
                    if m["contest"] == c["id"]:
                        m["contest"] = member["id"]
            else:
                doc["contests"] = [m for m in doc["contests"] if m["contest"] != c["id"]]
            doc["provenance"].append(how.format(member["id"]))
            f.write_text(dump_set(doc))
            for s in booklet:
                if not any(x["url"] == s["url"] for x in member["sources"]):
                    s.pop("scope", None)
                    member["sources"].append(s)
            c.pop("problems")
        last = max((r["date"] for _, r in rounds if r.get("date")), default=None)
        was = c.get("date")
        new = {}
        for k, v in c.items():
            if k == "date":
                continue
            new[k] = v
            if k == "name" and last:
                new["date"] = last
        c.clear()
        c.update(new)
        prov = c.pop("provenance", [])
        prov.append(f"its rounds are the rounds of the Gran Premio de México of {year} ({names}), sat by Central American teams; "
                    f"this entry is the Central American ranking over them and has no problem set of its own {line_key}")
        if last:
            prov.append(f"date {last} is the last round's; it was {was}")
        if year in EXTRA:
            prov.append(EXTRA[year])
        c["provenance"] = prov
        for s, r in rounds:
            r.setdefault("provenance", []).append(f"also a round of {c['id']}, the Central American ranking ({RULING})")
            touched.add(s)
        touched.add(CA)
    src = {"url": RULES, "roles": ["report"], "url_state": "live", "url_checked": "2026-12-09",
           "note": "the region's rules for 2026/27, 'Reglas de ICPC Centroamérica 2026/27' (PDF, in Spanish), linked from "
                   "https://icpccentroamerica.org/reglamento-2/: registration, eligibility, how the Gran Premio de Centroamérica "
                   "qualifies teams to the regional, and its four dates; read 2026-12-09, no copy held yet"}
    for ser, cid in ((CA, f"{CA}-2026"), ("central-america", "central-america-2026")):
        c = next(x for x in series[ser]["contests"] if x["id"] == cid)
        if not any(s["url"] == RULES for s in c.get("sources") or []):
            c.setdefault("sources", []).append(dict(src))
            touched.add(ser)
    for s in sorted(touched):
        dump_series(s, series[s], TOOL)
    print("series changed:", sorted(touched))
    return 0


if __name__ == "__main__":
    sys.exit(main())
