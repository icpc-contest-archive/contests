#!/usr/bin/env python3
"""The six South Central problems printed in Comer, Wier and Rinewalt, "Programming Contests" (SIGCSE Bulletin 15(1), 1983,
pp. 241-244): two each of scusa-1979, 1980 and 1981, as partial sets (Fredrik, 2027-01-01: "Yes.").

The paper offers them as samples. It heads each pair "Problem #1" and "Problem #2" in all three years, which is its own numbering,
says that a set had four to seven problems, and leaves the sample input and output out. So: no letters, no count, `complete: false`.
The problems have no titles; the printed heading is the name, as for ncna-1977. A second run changes nothing.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_rulings_2026_12_12 import make_set  # noqa: E402
from apply_facts_run7_2026_12_11 import add_line  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

URL = "https://dl.acm.org/doi/10.1145/800038.801055"
PAPER = 'J. R. Comer, R. R. Wier and J. R. Rinewalt, "Programming Contests", SIGCSE Bulletin 15(1), 1983'
SETS = {
    "scusa-1979": ("242-243", "Eleventh Annual South Central Regional Programming Contest, January 19, 1980", [
        ("circuitlayout", "routing a wire through a shielded area or around it, at least cost"),
        ("circleandrectangle", "the integral points inside a circle or a rectangle, but not both")]),
    "scusa-1980": ("243", "Twelfth Annual South Central Regional Programming Contest, January 24, 1981", [
        ("nestedtriangles", "whether one of two triangles fits inside the other"),
        ("rationalnumbers", "addition, subtraction and multiplication of fractions")]),
    "scusa-1981": ("243-244", "Thirteenth Annual South Central Regional Programming Contest, January 16, 1982", [
        ("keywordincontext", "a keyword-in-context listing of strings"),
        ("diskspaceallocation", "first-fit allocation of 64 disk blocks, with compaction")]),
}


def main() -> int:
    series = load_series()
    d = series["scusa"]
    done = 0
    for sid, (pages, head, probs) in SETS.items():
        f = ROOT / "problemsets" / f"{sid}.yaml"
        if f.exists():
            continue
        s = make_set(sid, sid, [(str(i), f"Problem #{i}") for i in (1, 2)], [
            f"two problems of the set, printed as samples in {PAPER}, pp. {pages} ({URL}), headed '{head}'; 'Problem #1' and "
            "'#2' are the paper's own numbers, in all three years; it gives four to seven problems as the size of a set; the "
            "numbers in the contest and the other problems are not known (2027-01-01)",
            f"held as icpc-problem-archive/{sid} (Fredrik, 2027-01-01: \"Yes.\")"],
            complete=False, statement="partial", counts={"statement": 2}, letters="unknown")
        s["contests"] = [{"contest": sid}]
        s["repo"] = f"icpc-problem-archive/{sid}"
        for p, (short, what) in zip(s["problems"], probs):
            p["short_name"] = short
            p["notes"] = f"the paper gives the problem no title; {what}; the sample input and output are left out of the paper"
        f.write_text(dump_set(s))
        c = next(c for c in d["contests"] if c["id"] == sid)
        c["problems"] = {"set": sid}
        src = next(x for x in c["sources"] if x["url"] == URL)
        src["roles"] = ["report", "problemset"]
        src["contains"] = ["statement"]
        src["scope"] = "two problems of the set, without the sample input and output"
        add_line(c, f"problem set: the two problems printed in {PAPER}, pp. {pages} (2027-01-01)")
        done += 1
    if done:
        dump_series("scusa", d, Path(__file__).name)
    print(done, "sets added")
    return 0


if __name__ == "__main__":
    sys.exit(main())
