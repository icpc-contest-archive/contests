#!/usr/bin/env python3
"""Five problem sets of the ACM Hong Kong Chapter's contest, found through the chapter's pages of 2017 and 2019, which
link the problem sets of past contests (2026-12-12). The sets of 2003, 2015, 2016, 2017 and 2018 are PDFs in the
Wayback Machine; each cover names the contest, its day and its venue. They are held in
icpc-problem-archive/statement-only. Day, place and name of the five contests come from the covers.

The same list links `problem00.pdf`, which is the Hong Kong regional's set of 28 October 2000 (already held as
hong-kong-2000), and PostScript sets for 2001 and 2002 that the Wayback Machine does not seem to hold.

Idempotent. Usage: python3 tools/apply_followups_2026_12_12f.py [--write]
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_rulings_2026_12_12 import make_set, reorder  # noqa: E402
from catalogue import Dumper, add_source, dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_followups_2026_12_12f.py"
DAY = "2026-12-12"
MARK = f"({TOOL})"
NODES = [("hk-hong-kong-hku", "The University of Hong Kong"), ("hk-hong-kong-polyu", "The Hong Kong Polytechnic University")]
CYBER = [{"location": "hk-hong-kong", "name": "Cyberport, Pokfulam"}]
ED = {  # year: (url, as_of, name on the cover, date, location text, sites, labels, titles)
    2003: ("http://acmhk.cse.ust.hk/docs/acmhk_cpc_qestions_03.pdf", "20170611164407",
           "Association for Computing Machinery Hong Kong Chapter Collegiate Programming Contest 2003", "2003-06-24",
           "The University of Hong Kong", [{"location": "hk-hong-kong-hku"}], "123456",
           ["Computing Determinant", "Filling Hexagons", "Drawing Dendrograms", "Trading Game", "Rolling Slab",
            "Strategic Position of a Supermarket"]),
    2015: ("http://acmhk.cs.cityu.edu.hk/2015_problems.pdf", "20190728103438",
           "ACM Collegiate Programming Contest 2015 (Hong Kong)", "2015-06-13", "The Hong Kong Polytechnic University",
           [{"location": "hk-hong-kong-polyu"}], "ABCDEFG",
           ["Sorting Text, Sorting Numbers", "N-Credible Mazes", "Frame Stacking", "Octal Fractions", "Say a Password",
            "Hex Miner", "The Future Keyboard"]),
    2016: ("http://acmhk.cs.cityu.edu.hk/2016_problems.pdf", "20190728103544",
           "ACM Collegiate Programming Contest 2016 (Hong Kong)", "2016-06-18", "Cyberport, Pokfulam, Hong Kong", CYBER,
           "ABCDEFG", ["Longest Run on a Snowboard", "Package Boxes", "Running Player", "Run-Length Coding",
                       "Coin Changes", "Word Blocks", "City Planning"]),
    2017: ("http://acmhk.cs.cityu.edu.hk/2017_problems.pdf", "20180614030126",
           "ACM Collegiate Programming Contest 2017 (Hong Kong)", "2017-06-24", "Cyberport, Pokfulam, Hong Kong", CYBER,
           "ABCDEFG", ["Berth Allocation", "Electric Vehicle Routing", "Robot Rescue", "Cake Cutting Game",
                       "Sculpture Recovery", "Perspective", "Pointer"]),
    2018: ("http://acmhk.cs.cityu.edu.hk/2018_problems.pdf", "20231129194305",
           "ACM Collegiate Programming Contest 2018 (Hong Kong)", "2018-06-23", "City University of Hong Kong",
           [{"location": "hk-hong-kong-cityu"}], "ABCDEFG",
           ["Area Estimation", "Box Puzzle", "Chess with Only Pawns", "Destroying Squares", "Egg Collection",
            "Focus on Recovery", "Golden Sequence"]),
}


def the_set(y: int) -> dict:
    url, ts, name, date, _loc, _sites, labels, titles = ED[y]
    caps = " (the cover page and headings give the titles in capitals)" if y in (2015, 2016) else ""
    return make_set(f"hong-kong-chapter-{y}", f"hong-kong-chapter-{y}", list(zip(labels, titles)), [
        f"labels and titles read from the organisers' problem set, headed '{name}' ({url}, Wayback {ts}){caps}; "
        f"held as icpc-problem-archive/statement-only/hong-kong-chapter-{y}.pdf ({TOOL})"])


def main() -> int:
    write = "--write" in sys.argv
    series = load_series()
    hk = series["hong-kong-chapter"]
    log = []
    for i, c in enumerate(hk["contests"]):
        y = int(c["id"][-4:])
        if y not in ED or any(MARK in p for p in c.get("provenance") or []):
            continue
        url, ts, name, date, loc, sites, _labels, _titles = ED[y]
        c.update(name=name, date=date, location=loc, sites=sites, problems={"set": c["id"]})
        add_source(c, url, "problemset", as_of=ts, contains=["statement"])
        c["provenance"] = [p for p in c["provenance"] if p != "date and host are not known"]
        c["provenance"].append(
            f"name, date and place from the cover of the contest's problem set ({url}, Wayback {ts}, read {DAY}); the "
            f"chapter's contest pages of 2017 and 2019 link it among the problem sets of past contests {MARK}")
        hk["contests"][i] = reorder(c)
        log.append(c["id"])
    lp = ROOT / "locations.yaml"
    text = lp.read_text()
    ldoc = yaml.safe_load(text)
    L = ldoc["locations"]
    ids = {n["id"] for n in L}
    nodes = [n for n in NODES if n[0] not in ids]
    sets = [the_set(y) for y in ED if not (ROOT / "problemsets" / f"hong-kong-chapter-{y}.yaml").exists()]
    print(len(log), "contests:", ", ".join(log), f"| {len(nodes)} nodes | {len(sets)} sets")
    if not write:
        return 0
    for nid, nm in nodes:
        sib = [i for i, n in enumerate(L) if n.get("parent") == "hk-hong-kong"]
        at = next((i for i in sib if L[i]["id"] > nid), sib[-1] + 1)
        L.insert(at, {"id": nid, "name": nm, "type": "institution", "parent": "hk-hong-kong"})
    if nodes:
        hdr = "".join(l for l in text.splitlines(True) if l.startswith("#"))
        lp.write_text(hdr + yaml.dump(ldoc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100))
    for s in sets:
        (ROOT / "problemsets" / f"{s['id']}.yaml").write_text(dump_set(s))
    if log:
        dump_series("hong-kong-chapter", hk, TOOL)
    print("written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
