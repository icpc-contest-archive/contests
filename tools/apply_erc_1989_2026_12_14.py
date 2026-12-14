#!/usr/bin/env python3
"""erc-1989's problem set is the nine problems of its dated hand-out (Fredrik, 2026-12-14: "Yes." to making the nine
problems of the dated hand-out the set and moving Delft's four elsewhere).

The hand-out is a scan in Bill Poucher's papers (ICPC history project,
sources/bills-archive/lidia-bin-scans/1505_Bin3_ContainerEEE_0006): 18 pages, every problem headed "1989-90 ACM
Scholastic Programming Contest, European Regional Finals, December 2, 1989", problems A to I. The newspaper item
already cited has nine problems in six hours.

The four problems held as the set until now come from Delft's file headed "November 10, 1989": the day of the
preliminary round at Eindhoven University of Technology, which had five tasks (Cursor, 24 November 1989). They
become the set of a registry contest, eindhoven-preliminary-1989, with the two sources that were theirs.

Idempotent. Usage: python3 tools/apply_erc_1989_2026_12_14.py [--write]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_rulings_2026_12_12 import make_set, reorder  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_erc_1989_2026_12_14.py"
MARK = f"({TOOL})"
NEW = "eindhoven-preliminary-1989"
SCAN = "1505_Bin3_ContainerEEE_0006"
DELFT = "https://chipcie.wisv.ch/archive/1989/nwercpc/problemset.pdf"
LA = "https://icpcarchive.ecs.baylor.edu/index.php?option=com_onlinejudge&Itemid=8&category=442"
CURSOR = "https://www.cursor.tue.nl/fileadmin/user_upload/magazine/jaargangen/32/nl/14.pdf"
NINE = [("A", "Cube painting"), ("B", "Game"), ("C", "Correct Move"), ("D", "Quirksome Squares"),
        ("E", "Palinwords"), ("F", "Mirror Maze"), ("G", "Software Allocation"), ("H", "Il Gioco dell'X"),
        ("I", "The Window Property")]
REASON = ("a university's own preliminary round, outside the advancement hierarchy: the round held at Eindhoven "
          "University of Technology on 10 November 1989 ahead of the European final of 2 December, which the "
          f"university's weekly reports with five tasks (Cursor, 24 November 1989, {CURSOR}). The four problems of "
          "Delft's file headed 'November 10, 1989' are taken to be that round's: the file calls itself 'European "
          "Regional Finals', and nothing held says in as many words which contest it was. They were the catalogue's "
          f"erc-1989 set until 2026-12-14 (Fredrik: 'Yes.') {MARK}")


def uva_rows():
    crawl = json.load(open(ROOT.parent / "_hunt/uva-2026-12-12/crawl.json"))["problems"]
    norm = lambda t: re.sub(r"[^a-z0-9]", "", (t or "").lower())  # noqa: E731
    by = {}
    for n, v in crawl.items():
        by.setdefault(norm(v["title"]), []).append((n, v))
    out = {}
    for _, name in NINE:
        hits = by.get(norm(name), [])
        if len(hits) == 1 and 253 <= int(hits[0][0]) <= 261:
            n, v = hits[0]
            out[name] = {"judge": "uva",
                         "url": "https://onlinejudge.org/index.php?option=com_onlinejudge&Itemid=8&page=show_problem"
                                f"&problem={v['id']}",
                         "id": n, "statement_url": f"https://onlinejudge.org/external/{int(n) // 100}/p{n}.pdf"}
    return out


def move_descriptions(write: bool) -> int:
    """The readings of the two moved sources go with them (the copies stay under erc/erc-1989 in the archive)."""
    src = ROOT / "data" / "source-descriptions" / "erc" / "erc-1989.yaml"
    dst = ROOT / "data" / "source-descriptions" / "eindhoven-preliminary" / f"{NEW}.yaml"
    head, *rest = re.split(r"(?m)^(?=- url: )", src.read_text())
    go = [b for b in rest if b.split("\n", 1)[0][7:] in (DELFT, LA)]
    if not go:
        return 0
    if write:
        keep = [b for b in rest if b not in go]
        src.write_text(head + "".join(keep))
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(head.replace("contest: erc-1989", f"contest: {NEW}") + "".join(go))
    return len(go)


def main() -> int:
    write = "--write" in sys.argv
    p_old = ROOT / "problemsets" / "erc-1989.yaml"
    p_new = ROOT / "problemsets" / f"{NEW}.yaml"
    old = yaml.safe_load(p_old.read_text())
    if any(MARK in x for x in old.get("provenance") or []):
        print(f"{move_descriptions(write)} changes")
        return 0
    assert [r["name"] for r in old["problems"]][0] == "Multiplying by Rotation", "erc-1989 is not the set expected"
    # the four move, keeping their problem ids and judge links
    four = dict(old)
    four["id"] = NEW
    four["repo"] = f"icpc-problem-archive/{NEW}"
    four.pop("count", None)
    four.pop("letters", None)
    four["complete"] = False
    four["contests"] = [{"contest": NEW, "letters": {l: r["id"] for l, r in zip("ABCD", old["problems"])}}]
    four["provenance"] = (old.get("provenance") or []) + [
        "this was the catalogue's erc-1989 set until 2026-12-14; letters A to D as in Delft's file; not complete: "
        f"the round is reported with five tasks {MARK}"]
    order = ["id", "repo", "complete", "statement", "data", "solutions", "package", "counts", "contests", "problems",
             "provenance", "notes"]
    four = {k: four[k] for k in order if k in four} | {k: v for k, v in four.items() if k not in order}
    uva = uva_rows()
    nine = make_set("erc-1989", "erc-1989", NINE, [
        f"letters and titles read from the hand-out, a scan in Bill Poucher's papers (ICPC history project, "
        f"sources/bills-archive/lidia-bin-scans/{SCAN}), every problem headed '1989-90 ACM Scholastic Programming "
        f"Contest, European Regional Finals, December 2, 1989'; held as icpc-problem-archive/erc-1989/statements/"
        f"erc-1989.pdf {MARK}",
        f"the set held until 2026-12-14 (four problems from a file headed 'November 10, 1989') is now {NEW} "
        "(Fredrik, 2026-12-14: 'Yes.')",
        f"uva links for {len(uva)} of the nine: the title is unique on UVa and the numbers run 253 to 261 "
        "(_hunt/uva-2026-12-12/crawl.json); 'Game' is not there"], repo="icpc-problem-archive/erc-1989")
    for row in nine["problems"]:
        if row["name"] in uva:
            row["judges"] = [uva[row["name"]]]

    series = load_series()
    erc = series["erc"]
    c = next(x for x in erc["contests"] if x["id"] == "erc-1989")
    moved = [s for s in c["sources"] if s["url"] in (DELFT, LA)]
    c["sources"] = [s for s in c["sources"] if s["url"] not in (DELFT, LA)]
    c["provenance"].append(
        f"problem set: the hand-out of 2 December 1989 with nine problems, a scan in Bill Poucher's papers ({SCAN}). "
        f"Delft's file of four problems headed 'November 10, 1989' and the Live Archive's page of the same four are "
        f"no longer sources here: they went to {NEW} in the registry (Fredrik, 2026-12-14: 'Yes.') {MARK}")
    erc["contests"][erc["contests"].index(c)] = reorder(c)

    entry = {"id": NEW, "name": "Preliminary round at Eindhoven University of Technology, 1989",
             "date": "1989-11-10", "cms_ids": [], "sources": moved, "problems": {"set": NEW}, "reason": REASON}
    reg = ROOT / "registry" / "non-mainline.yaml"
    text = reg.read_text()
    block = yaml.dump([entry], sort_keys=False, allow_unicode=True, width=100)
    print(f"erc-1989: 9 problems ({len(uva)} uva links), {len(moved)} sources moved; {NEW}: 4 problems")
    if not write:
        return 0
    p_new.write_text(dump_set(four))
    p_old.write_text(dump_set(nine))
    dump_series("erc", erc, TOOL)
    if f"- id: {NEW}\n" not in text:
        reg.write_text(text.rstrip("\n") + "\n" + block)
    move_descriptions(True)
    print("written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
