#!/usr/bin/env python3
"""Drop the UUIDs we made up (ruling of 2026-12-14).

Tools of 2026-12-05 to 2026-12-12 gave problems read off statements or status.yaml files new version-4 UUIDs, to
derive their permanent ids. Those UUIDs belong to no package. A row's UUID is dropped when it is in no
problems/*/problem.yaml of icpc-problem-archive, in no Kattis export under data/import/, and in no old Kattis
problem; the row keeps its id. Each set that loses UUIDs gets a provenance line.

    python3 tools/drop_made_up_uuids_2026_12_14.py <problem-archive dir> <old-kattis-problems.json>
"""
import glob, json, re, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402

U = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
real = set()
for py in glob.glob(sys.argv[1] + "/*/problems/*/problem.yaml"):
    real |= set(U.findall(open(py, errors="ignore").read().lower()))
for f in (ROOT / "data" / "import").glob("*.json"):
    real |= set(U.findall(f.read_text().lower()))
real |= {r["uuid"] for r in json.load(open(sys.argv[2]))}
total = sets = 0
for f in sorted((ROOT / "problemsets").glob("*.yaml")):
    doc = yaml.safe_load(f.read_text())
    n = 0
    for p in doc.get("problems") or []:
        if p.get("uuid") and p["uuid"].lower() not in real:
            del p["uuid"]
            n += 1
    if n:
        doc.setdefault("provenance", []).append(
            f"{n} UUID{'s' if n > 1 else ''} we had made up dropped: no package carries them (ruling of 2026-12-14)")
        f.write_text(dump_set(doc))
        total += n
        sets += 1
print(total, "UUIDs dropped in", sets, "sets")
