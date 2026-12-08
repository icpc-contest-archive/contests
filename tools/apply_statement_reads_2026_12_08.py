#!/usr/bin/env python3
"""Letters and titles read off the page images of four statements whose text layer is unreadable
(2026-12-08): ecna-1999, mcerc-1999, south-america-1999, south-america-2001."""
import sys
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from mine_judge_links import dump_set  # noqa: E402

READ = {
    "ecna-1999": ("http://icpc.baylor.edu/past/icpc2000/regionals/ECNA99/problems.pdf", [
        ("A", "Triangle War"), ("B", "Unscrambling Images"), ("C", "A Plug for UNIX"), ("D", "Treasure Hunt"),
        ("E", "487--3279"), ("F", "Biorhythms"), ("G", "Gone Fishing"), ("H", "The Same Game")]),
    "mcerc-1999": ("http://icpc.baylor.edu/past/icpc2000/regionals/MCEurope99/Problems.pdf", [
        ("A", "Slash Maze", "Maze"), ("B", "Date Bugs"), ("C", "Robbery"), ("D", "Dreisam Equations"), ("E", "LC-Display"),
        ("F", "Formatting Text"), ("G", "The Game"), ("H", "Dividing up", "Dividing"), ("I", "S-Trees")]),
    "south-america-1999": ("http://icpc.baylor.edu/past/icpc2000/Regionals/SAmer99/Problems.pdf", [
        ("1", "Burrows Wheeler Decoder"), ("2", "Domino Game"), ("3", "The MTM Machine"), ("4", "Triangular Museum"),
        ("5", "Numeric Puzzles Again!"), ("6", "Polygon Visibility"), ("7", "Grid Soccer")]),
    "south-america-2001": ("http://icpc.baylor.edu/past/icpc2002/regionals/SAmer01/problems.pdf", [
        ("1", "Gene Assembly"), ("2", "Genetic Combinations"), ("3", "Palindrom Numbers"), ("4", "Robotic Jigsaw"),
        ("5", "Direct Subtraction"), ("6", "Points Within")]),
}
for sid, (url, rows) in READ.items():
    f = ROOT / "problemsets" / f"{sid}.yaml"
    s = yaml.safe_load(f.read_text())
    by = {p["name"]: p for p in s["problems"]}
    letters, order = {}, []
    for row in rows:
        p = by[row[1]]
        if len(row) == 3:   # the statement's title replaces the judge's (ruling 2026-11-15)
            p["other_names"] = sorted(set(p.get("other_names") or []) | {p["name"]})
            p["name"] = row[2]
        letters[row[0]] = p["id"]
        order.append(p)
    assert len(order) == len(s["problems"])
    s["problems"] = order
    s.pop("letters", None)
    e = next(e for e in s["contests"] if e["contest"] == sid)
    e["letters"] = letters
    s.setdefault("provenance", []).append(
        f"letters and order read off the page images of the organisers' statement {url} (2026-12-08; its text layer is unreadable)")
    f.write_text(dump_set(s))
    print(sid, len(letters))
