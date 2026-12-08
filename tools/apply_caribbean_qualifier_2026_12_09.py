#!/usr/bin/env python3
"""caribbean-national-2020 to -2026 become caribbean-qualifier-2020 to -2026 (ruling of 2026-12-09).

Through 2019 the contest was the "Caribbean National Contests": one contest per country on one day.
From the 2020 edition (held 2021-06-26) it is one online contest, the "ICPC Caribbean Finals
(Qualifier)". A series is renamed when its contest changes name, so the seven editions from 2020
form a new series, caribbean-qualifier, which continues caribbean-national.

What moves: the seven contests (with their copies in ../archive), their problem sets (ids, files and
the repositories' names icpc-problem-archive/caribbean-qualifier-YYYY), the two source descriptions
files, caribbean-national-2019's `next`, and a lineage event on both series.

  python3 tools/apply_caribbean_qualifier_2026_12_09.py   (once; then build_resources.py, index_websites.py,
                                                           publish_by_role.py, validate.py)
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402

TOOL = "apply_caribbean_qualifier_2026_12_09.py"
YEARS = range(2020, 2027)
ID = re.compile(r"(?<![a-z-])caribbean-national-(202[0-6])(?!\d)")
PATH = re.compile(r"(?<![a-z-])caribbean-national/caribbean-national-(202[0-6])/")
WHY = ("was caribbean-national-{y} until 2026-12-09 (ruling: a series is renamed when its contest changes "
       "name; from this edition the Caribbean National Contests are one contest, the Caribbean Finals (Qualifier))")


def sub(text: str) -> str:
    return ID.sub(r"caribbean-qualifier-\1", PATH.sub(r"caribbean-qualifier/caribbean-qualifier-\1/", text))


def walk(v):
    if isinstance(v, str):
        return sub(v)
    if isinstance(v, list):
        return [walk(x) for x in v]
    if isinstance(v, dict):
        return {k: walk(x) for k, x in v.items()}
    return v


def catalogue() -> None:
    series = load_series()
    nat = series["caribbean-national"]
    if "caribbean-qualifier" in series:
        print("catalogue: already moved")
        return
    old = {f"caribbean-national-{y}": y for y in YEARS}
    moved = [c for c in nat["contests"] if c["id"] in old]
    assert len(moved) == len(old), [c["id"] for c in moved]
    nat["contests"] = [c for c in nat["contests"] if c["id"] not in old]
    new = []
    for c in moved:
        y = old[c["id"]]
        prov = list(c.get("provenance") or [])        # earlier lines keep the id the contest had then
        n = walk({k: v for k, v in c.items() if k != "provenance"})
        n["provenance"] = prov + [WHY.format(y=y)]
        new.append(n)
    for c in nat["contests"]:
        if isinstance(c.get("next"), str):
            c["next"] = sub(c["next"])
    nat["series"].setdefault("lineage", []).append(
        {"type": "continues-as", "series": "caribbean-qualifier", "year": 2020})
    doc = {"series": {"id": "caribbean-qualifier", "name": "ICPC Caribbean Finals (Qualifier)",
                      "tier": nat["series"]["tier"], "region": nat["series"]["region"],
                      "naming": nat["series"]["naming"],
                      "lineage": [{"type": "continues-from", "series": "caribbean-national", "year": 2020}]},
           "contests": new}
    dump_series("caribbean-national", nat, TOOL)
    dump_series("caribbean-qualifier", doc, TOOL)
    print(f"catalogue: {len(new)} contests in series/caribbean-qualifier.yaml; caribbean-national ends at 2019")


def text_files() -> None:
    for y in YEARS:
        p = ROOT / "problemsets" / f"caribbean-national-{y}.yaml"
        if p.exists():
            q = ROOT / "problemsets" / f"caribbean-qualifier-{y}.yaml"
            p.write_text(sub(p.read_text()))
            p.rename(q)
            print(f"problemsets: {q.name}")
        p = ROOT / "data" / "source-descriptions" / "caribbean-national" / f"caribbean-national-{y}.yaml"
        if p.exists():
            q = ROOT / "data" / "source-descriptions" / "caribbean-qualifier" / f"caribbean-qualifier-{y}.yaml"
            q.parent.mkdir(exist_ok=True)
            p.write_text(sub(p.read_text()))
            p.rename(q)
            print(f"source descriptions: {q.name}")
    p = ROOT / "data" / "series-site-windows.json"
    t = p.read_text()
    if sub(t) != t:
        p.write_text(sub(t))
        print("series-site-windows.json: keys renamed")


def archive() -> None:
    n = 0
    for y in YEARS:
        src = ARCHIVE / "caribbean-national" / f"caribbean-national-{y}"
        dst = ARCHIVE / "caribbean-qualifier" / f"caribbean-qualifier-{y}"
        if src.exists():
            if dst.exists():
                raise SystemExit(f"{dst} exists already")
            dst.parent.mkdir(exist_ok=True)
            src.rename(dst)
            print(f"archive: folder moved to caribbean-qualifier/{dst.name}")
        if not dst.exists():
            continue
        for mf in list(dst.glob("*/*/manifest.json")) + list(dst.glob("website/*/site-manifest.json")):
            t = mf.read_text()
            if sub(t) != t:
                mf.write_text(sub(t))
                n += 1
    ip = ARCHIVE / "index.json"
    t = ip.read_text()
    t2 = sub(t)
    if t2 != t:
        json.loads(t2)
        ip.write_text(t2)
    print(f"archive: {n} manifests; index.json {'updated' if t2 != t else 'unchanged'}")


if __name__ == "__main__":
    catalogue()
    text_files()
    archive()
