#!/usr/bin/env python3
"""Ruling of 2026-12-10 (Fredrik, option A): the Gran Premio de México y Centroamérica 2015 had seven qualifying
rounds, not four.

The series' page "Fechas para 2015" lists, besides Gran Premio Fase I-IV, three more qualifying contests:
Premio Fase I (9 May 2015, the CUCEI 2015 programming contest), Torneo Fase I (22 August 2015, CCPL Round 9)
and Premio Fase II (10 October 2015, ACM ICPC in ESCOM IPN 2015). They become round contests of
gran-premio-mexico-2015 in three new series, each with a set from QOJ's copy of it. QOJ's "UTP Open" of 2015
becomes the set of round 1 (Gran Premio Fase I, RPC's third round on 11 April 2015): inferred, since in 2016
and 2017 the UTP Open was RPC's third round; the page does not name it.

Data: data/qoj-gran-premio-2026-12-09.json. A second run changes nothing.

    python3 tools/apply_gran_premio_2015_2026_12_10.py
"""
from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_gran_premio_lists_2026_12_09 import pid, plain, short  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_gran_premio_2015_2026_12_10.py"
PS = ROOT / "problemsets"
PAGE = "https://eventos.iteso.mx/acm/primera-fase-gran-premio-de-mexico-centroamerica/tipos-de-concursos/fechas-para-2015/"
RULING = "ruling of 2026-12-10: the seven qualifying rounds of 2015 are contests"
EVENT = "gran-premio-mexico-2015"
# series, round name, date, host, QOJ contest
NEW = [("gran-premio-mexico-premio-1", "Premio Fase I", "2015-05-09", "the CUCEI 2015 programming contest (Concurso de Programación CUCEI 2015, formerly CUCEI DivecFest Programming Contest)", 4821),
       ("gran-premio-mexico-torneo-1", "Torneo Fase I", "2015-08-22", "CCPL Round 9 (Colombian Collegiate Programming League)", 4822),
       ("gran-premio-mexico-premio-2", "Premio Fase II", "2015-10-10", "ACM ICPC in ESCOM IPN 2015", 4823)]


def main() -> int:
    qoj = {int(c["id"]): c for c in json.loads((ROOT / "data" / "qoj-gran-premio-2026-12-09.json").read_text())["contests"]}
    series = load_series()
    ev = next(c for c in series["gran-premio-mexico"]["contests"] if c["id"] == EVENT)
    touched = set()
    todo = [(f"{s}-2015", s, q) for s, _, _, _, q in NEW] + [("gran-premio-mexico-round-1-2015", "gran-premio-mexico-round-1", 4820)]
    for s, rname, date, host, q in NEW:
        cid = f"{s}-2015"
        if s not in series:
            series[s] = {"series": {"id": s, "name": f"ICPC Gran Premio de México, {rname}", "tier": "subregional",
                                    "region": "Latin America", "naming": "season-start"}, "contests": []}
        if not any(c["id"] == cid for c in series[s]["contests"]):
            series[s]["contests"].append({
                "id": cid, "season": ev["season"], "name": f"{ev['name']}, {rname}", "date": date, "cms_ids": [],
                "parent": EVENT, "sources": [],
                "provenance": [f"{rname} of {EVENT}, a qualifying round on the series' page for 2015 ({PAGE}), which also gives "
                               f"its date; {EVENT} keeps the overall ranking ({RULING})",
                               f"the round was {host}, by the series' page"]})
            touched |= {s}
    for cid, s, q in todo:
        c = next(x for x in series[s]["contests"] if x["id"] == cid)
        if (c.get("problems") or {}).get("set"):
            continue
        d = qoj[q]
        url = f"https://qoj.ac/contest/{q}"
        if not any(x["url"] == url for x in c.get("sources") or []):
            c.setdefault("sources", []).append({"url": url, "roles": ["problemset"], "contains": ["names"], "judge": "qoj",
                                                "note": f"QOJ's contest '{d['name']}', read in a signed-in browser 2026-12-09"})
        plist, letmap = [], {}
        for p in d["problems"]:
            L, title, n = p["cells"][0], plain(p["name"]), p["href"].rsplit("/", 1)[1]
            u = str(uuid.uuid4())
            plist.append({"id": pid(u), "uuid": u, "name": title, "short_name": short(title),
                          "judges": [{"judge": "qoj", "url": f"https://qoj.ac/problem/{n}", "id": n}]})
            letmap[L] = plist[-1]["id"]
        if len({p["short_name"] for p in plist}) != len(plist):
            raise SystemExit(f"{cid}: short names clash")
        (PS / f"{cid}.yaml").write_text(dump_set({
            "id": cid, "count": len(plist), "statement": "none", "data": "none", "solutions": "none", "package": "none",
            "contests": [{"contest": cid, "letters": letmap}], "problems": plist,
            "provenance": [f"problems, letters and titles from QOJ's contest {q} ('{d['name']}'), read in a signed-in browser "
                           f"2026-12-09; titles as QOJ prints them, short names made from them; new UUIDs ({RULING})"]}))
        c["provenance"] = [p.replace("; that contest's problems are not in the catalogue", "") for p in c.get("provenance") or []]
        if cid.startswith("gran-premio-mexico-round-1"):
            c["provenance"].append("problem set: QOJ's 'UTP Open' of 2015 (contest 4820), taken to be this round: the round was RPC's "
                                   "third round, and in 2016 and 2017 RPC's third round was the UTP Open; the series' page does not "
                                   f"name the UTP Open for 2015, so this is inferred ({RULING})")
        else:
            c["provenance"].append(f"problem set {cid}: its problems as QOJ's contest {q} ('{d['name']}') lists them (2026-12-09)")
        c["problems"] = {"set": cid}
        touched.add(s)
    line = (f"seven qualifying rounds in 2015: gran-premio-mexico-round-1-2015 to -round-4-2015 (Gran Premio Fase I-IV), "
            f"gran-premio-mexico-premio-1-2015, gran-premio-mexico-torneo-1-2015 and gran-premio-mexico-premio-2-2015, "
            f"by the series' page ({RULING})")
    if line not in ev["provenance"]:
        ev["provenance"].append(line)
        touched.add("gran-premio-mexico")
    for s in sorted(touched):
        dump_series(s, series[s], TOOL)
    print("series changed:", sorted(touched))
    return 0


if __name__ == "__main__":
    sys.exit(main())
