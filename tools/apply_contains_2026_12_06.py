#!/usr/bin/env python3
"""Record what problem-set copies hold (`contains:`), from the reading of 2026-12-06 (open item 4).

The 372 problem-set sources whose copy we hold but whose `contains:` was not recorded were read
(../_describe/contains-2026-12-06/batch*.result.json): the earlier description where it settles the
question, else the copy itself. A source gets `contains:` only when the reader took the copy for this
contest's material ("right_document": "yes") and found something in it. A names-only page is then
published (tools/publish_by_role.py). The rest are listed in
data/contains-2026-12-06-left.json for a look by hand: copies of another document ("no"), doubtful
ones ("unsure"), and pages that hold none of the problems (link pages, viewer shells). Idempotent.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_contains_2026_12_06.py"
RUN = ROOT.parent / "_describe" / "contains-2026-12-06"


def main() -> int:
    inp, res = {}, []
    for f in sorted(RUN.glob("batch*.json")):
        if f.name.endswith(".result.json") or "partial" in f.name:
            continue
        for e in json.loads(f.read_text()):
            inp[e["id"]] = e
        res += json.loads(f.with_name(f.stem + ".result.json").read_text())
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    by = {c["id"]: c for d in series.values() for c in d["contests"]}
    nm_path = ROOT / "registry" / "non-mainline.yaml"
    touched, left, n = set(), [], 0
    for r in res:
        e = inp[r["id"]]
        held = [x for x in r["contains"] if x in cat.CONTAINS]
        c = by.get(e["contest"] or "")
        s = cat.find_source(c, e["url"]) if c else None
        if r["right_document"] == "yes" and held and s is not None:
            if s.get("contains") != held and not s.get("contains"):
                s["contains"] = held
                touched.add(where[c["id"]])
                n += 1
            continue
        left.append({"contest": e["contest"], "url": e["url"], "copy": e["copy"], "contains": r["contains"],
                     "right_document": r["right_document"], "why": r["why"],
                     "reason": "outside the main list" if s is None and r["right_document"] == "yes" and held else
                               "another document" if r["right_document"] == "no" else
                               "doubtful" if r["right_document"] == "unsure" else "holds none of the problems"})
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], TOOL)
    (ROOT / "data" / "contains-2026-12-06-left.json").write_text(json.dumps(left, indent=1, ensure_ascii=False) + "\n")
    print(f"{n} sources got contains:; {len(left)} left for a look -> data/contains-2026-12-06-left.json")
    from collections import Counter
    print(Counter(x["reason"] for x in left))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
