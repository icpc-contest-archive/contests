#!/usr/bin/env python3
"""brazil-2004 and south-america-2004 become one set, latam-2004 (open issue 3, 2026-12-06).

The two contests are the two sites of the 2004 South American regional (13 November 2004): one problem
set, as every later year (ruling of 2026-11-12, tools/merge_problemsets.py), which began with 2005. The
two sets already hold the same eight problems under the same ids. south-america-2004's letters were not
known; our copy of its statement (south-america/south-america-2004/problemset/20050212-wayback-cbb372bf/
problem_set2004_v6.pdf, "ACM International Collegiate Programming Contest 2004, South American Regional")
letters them A-H as brazil-2004's. Rows are united (judge links, aliases); the brazil-2004 rows' titles
are kept (the two differ only in an apostrophe's glyph). The old set ids become aliases of latam-2004;
the old files go to ../_to_delete/problemsets-merged-2026-12-06/. Idempotent.
"""
import shutil
import sys
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "merge_latam_2004.py"
HEAD = "# Problem set (DEFINITIONS.md, Problems): holdings, member contests with letter maps, problems.\n"
TRASH = ROOT.parent / "_to_delete" / "problemsets-merged-2026-12-06"
PD = ROOT / "problemsets"


def norm(t):
    t = unicodedata.normalize("NFKD", (t or "").replace("’", "'")).casefold()
    return "".join(ch for ch in t if ch.isalnum() and unicodedata.category(ch) != "Mn")


def main() -> int:
    if (PD / "latam-2004.yaml").exists():
        print("nothing to do")
        return 0
    br, sa = (yaml.safe_load((PD / f"{s}-2004.yaml").read_text()) for s in ("brazil", "south-america"))
    if br.get("count") != sa.get("count") or {norm(p["name"]) for p in br["problems"]} != {norm(p["name"]) for p in sa["problems"]}:
        raise SystemExit("the two lists are not the same list: nothing written")
    if [e["contest"] for e in br["contests"]] != ["brazil-2004"] or [e["contest"] for e in sa["contests"]] != ["south-america-2004"]:
        raise SystemExit("unexpected contests: nothing written")
    letters = dict(br["contests"][0]["letters"])
    sa_by = {norm(p["name"]): p for p in sa["problems"]}
    rows = []
    for p in br["problems"]:
        q = sa_by[norm(p["name"])]
        row = dict(p)
        if q["id"] != p["id"]:
            row["aliases"] = sorted(set(p.get("aliases") or []) | {q["id"]} | set(q.get("aliases") or []))
        have = {(j["judge"], j["url"]) for j in p.get("judges") or []}
        row["judges"] = list(p.get("judges") or []) + [j for j in q.get("judges") or [] if (j["judge"], j["url"]) not in have]
        for k, v in q.items():
            if k not in row:
                row[k] = v
        rows.append(row)
    doc = {"id": "latam-2004", "name": "Latin America regional 2004", "aliases": ["brazil-2004", "south-america-2004"],
           "count": br["count"],
           "contests": [{"contest": "brazil-2004", "letters": letters}, {"contest": "south-america-2004", "letters": dict(letters)}],
           "problems": rows,
           "provenance": (br.get("provenance") or []) + (sa.get("provenance") or []) + [
               "2026-12-06: made from brazil-2004 and south-america-2004, the two sites of the 2004 South American "
               "regional: one problem set for every site of the regional; south-america-2004's letters A-H read from "
               "our copy of its statement (south-america/south-america-2004/problemset/20050212-wayback-cbb372bf/"
               f"problem_set2004_v6.pdf), as brazil-2004 (tools/{TOOL})"]}
    for k in ("statement", "data", "solutions", "package", "complete", "repo"):
        for s in (br, sa):
            if k in s and k not in doc:
                doc[k] = s[k]
    (PD / "latam-2004.yaml").write_text(HEAD + yaml.dump(doc, Dumper=cat.Dumper, sort_keys=False, allow_unicode=True, width=100))
    TRASH.mkdir(parents=True, exist_ok=True)
    for s in ("brazil-2004", "south-america-2004"):
        shutil.move(str(PD / f"{s}.yaml"), str(TRASH / f"{s}.yaml"))
    series = cat.load_series()
    for sid, d in series.items():
        hit = False
        for c in d["contests"]:
            if c["id"] in ("brazil-2004", "south-america-2004"):
                c.setdefault("problems", {})["set"] = "latam-2004"
                hit = True
        if hit:
            cat.dump_series(sid, d, TOOL)
    print("latam-2004 written; brazil-2004 and south-america-2004 merged")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
