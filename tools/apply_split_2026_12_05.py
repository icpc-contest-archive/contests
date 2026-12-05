#!/usr/bin/env python3
"""Ruling of 2026-12-05: one address meant at two times is two sources, also within one contest.

south-pacific-2015 cites sppcontests.org/archive/2015-icpc-results/: the Wayback copy of 2025-07-09
holds the three Divisional scoreboards and the Regional Final's top four in prose (winners, report);
the live copy of 2026-09-01 holds the Regional Final's 12-team table (standings). Each becomes a
source of its own with its own copy; the description read from the 2025 copy names its time.
Idempotent.
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

URL = "https://sppcontests.org/archive/2015-icpc-results/"
OLD, NEW = "20250709002817", "20260901082601"
OLD_COPY = "south-pacific/south-pacific-2015/standings/20250709-wayback-36be9a70/page.html"
NEW_COPY = "south-pacific/south-pacific-2015/standings/2026-09-01-live-33461cab/page.html"


def main() -> int:
    series = cat.load_series()
    c = next(c for c in series["south-pacific"]["contests"] if c["id"] == "south-pacific-2015")
    a = cat.find_source(c, URL, OLD)
    if a:
        a["roles"] = ["winners", "report"]
        a["scope"] = "the Regional Final's top four; scoreboards of the Western, Central and Eastern Divisional contests"
        a["archived"] = [OLD_COPY]
    if not cat.find_source(c, URL, NEW):
        b = {"url": URL, "roles": ["standings"], "scope": "Regional Final", "as_of": NEW, "archived": [NEW_COPY],
             "url_state": a.get("url_state") if a else None, "url_checked": a.get("url_checked") if a else None,
             "note": "the address as it is now: the Regional Final's table; not read yet (ruling of 2026-12-05)"}
        c["sources"].insert(c["sources"].index(a) + 1 if a else len(c["sources"]), {k: v for k, v in b.items() if v})
    cat.dump_series("south-pacific", series["south-pacific"], "apply_split_2026_12_05.py")
    f = ROOT / "data" / "source-descriptions" / "south-pacific" / "south-pacific-2015.yaml"
    t = f.read_text()
    anchor = f"- url: {URL}\n  read:"
    if anchor in t:
        t = t.replace(anchor, f"- url: {URL}\n  as_of: '{OLD}'\n  read:", 1)
        f.write_text(t)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
