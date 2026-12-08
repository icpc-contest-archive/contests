#!/usr/bin/env python3
"""werc-1994 becomes nwerc-1994 (ruling of 2026-12-09).

The 1994 contest at the Vrije Universiteit Amsterdam was the first Northwestern European regional:
its own call for participation (news:36fda9$5i4@sparky.sterling.com, 29 Sep 1994) is titled
"Northwestern European Regional Contest" and says West Europe was split that year; ETH's call for
the Southwestern contest (news:32b43q$fi0@neptune.inf.ethz.ch) says the same, the list of the
season's regionals (news:3en647$mi8@play.cs.columbia.edu) has NORTHWESTERN EUROPEAN and
SOUTHWESTERN EUROPEAN, and ETH's problem-set archive files the set under B_EU_NWRC. Only the
CHipCie archive's table ("WERC 1994") and Ed Karrels' page ("1994 Western European Regionals")
use the old name.

What moves: the contest (series werc -> nwerc, with its copies in ../archive), the lineage year of
both series (1995 -> 1994), werc-1993's `next`, nkp-1994's `parent`, the source descriptions file,
and the site-windows key. What stays: the problem set's id `werc-1994` and its repository
icpc-problem-archive/werc-1994 — it is the one set both 1994 contests sat.

  python3 tools/apply_nwerc_1994_2026_12_09.py     (once; then build_resources.py, index_websites.py, validate.py)
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402

OLD, NEW = "werc-1994", "nwerc-1994"
OLDP, NEWP = "werc/werc-1994/", "nwerc/nwerc-1994/"
TOOL = "apply_nwerc_1994_2026_12_09.py"
ID = re.compile(r"(?<![a-z])werc-1994")
PATH = re.compile(r"(?<![a-z])werc/werc-1994/")


def catalogue() -> None:
    series = load_series()
    werc, nwerc, nkp = series["werc"], series["nwerc"], series["nkp"]
    c = next((x for x in werc["contests"] if x["id"] == OLD), None)
    if c is None:
        print("catalogue: already moved")
        return
    werc["contests"].remove(c)
    new = {}
    for k, v in c.items():
        if k == "name":
            continue                      # the series' own name applies, as for nwerc-1995
        new[k] = NEW if k == "id" else v
    for s in new.get("sources") or []:
        if s.get("archived"):
            s["archived"] = [PATH.sub(NEWP, p) for p in s["archived"]]
        if s.get("scope") == "WERC 1994":
            s["scope"] = "the row 'WERC 1994'"
    new["notes"] = (
        "The CHipCie archive lists this contest as 'WERC 1994' and Ed Karrels' problem archive as the "
        "'1994 Western European Regionals'; the catalogue had it as werc-1994 until 2026-12-09.")
    new.setdefault("provenance", []).append(
        "was werc-1994, '1994 Western European Regional Contest' (ruling of 2026-12-09): the organisers' call for "
        "participation of 29 Sep 1994 is titled 'Northwestern European Regional Contest' and says West Europe was split "
        "that year (news:36fda9$5i4@sparky.sterling.com); ETH's call for the Southwestern contest and the list of the "
        "1994 regionals say the same; ETH's problem-set archive files the set under B_EU_NWRC")
    nwerc["contests"].insert(0, new)
    for doc, typ, other in ((werc, "continues-as", "nwerc"), (nwerc, "continues-from", "werc")):
        for ev in doc["series"]["lineage"]:
            if ev["type"] == typ and ev["series"] == other:
                ev["year"] = 1994
    for x in werc["contests"]:
        if isinstance(x.get("next"), list):
            x["next"] = [NEW if n == OLD else n for n in x["next"]]
        elif x.get("next") == OLD:
            x["next"] = NEW
    for x in nkp["contests"]:
        if x.get("parent") == OLD:
            x["parent"] = NEW
            x["provenance"] = [ID.sub(NEW, p) for p in x.get("provenance") or []]
    for sid in ("werc", "nwerc", "nkp"):
        dump_series(sid, series[sid], TOOL)
    print("catalogue: nwerc-1994 in series/nwerc.yaml; lineage 1994; werc-1993 next; nkp-1994 parent")


def text_files() -> None:
    p = ROOT / "problemsets" / "werc-1994.yaml"
    t = p.read_text()
    t2 = t.replace("- contest: werc-1994\n", "- contest: nwerc-1994\n")
    if t2 != t:
        p.write_text(t2)
        print("problemsets/werc-1994.yaml: member contest renamed (the set keeps its id)")
    old = ROOT / "data" / "source-descriptions" / "werc" / "werc-1994.yaml"
    if old.exists():
        new = ROOT / "data" / "source-descriptions" / "nwerc" / "nwerc-1994.yaml"
        new.write_text(ID.sub(NEW, PATH.sub(NEWP, old.read_text())))
        old.unlink()
        print("source descriptions: moved to nwerc/nwerc-1994.yaml")
    p = ROOT / "data" / "series-site-windows.json"
    t = p.read_text()
    t2 = t.replace('"werc-1994\\t', '"nwerc-1994\\t')
    if t2 != t:
        p.write_text(t2)
        print("series-site-windows.json: key renamed")


def archive() -> None:
    src, dst = ARCHIVE / "werc" / OLD, ARCHIVE / "nwerc" / NEW
    if src.exists():
        if dst.exists():
            raise SystemExit(f"{dst} exists already")
        src.rename(dst)
        print("archive: folder moved to nwerc/nwerc-1994")
    n = 0
    for mf in list(dst.glob("*/*/manifest.json")) + list(dst.glob("website/*/site-manifest.json")):
        t = mf.read_text()
        t2 = PATH.sub(NEWP, t).replace(f'"contest": "{OLD}"', f'"contest": "{NEW}"')
        if t2 != t:
            mf.write_text(t2)
            n += 1
    ip = ARCHIVE / "index.json"
    t = ip.read_text()
    t2 = PATH.sub(NEWP, t).replace(f'"contest": "{OLD}"', f'"contest": "{NEW}"')
    if t2 != t:
        json.loads(t2)
        ip.write_text(t2)
    print(f"archive: {n} manifests; index.json {'updated' if t2 != t else 'unchanged'}")


if __name__ == "__main__":
    catalogue()
    text_files()
    archive()
