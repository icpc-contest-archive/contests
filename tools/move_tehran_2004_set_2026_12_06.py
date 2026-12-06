#!/usr/bin/env python3
"""https://icpc.ir/2005/problems/all-problems.zip holds the problems of 2004, not of 2005.

The 2005 site's problems page links it as "all problems", but the eight statements in it (A-H) are headed
"29th ACM ICPC, 2004-2005, Asia Region, Tehran Site, 1-3 Dec. 2004" and their titles are those of
tehran-2004's set (opened 2026-12-06). The test cases beside it (tc05.zip, A-J) are of 2005. So the
address is a source of tehran-2004, not of tehran-2005; data/removed-sources.json keeps the copy filed
under tehran-2005 from bringing it back there. Idempotent.

Usage: python3 tools/move_tehran_2004_set_2026_12_06.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "move_tehran_2004_set_2026_12_06.py"
URL = "https://icpc.ir/2005/problems/all-problems.zip"
NOTE = ("the eight statements A-H of 2004 (headed \"1-3 Dec. 2004\"); served on the 2005 site, whose problems page "
        "links it as \"all problems\" (opened 2026-12-06)")


def main() -> int:
    doc = cat.load_series()["tehran"]
    by = {c["id"]: c for c in doc["contests"]}
    src = next((s for s in by["tehran-2005"].get("sources") or [] if s["url"] == URL), None)
    if src:
        by["tehran-2005"]["sources"].remove(src)
        src["note"] = NOTE
        if not any(s["url"] == URL for s in by["tehran-2004"].get("sources") or []):
            by["tehran-2004"].setdefault("sources", []).append(src)
            cat.sort_sources(by["tehran-2004"])
        cat.dump_series("tehran", doc, TOOL)
        print("moved to tehran-2004")
    rp = ROOT / "data" / "removed-sources.json"
    removed = json.loads(rp.read_text())
    if URL not in removed.setdefault("tehran-2005", []):
        removed["tehran-2005"].append(URL)
        rp.write_text(json.dumps(removed, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
