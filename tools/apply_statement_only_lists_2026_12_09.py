#!/usr/bin/env python3
"""The 38 statement-only sets made on 2026-12-08 get their problems, 2026-12-09.

  28 sets   problems, letters and count read from the statement held in statement-only
            (data/statement-only-problem-lists-2026-12-09.yaml); a set that has problems is left alone.
  10 sets   gran-premio-mexico-2020/2021/2024/2025 and gran-premio-centroamerica-2020..2025: the file held
            for each is byte for byte the Brazilian first phase's problem set of that year, which the Gran
            Premio round of that day shared. Those contests join the set brazil-first-phase-<year> with its
            letters, and the ten duplicate sets are retired (../_to_delete/problemsets-2026-12-09/).
A second run changes nothing.

    python3 tools/apply_statement_only_lists_2026_12_09.py
"""
from __future__ import annotations

import hashlib
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_statement_only_lists_2026_12_09.py"
PS = ROOT / "problemsets"
TRASH = ROOT.parent / "_to_delete" / "problemsets-2026-12-09"
GP = {"gran-premio-mexico": (2020, 2021, 2024, 2025), "gran-premio-centroamerica": (2020, 2021, 2022, 2023, 2024, 2025)}


def pid(u: str) -> str:
    return "p-" + hashlib.sha1(u.lower().encode()).hexdigest()[:8]


def main() -> int:
    data = yaml.safe_load((ROOT / "data" / "statement-only-problem-lists-2026-12-09.yaml").read_text())
    n = 0
    for sid, rows in data.items():
        f = PS / f"{sid}.yaml"
        doc = yaml.safe_load(f.read_text())
        if doc.get("problems"):
            continue
        doc["count"] = len(rows)
        doc["problems"] = [{"id": pid(r["uuid"]), "uuid": r["uuid"], "name": r["name"], "short_name": r["short_name"]} for r in rows]
        e = doc["contests"][0]
        if all("label" in r for r in rows):
            e["letters"] = {r["label"]: pid(r["uuid"]) for r in rows}
        else:
            doc["letters"] = "unknown"
        doc.setdefault("provenance", []).append(
            f"problems, labels and count read from the statement icpc-problem-archive/statement-only/{sid} (2026-12-09); new UUIDs")
        f.write_text(dump_set(doc))
        n += 1
    print(f"{n} sets got their problems")

    series = load_series()
    touched = set()
    for ser, years in GP.items():
        for y in years:
            cid, target = f"{ser}-{y}", f"brazil-first-phase-{y}"
            c = next(c for c in series[ser]["contests"] if c["id"] == cid)
            if (c.get("problems") or {}).get("set") == target:
                continue
            t = yaml.safe_load((PS / f"{target}.yaml").read_text())
            if not any(m["contest"] == cid for m in t["contests"]):
                host = next(m for m in t["contests"] if m["contest"] == target)
                t["contests"].append({"contest": cid, **{k: v for k, v in host.items() if k != "contest"}})
                t.setdefault("provenance", []).append(
                    f"{cid} is a member: the problem set held for it was this set's document, byte for byte; the Gran Premio "
                    "round of that day shared the Brazilian first phase's problems (2026-12-09)")
                (PS / f"{target}.yaml").write_text(dump_set(t))
            c["problems"] = {"set": target}
            touched.add(ser)
            old = PS / f"{cid}.yaml"
            if old.exists():
                TRASH.mkdir(parents=True, exist_ok=True)
                shutil.move(str(old), str(TRASH / old.name))
    for s in sorted(touched):
        dump_series(s, series[s], TOOL)
    print("series changed:", sorted(touched))
    return 0


if __name__ == "__main__":
    sys.exit(main())
