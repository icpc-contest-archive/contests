#!/usr/bin/env python3
"""mausa-2022 and mausa-2025 use the South set of their year (ruling 2026-12-08).

Both contests ran the Division 1 list of south-na-2022 / south-na-2025 and were filed with a
set of their own. Their rows are united with the South set's rows by name, the contest is
listed in the South set with its letters, and the set of its own is removed. Run
tools/unify_shared_problems.py afterwards, so the rows shared with other sets get one id.
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
import merge_problemsets as M  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PAIRS = [("mausa-2022", "south-na-2022"), ("mausa-2025", "south-na-2025")]
TOOL = "apply_mausa_shared_sets_2026_12_08.py"


def main() -> int:
    series = load_series()
    doc = series["mausa"]
    for own, shared in PAIRS:
        own_path = ROOT / "problemsets" / f"{own}.yaml"
        if not own_path.exists():
            print(f"{own}: already done")
            continue
        o = yaml.safe_load(own_path.read_text())
        s = yaml.safe_load((ROOT / "problemsets" / f"{shared}.yaml").read_text())
        assert [e["contest"] for e in o["contests"]] == [own], own
        by_name = {M.norm(p["name"]): p for p in s["problems"]}
        own_rows = {p["id"]: p for p in o["problems"]}
        new_id = {}
        for p in o["problems"]:
            target = by_name[M.norm(p["name"])]
            row = M.unite_rows([target, p])
            new_id[p["id"]] = row["id"]
            if row["id"] != target["id"]:  # the row with a uuid keeps its id: follow it in the letter maps
                for e in s["contests"]:
                    for m in [e.get("letters") or {}, *(e.get("divisions") or {}).values()]:
                        for k, v in m.items():
                            if v == target["id"]:
                                m[k] = row["id"]
            target.clear()
            target.update(row)
        letters = {k: new_id[v] for k, v in o["contests"][0]["letters"].items()}
        div1 = next(e for e in s["contests"] if e["contest"] == shared)["divisions"]["Division 1"]
        assert letters == div1, (own, letters, div1)
        assert not any(e["contest"] == own for e in s["contests"])
        s["contests"].append({"contest": own, "letters": letters})
        for line in o.get("provenance") or []:
            if line not in s.setdefault("provenance", []):
                s["provenance"].append(line)
        s["provenance"].append(f"{own} had a set of its own with the same 13 problems; united here (ruling 2026-12-08)")
        (ROOT / "problemsets" / f"{shared}.yaml").write_text(M.dump_set(s))
        own_path.unlink()
        c = next(c for c in doc["contests"] if c["id"] == own)
        assert c["problems"]["set"] == own
        c["problems"]["set"] = shared
        print(f"{own}: uses {shared}; {len(own_rows)} rows united")
    dump_series("mausa", doc, TOOL)
    return 0


if __name__ == "__main__":
    sys.exit(main())
