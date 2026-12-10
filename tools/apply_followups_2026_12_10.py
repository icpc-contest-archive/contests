#!/usr/bin/env python3
"""Follow-ups to the Wayback sweep, 2026-12-10 (reports/catalogue-changes-wanted-2026-12-09.md).

- South Pacific divisionals 2022-2024: Level B was a division of its own (ruling 2026-12-06). Each set gets
  `divisions:` (Level A, Level B) instead of `letters:`; the Level B problems not in Level A are added (names read
  off the Level B problem sets, now held as statement-only/south-pacific-division-<year>-division-2.pdf, while the
  Level A files became -division-1.pdf); each contest gets its Level B problem set as a source.
- taiwan-1999: the complete problem set is held (Shanghai University's copy, 17 pages), so all eight problems are
  named and the notes on the cut Baylor file say that a complete copy is held elsewhere.
- moscow-2021: the capture filed under its icpc.msu.ru standings address is the site's home page of the Moscow
  Subregional 2018 (Wayback 2019-09-11), not the 2021 standings; it is no longer listed as a copy of that address.
A second run changes nothing.

Usage: python3 tools/apply_followups_2026_12_10.py [--write]
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_followups_2026_12_10.py"
STAMP = "(follow-ups 2026-12-10)"
WRITE = "--write" in sys.argv
norm = lambda t: re.sub(r"[^a-z0-9]", "", (t or "").lower())  # noqa: E731
pid = lambda s, lab, name: "p-" + hashlib.sha1(f"{s}|{lab}|{name}".encode()).hexdigest()[:8]  # noqa: E731

LEVEL_B = {
    2022: ("https://sppcontests.org/wp-content/uploads/2024/07/2022_Problemset_Divisionals_B.pdf", [
        "A Powerful Tower", "Begrudging Friendship", "City Planning", "Dig and Drill", "Eating Socks",
        "Falling Domi ...no, no, NOO!", "GPU Meme", "Hopeless Bingo", "Incredibly Fun Game", "Jumpy Children",
        "Kiwis, Snakes, and Ladders", "Lugging Ladders"]),
    2023: ("https://sppcontests.org/problem_pdfs/2023/prelimsB.pdf", [
        "A Game of Sets", "Bacterial Genome", "Capturing Bishops", "Darcy’s Parsing Problem About Lottos",
        "Equitable Dice II", "Floor of Chocolate", "Genetic Reconstruction", "Hadron Collider",
        "Infernal Internal Integer Introspection", "Jay, Jay’s son ja$on, and their Socks", "Killer Code Coverage",
        "Long Distance Calling"]),
    2024: ("https://sppcontests.org/wp-content/uploads/2024/09/yyPreliminaries_B_small.pdf", [
        "An Introduction", "Birthday Wizard", "Contest Strategy", "Delightful Stick Arrangements", "Efficient Elevators",
        "Falling Blocks", "Grouping Words", "Human Resources", "Iguana Gift", "Jimothy the Monster Hunter",
        "King John IV the Builder", "LLM"]),
}
TAIWAN = ["Ranking Prizes", "Formula Puzzle", "Shortest Nonzero Element", "Renting Conference Room",
          "Broadcast Scheduling", "Ant and Candy", "Maximum Planar Subset", "Winning Poker Hands"]
CUT_NOTE = ("the file is cut off: 11,387 of the 74,390 bytes its own header gives; every Wayback snapshot of this address "
            "and of the other problem set address has the same cut file (CDX digest AJGN2WDI…, checked 2026-12-09); a "
            "complete copy is held from Shanghai University's mirror (statement-only/taiwan-1999.pdf, checked 2026-12-10)")
MOSCOW_URL = "http://icpc.msu.ru/index.cgi?data=macros/standings&menu=index&head=index&qf=moscow&class=moscow2021&year=2021"
MOSCOW_CAP = "moscow/moscow-2021/external-standings/2026-04-15-external/content.html"
MOSCOW_NOTE = ("no copy of the 2021 standings is held: the capture once listed here (Wayback 2019-09-11 of "
               "http://icpc.msu.ru/index.cgi) is the site's home page of the Moscow Subregional 2018 (checked 2026-12-10)")


def south_pacific(series: dict) -> bool:
    changed = False
    doc = series["south-pacific-division"]
    for year, (url, names) in LEVEL_B.items():
        sid = f"south-pacific-division-{year}"
        f = ROOT / "problemsets" / f"{sid}.yaml"
        ps = yaml.safe_load(f.read_text())
        con = next(c for c in ps["contests"] if c["contest"] == sid)
        if "letters" in con:
            byname = {norm(p["name"]): p for p in ps["problems"]}
            letters_b, shared = {}, 0
            for i, name in enumerate(names):
                lab = chr(ord("A") + i)
                p = byname.get(norm(name))
                if p is None:
                    p = {"id": pid(sid, lab, name), "name": name}
                    ps["problems"].append(p)
                    byname[norm(name)] = p
                else:
                    shared += 1
                letters_b[lab] = p["id"]
            con["divisions"] = {"Level A": con.pop("letters"), "Level B": letters_b}
            ps["count"] = len(ps["problems"])
            ps["provenance"] = [re.sub(rf"statement-only/{sid}\b(?!-)", f"statement-only/{sid}-division-1", x)
                                for x in ps["provenance"]]
            ps["provenance"].append(
                f"Level B was a division of its own (ruling 2026-12-06): its problems and letters read off its problem set "
                f"{url} (held as icpc-problem-archive/statement-only/{sid}-division-2.pdf; Level A is -division-1.pdf); "
                f"{shared} of its 12 problems are also in Level A {STAMP}")
            if WRITE:
                f.write_text(dump_set(ps))
            print(sid, "count", ps["count"], "shared", shared)
            changed = True
        c = next(c for c in doc["contests"] if c["id"] == sid)
        if not any(s.get("url") == url for s in c["sources"]):
            i = max(k for k, s in enumerate(c["sources"]) if "problemset" in (s.get("roles") or []))
            c["sources"].insert(i + 1, {"url": url, "roles": ["problemset"], "contains": ["statement"],
                                        "note": "the Level B (division 2) problem set; found 2026-12-06",
                                        "url_state": "live", "url_checked": "2026-12-06"})
            print(sid, "Level B source added")
            changed = True
    return changed


def taiwan(series: dict) -> bool:
    changed = False
    f = ROOT / "problemsets" / "taiwan-1999.yaml"
    ps = yaml.safe_load(f.read_text())
    if len(ps["problems"]) < len(TAIWAN):
        old = {norm(p["name"]): p for p in ps["problems"]}
        probs, letters = [], {}
        for i, name in enumerate(TAIWAN):
            lab = chr(ord("A") + i)
            p = old.get(norm(name)) or {"id": pid("taiwan-1999", lab, name), "name": name}
            probs.append(p)
            letters[lab] = p["id"]
        ps["problems"] = probs
        ps["contests"][0]["letters"] = letters
        ps.pop("complete", None)
        ps["provenance"].append("problems B-H named from the complete problem set held as icpc-problem-archive/"
                                f"statement-only/taiwan-1999.pdf (Problem A Ranking Prizes to Problem H Winning Poker Hands) {STAMP}")
        if WRITE:
            f.write_text(dump_set(ps))
        print("taiwan-1999 named", len(probs))
        changed = True
    c = next(c for c in series["taiwan"]["contests"] if c["id"] == "taiwan-1999")
    for s in c["sources"]:
        if (s.get("note") or "").startswith("the file is cut off") and s["note"] != CUT_NOTE:
            s["note"] = CUT_NOTE
            changed = True
            print("taiwan-1999 note", s["url"])
    return changed


def moscow(series: dict) -> bool:
    c = next(c for c in series["moscow"]["contests"] if c["id"] == "moscow-2021")
    s = next(s for s in c["sources"] if s.get("url") == MOSCOW_URL)
    if MOSCOW_CAP not in (s.get("archived") or []):
        return False
    s["archived"] = [a for a in s["archived"] if a != MOSCOW_CAP]
    if not s["archived"]:
        s.pop("archived")
    s["note"] = MOSCOW_NOTE
    print("moscow-2021 capture unlisted")
    return True


def main() -> int:
    series = load_series()
    for name, fn in (("south-pacific-division", south_pacific), ("taiwan", taiwan), ("moscow", moscow)):
        if fn(series) and WRITE:
            dump_series(name, series[name], TOOL)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
