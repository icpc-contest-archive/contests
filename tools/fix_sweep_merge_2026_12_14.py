#!/usr/bin/env python3
"""Fixes after merging the parked-finds fragments (tools/merge_sweep_fragments_2026_12_10.py), 2026-12-14.

- problem sets whose `notes` came as a list get one string; the workers' notes that a statement was still a
  candidate for statement-only are dropped (the files are filed);
- zhejiang-provincial-2005 numbered its problems 1001-1008 (judge style): the catalogue labels them 1-8;
- caribbean-local-2019: the workers' `held_in` map on the contest is dropped (its three sources are documents,
  not packs of problem material);
- colombia-maraton: `prev` dropped (the series links with `next`);
- nzpc-1991: two divisions (A-I and P-Z, as in 1993) with E/X and F/W in both, instead of two letters on one problem;
- ctu-fee-local-2004: its problems were taken from earlier regionals (reuse ruling of 2026-12-14): `reused_from` on
  each, `reused: true` when none is its own, and each row lists the other set's title under `other_names`;
- nena-central-2003 loses WNECProblems.pdf (the only snapshot holds the 2004 Eastern preliminary's set, which
  nena-central-2004 now cites), per the 2026-12-12 ruling on sources that are another contest's.
Idempotent.

Usage: python3 tools/fix_sweep_merge_2026_12_14.py [--write]
"""
from __future__ import annotations
import sys
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402
TOOL = "fix_sweep_merge_2026_12_14.py"
WRITE = "--write" in sys.argv


def main() -> int:
    for f in sorted((ROOT / "problemsets").glob("*.yaml")):
        s = yaml.safe_load(f.read_text())
        ch = False
        if isinstance(s.get("notes"), list):
            keep = [n for n in s["notes"] if "candidate for statement-only" not in n]
            if keep:
                s["notes"] = "; ".join(keep)
            else:
                s.pop("notes")
            ch = True
        if s["id"] == "zhejiang-provincial-2005":
            for m in s["contests"]:
                L = m.get("letters") or {}
                if isinstance(L, dict) and any(str(k).startswith("100") for k in L):
                    m["letters"] = {str(int(k) - 1000): v for k, v in L.items()}
                    s.setdefault("provenance", []).append(
                        "the problem set numbers the problems 1001 to 1008 (the ZOJ judge's style); labelled 1 to 8 here (2026-12-14)")
                    ch = True
        if ch:
            print("set", s["id"])
            if WRITE:
                f.write_text(dump_set(s))
    sets = {f.stem: yaml.safe_load(f.read_text()) for f in (ROOT / "problemsets").glob("*.yaml")}
    changed_sets = set()
    n = sets["nzpc-1991"]
    m = n["contests"][0]
    if "letters" in m:
        L = m.pop("letters")
        m["divisions"] = {"Division I": {k: v for k, v in L.items() if k <= "I"},
                          "Division II": {k: v for k, v in L.items() if k >= "P"}}
        n["provenance"].append("two divisions, A to I and P to Z (the split of 1993; the 1991 running heads do not give it); "
                               "E/X and F/W are one problem each, in both divisions (2026-12-14)")
        changed_sets.add("nzpc-1991")
    c = sets["ctu-fee-local-2004"]
    if not c.get("reused"):
        own = 0
        for row in c["problems"]:
            others = [(sid, r) for sid, s in sets.items() if sid != c["id"]
                      for r in s.get("problems") or [] if r["id"] == row["id"]]
            if not others:
                own += 1
                continue
            sid, r = others[0]
            row["reused_from"] = {"set": sid}
            for a, b, bsid in ((row, r, sid), (r, row, c["id"])):
                if a["name"] != b["name"] and b["name"] not in (a.get("other_names") or []):
                    a.setdefault("other_names", []).append(b["name"])
                    changed_sets.add(bsid if a is r else c["id"])
            changed_sets.update({sid, c["id"]})
        if own == 0:
            c["reused"] = True
        c["provenance"].append("its problems were taken from earlier regionals: reused_from on each (reuse ruling of 2026-12-14)")
    for row in c["problems"]:  # a reused row carries the original's judge links (validate: rows of one id agree)
        src = (row.get("reused_from") or {}).get("set")
        if src:
            r = next(r for r in sets[src]["problems"] if r["id"] == row["id"])
            if r.get("judges") and row.get("judges") != r["judges"]:
                row["judges"] = r["judges"]; changed_sets.add(c["id"])
    for sid in sorted(changed_sets):
        print("set", sid)
        if WRITE:
            (ROOT / "problemsets" / f"{sid}.yaml").write_text(dump_set(sets[sid]))
    series = load_series()
    for c in series["colombia-maraton"]["contests"]:
        if "prev" in c:
            c.pop("prev"); print("contest", c["id"], "- prev")
            if WRITE:
                dump_series("colombia-maraton", series["colombia-maraton"], TOOL)
    c = next(c for c in series["nena-central"]["contests"] if c["id"] == "nena-central-2003")
    w = [s for s in c["sources"] if s["url"] == "http://cs.wsc.ma.edu/~larry/acm/WNECProblems.pdf"]
    if w:
        c["sources"].remove(w[0])
        c.setdefault("provenance", []).append(
            "the source http://cs.wsc.ma.edu/~larry/acm/WNECProblems.pdf (Wayback 20050501151036) was dropped: it is the "
            "2004 Eastern preliminary's set (headed 'October 30, 2004'), cited by nena-central-2004; the 2003 file at that "
            "address was not captured (2026-12-14)")
        print("contest nena-central-2003 - WNECProblems.pdf")
        if WRITE:
            dump_series("nena-central", series["nena-central"], TOOL)
    for sid, cid, key in (("caribbean-local", "caribbean-local-2019", "held_in"),):
        c = next(c for c in series[sid]["contests"] if c["id"] == cid)
        if key in c:
            c.pop(key)
            print("contest", cid, "-", key)
            if WRITE:
                dump_series(sid, series[sid], TOOL)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
