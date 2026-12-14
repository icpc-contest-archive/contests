#!/usr/bin/env python3
"""Fredrik 2026-12-14 ("Agreed"): the Vietnam Northern, Central and Southern provincial contests are mainline,
each the qualifier of the national contest of its year (they call themselves qualifying rounds: the 2017 Central
editorial is "Lời giải tham khảo ACM - ICPC vòng loại miền Trung", 2022 Northern's set "ICPC 2022 Northern
Round"). Moves the 28 contests of 2017-2026 from registry/non-mainline.yaml into three new series,
vietnam-northern, vietnam-central and vietnam-southern, with parent vietnam-national-<year> and its season. Dates
are not known. The registry is edited as text. Idempotent. Usage: python3 tools/vietnam_provincial_mainline_2026_12_14.py"""
import re, sys, yaml
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "vietnam_provincial_mainline_2026_12_14.py"
REG = ROOT / "registry" / "non-mainline.yaml"
NAMES = {"northern": "Northern", "central": "Central", "southern": "Southern"}


def main() -> int:
    text = REG.read_text()
    lines = text.split("\n")
    starts = [i for i, l in enumerate(lines) if l.startswith("- id: ")]
    keep, moved = [], []
    i = 0
    bounds = starts + [len(lines)]
    out = lines[:starts[0]] if starts else lines
    for a, b in zip(starts, bounds[1:]):
        block = lines[a:b]
        cid = block[0][6:].strip()
        if re.fullmatch(r"vietnam-(northern|central|southern)-\d{4}", cid):
            moved.append(yaml.safe_load("\n".join(block))[0])
        else:
            out += block
    if not moved:
        print("nothing to move"); return 0
    series = cat.load_series()
    nat = {c["id"]: c for c in series["vietnam-national"]["contests"]}
    for part, word in NAMES.items():
        sid = f"vietnam-{part}"
        doc = series.get(sid) or {"series": {"id": sid, "name": f"ICPC Vietnam {word} Provincial Programming Contest",
                                             "tier": "subregional", "region": "Asia Pacific", "naming": "season-start"},
                                  "contests": []}
        have = {c["id"] for c in doc["contests"]}
        for r in sorted((m for m in moved if m["id"].startswith(sid + "-")), key=lambda m: m["id"]):
            if r["id"] in have:
                continue
            year = r["id"].rsplit("-", 1)[1]
            parent = nat[f"vietnam-national-{year}"]
            c = {"id": r["id"], "season": parent["season"], "name": r["name"], "cms_ids": r.get("cms_ids", []),
                 "parent": parent["id"], "sources": r.get("sources", [])}
            c["notes"] = ("qualifier of the national contest of its year (Fredrik 2026-12-14); in the registry of "
                         "non-mainline contests 2026-12-12 to 2026-12-14; date not known")
            doc["contests"].append(c)
        doc["contests"].sort(key=lambda c: c["id"])
        cat.dump_series(sid, doc, tool=TOOL)
    REG.write_text("\n".join(out))
    print(f"{len(moved)} contests moved to vietnam-northern/central/southern")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
