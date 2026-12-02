#!/usr/bin/env python3
"""The SEERC problem packs live in the problem archive, not in the contest archive (ruling of 2026-12-02).

  - every pack source of seerc-2000 and seerc-2002..2015 gets `held_in: icpc-problem-archive/seerc-<year>`
    and a `contains:` that says what the pack holds
  - the sets get `repo:` and the holdings the repo has (statement, data)
  - the letter maps are completed from the statements in the repos (each names its problem and letter)

Run once from the contests repo root; validate afterwards.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series, sources  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

# letter order, read off the statements held in icpc-problem-archive/seerc-<year> (2012: no statement in the pack)
TITLES = {
    2002: "Cash Machine|Beer Land|BOAT|Art Gallery|Game|MANAGER|Networking|Sly Number",
    2003: "Delta Encoding and Decoding|Hidden Password|Crazy tea party|Supermarket|Lord of the Ring|Common Subsequence|Power Network|Firefighters|Binary Polynomials",
    2004: "Period|Corporative Network|Cave Exploration|City Game|Cube Root|Cable TV Network|Alibaba|Booklets|Count on Canton",
    2005: "Linear world|Songs|Sudoku|Tour|Mothy|Adventurous Driving|Computer Transformation|Anagrammatic Distance|Tomato Automata",
    2006: "Sudoku|Subsequence|Celebrity jeopardy|Sherlock Holmes|Payment System|Stargates|Maximum|Japan|Shortest pair of paths",
    2007: "John|Double Queue|JBC|Loan Scheduling|Showstopper|Highway|Computers|The Stable Marriage Problem|Arne Saknussemm",
    2008: "Stock Exchange|Sky Code|Perfect Election|Lucky cities|Build Your Home|Quick answer|Lucky numbers|GCD Determinant|Internet Service Providers",
    2009: "RSA Factorization|Hard-working Student|System Engineer|Cycles of Lanes|Multiprocessor Scheduling|Maze Stretching|Software Industry Revolution|The Lucky Numbers|The Robbery|The Computer Game|The Bad Number",
    2010: "The Table|Calculator|Largest Empty Circle on a Segment|Problemsetting|Control Points|Gamers|Cosmic Station|Game|Proof Generator|Shares",
    2011: "Secret MAX|Safety Grade|Search by template|Roots Intervals|Palindromic Dates|Post Offices|Choosing a camera|Road Planner|Term Generator|Painting",
    2013: "Russian Dolls|Intercity|Count|Chess|A+B|Dragon Pattern|Points|Red John Game|Influence|An Idea of Mr. A",
    2014: "Banks|Circle of digits|UFO|Frame|Points|Most Influential Pumpkin|Grammar|Triples|Multi-Machine Scheduling of Two Applications|Strange Antennas",
    2015: "Equivalence|Tree of Almost Clean Money|Primes|LCM|Taxies|Irrational Roots|Race|Railway Tickets|Olympic Parade|Word by mouth",
}
STATEMENT = {y: "full" for y in [2000, *range(2002, 2016)]}
STATEMENT[2012] = None   # the 2012 pack is test data only: the set's statement holding is left as it is


def key(t: str) -> str:
    return re.sub(r"[^a-z0-9+]", "", t.lower())


def contains(year: int, url: str) -> list[str]:
    name = url.rsplit("/", 1)[1].lower()
    if "test_data" in url.lower() or "data_files" in name or year == 2012:
        return ["data"]
    if name.startswith("problems_se_acm"):
        return ["statement"]
    return ["statement", "data"]


def main() -> int:
    ser = load_series()
    doc = ser["seerc"]
    n_src = 0
    for c in doc["contests"]:
        year = int(c["id"].rsplit("-", 1)[1])
        for s in sources(c):
            u = s["url"]
            if not re.search(r"\.(zip|tar\.gz)$", u, re.I) or "seerc.icpc.global" not in u:
                continue
            what = contains(year, u)
            s["contains"] = what
            s["note"] = {("statement",): "all statements (archive)", ("data",): "test data (archive)"}.get(tuple(what), "statements and test data (archive)") \
                if "Test_Data/" not in u or u.endswith("outlit.zip") else s.get("note")
            if year == 2000 or 2002 <= year <= 2015:
                s["held_in"] = f"icpc-problem-archive/seerc-{year}"
                n_src += 1
    dump_series("seerc", doc, "apply_seerc_packs_2026_12_02.py")
    n_let = 0
    for year in [2000, *range(2002, 2016)]:
        p = ROOT / "problemsets" / f"seerc-{year}.yaml"
        d = yaml.safe_load(p.read_text())
        d["repo"] = f"icpc-problem-archive/seerc-{year}"
        if STATEMENT[year]:
            d["statement"] = STATEMENT[year]
        d["data"] = "full"
        if year in TITLES:
            by = {}
            for pr in d["problems"]:
                for t in [pr["name"], *(pr.get("other_names") or [])]:
                    by.setdefault(key(t), []).append(pr["id"])
            m = next(e for e in d["contests"] if e["contest"] == f"seerc-{year}")
            letters = dict(m.get("letters") or {})
            for i, t in enumerate(TITLES[year].split("|")):
                L = chr(65 + i)
                ids = by.get(key(t)) or []
                if len(ids) != 1:
                    print(f"  seerc-{year} {L} {t!r}: {len(ids)} problems of that name, left alone")
                    continue
                if letters.get(L) not in (None, ids[0]):
                    print(f"  seerc-{year} {L}: the catalogue has {letters[L]}, the statement says {ids[0]} ({t}); left alone")
                    continue
                if L not in letters:
                    n_let += 1
                letters[L] = ids[0]
            m["letters"] = dict(sorted(letters.items()))
            m.pop("labels", None)
            line = f"letters completed from the statements held in icpc-problem-archive/seerc-{year}, each of which names its problem and letter (2026-12-02)"
            prov = d.setdefault("provenance", [])
            if isinstance(prov, list) and line not in prov:
                prov.append(line)
        p.write_text(dump_set(d))
    print(f"{n_src} pack sources marked held_in; {n_let} letters added")
    return 0


if __name__ == "__main__":
    sys.exit(main())
