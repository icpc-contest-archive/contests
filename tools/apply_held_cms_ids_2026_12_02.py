#!/usr/bin/env python3
"""The 14 CMS ids held back from the triage merge of 2026-11-24 (ruling of 2026-12-02).

  - ten rounds enter registry/cms-triage.yaml as `preliminary`, two empty records of finished seasons
    as `cancelled`; all leave registry/cms-triage-proposed.yaml
  - CMS 933 becomes tap-2011, CMS 9939 becomes transcaucasia-2000 (new series)

Text edits for the registry (its file is never re-dumped). Run once from the contests repo root.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402

NOTE = "ruling of 2026-12-02 (held back 2026-11-24: proposed structural, its siblings are filed as rounds)"
ROWS = {  # cms id: (reason, name, date, why)
    8851: ("preliminary", "The 2024 ICPC Egyptian Seniors Qualification Programming Contest", "2024-07-22", "a qualification round with 23 teams"),
    9320: ("preliminary", "The 2025 ICPC Egyptian Seniors Qualification Programming Contest", "2025-08-08", "a qualification round with 15 teams"),
    9760: ("preliminary", "The 2026 ICPC Egyptian Seniors Qualification Programming Contest", "2026-08-14", "a qualification round with 30 teams"),
    9761: ("preliminary", "The 2027 ICPC Egyptian Seniors Qualification Programming Contest", None, "a round of a season still to come, no teams yet"),
    9742: ("preliminary", "The 2027 ICPC Egyptian Qualifications Round", None, "a round of a season still to come, no teams yet"),
    9733: ("preliminary", "The 2026 ICPC ECPC Qualifications Collegiate Programming Contest Day 10", None, "a qualification day of the running season, no teams yet"),
    9737: ("preliminary", "The 2026 ICPC ECPC Qualifications Collegiate Programming Contest Day 9", None, "a qualification day of the running season, no teams yet"),
    9703: ("preliminary", "The 2026 ICPC Saudi Qualification TWO Collegiate Programming Individual Online Contest", None, "a round of the running season, no teams yet"),
    9704: ("preliminary", "The 2026 ICPC Saudi Qualification ONE Collegiate Programming Individual Online Contest", None, "a round of the running season, no teams yet"),
    9659: ("preliminary", "The 2026 ICPC Asia Dhaka Online Preliminary Mock Contest", None, "a round inside the online preliminary, as 9242 of 2025"),
    5648: ("cancelled", "The 2022 ICPC Asia Kanpur Preliminary Contest", "2022-09-04", "an empty record of a finished season (0 teams); the preliminary of 2022 is CMS 6423"),
    9288: ("cancelled", "The 2025 ICPC Saudi Team Formation Collegiate Programming Individual Online Contest", None, "an empty record of a finished season (0 teams, no date)"),
}


def row_text(cid: int) -> str:
    reason, name, date, why = ROWS[cid]
    out = [f"- cms_id: {cid}", f"  reason: {reason}", f'  name: "{name}"']
    if date:
        out.append(f"  date: '{date}'")
    out.append(f'  reason_note: "{NOTE}: {why}"')
    return "\n".join(out) + "\n"


def main() -> int:
    p = ROOT / "registry" / "cms-triage.yaml"
    t = p.read_text()
    blocks = re.split(r"(?m)(?=^- cms_id: \d+$)", t)
    head, rows = blocks[0], blocks[1:]
    have = {int(re.match(r"- cms_id: (\d+)", b).group(1)) for b in rows}
    assert not (have & set(ROWS) | have & {933, 9939}), have & (set(ROWS) | {933, 9939})
    for cid in ROWS:
        rows.append(row_text(cid))
    # the file's tail (anything after the last row that is not a row) stays with its row: sort only when it is plain rows
    key = lambda b: int(re.match(r"- cms_id: (\d+)", b).group(1))  # noqa: E731
    in_order = [key(b) for b in rows[:-len(ROWS)]]
    if in_order == sorted(in_order):
        rows.sort(key=key)
    p.write_text(head + "".join(rows))
    q = ROOT / "registry" / "cms-triage-proposed.yaml"
    t = q.read_text()
    blocks = re.split(r"(?m)(?=^- cms_id: \d+$)", t)
    gone = set(ROWS) | {933}
    kept = [b for b in blocks[1:] if int(re.match(r"- cms_id: (\d+)", b).group(1)) not in gone]
    print(f"proposed: {len(blocks) - 1 - len(kept)} rows removed, {len(kept)} left")
    q.write_text(blocks[0] + "".join(kept))

    ser = load_series()
    tap = ser["tap"]
    assert tap["contests"][0]["id"] == "tap-2012"
    tap["contests"].insert(0, {
        "id": "tap-2011", "season": 2012, "name": "The 2011 Argentina Preliminary Contest", "date": "2011-09-24",
        "cms_ids": [933], "parent": "south-america-south-2011", "next": "tap-2012",
        "sources": [{"url": "https://icpc.global/regionals/finder/Argentina-Preliminary-2012/standings", "roles": ["standings"]}],
        "provenance": [
            "name, date and CMS id 933 from the ICPC CMS record, which sits under the 2011 South America/South regional like the "
            "Bolivian preliminary of the same day (ruling of 2026-12-02; the id had been held back from the triage merge of 2026-11-24)",
            "inferred: that this is the first Torneo Argentino de Programación rests on the announcement of the 2013 tournament, "
            "which calls it the third edition (https://alejolp.blogspot.com/2013/07/3er-torneo-argentino-de-programacion.html); "
            "no page we hold names the 2011 contest so",
        ]})
    dump_series("tap", tap, "apply_held_cms_ids_2026_12_02.py")
    doc = {"series": {"id": "transcaucasia", "name": "ACM Transcaucasian Subregional Contest", "tier": "subregional",
                      "region": "Northern Eurasia", "naming": "season-start"},
           "contests": [{
               "id": "transcaucasia-2000", "season": 2001, "name": "2000 ACM Transcaucasian Subregional Contest",
               "location": "Georgian Technical University, Tbilisi", "cms_ids": [9939],
               "sites": [{"location": "ge-tbilisi-gtu"}], "parent": "neerc-2000",
               "sources": [
                   {"url": "http://icpc.baylor.edu/past/icpc2001/regionals/ViewRegionalStandings.asp?ContestID=453", "roles": ["teams"],
                    "scope": "Transcaucasian group", "as_of": "20011222222745"},
                   {"url": "http://neerc.ifmo.ru/information/about.html", "roles": ["report"], "as_of": "20041221032446"},
               ],
               "provenance": [
                   "cms id 9939 ('The 2000 ACM Transcaucasian Subregional Contest', a record with no teams) is the ninth subregional "
                   "record of the 2000 Northeastern Europe regional; the other eight are contests of the catalogue (ruling of 2026-12-02)",
                   "the regional's standings page on icpc.baylor.edu lists 17 teams under 'Preliminary Site: Transcaucasian group' "
                   "(Georgian Technical University 4, Tbilisi State University 4, SEUA 2, Yerevan State University 2, Batumi 2, "
                   "Kutaisi 2, Tbilisi State Pedagogical University 1); it gives no results of the subregional",
                   "location from the regional's own site (About page, snapshot of 2004-12-21): 'In the season 2000/2001 new "
                   "Transcaucasian group was set up which central site is in Tbilisi at Georgian Technical University'",
                   "the date of the contest is not known",
               ]}]}
    ser["transcaucasia"] = doc
    dump_series("transcaucasia", doc, "apply_held_cms_ids_2026_12_02.py")
    print("registry rows added:", len(ROWS), "| tap-2011 and transcaucasia-2000 created")
    return 0


if __name__ == "__main__":
    sys.exit(main())
