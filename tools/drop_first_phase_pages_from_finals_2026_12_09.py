#!/usr/bin/env python3
"""The first phase's page is no problem set of the Brazilian final (2026-12-09).

brazil-2005, -2006 and -2007 (the finals) each carried https://maratona.sbc.org.br/hist/<year>/primeira-fase/
as a `problemset` source, added by the content check because the year's index links it. The page is the
first phase's: it lists the first phase's problems, test data and site results, and the first-phase
contest of the year already cites it (`teams`). Rule 5 of decision 56: the contest in the address must
match. The source leaves the final and is listed in data/removed-sources.json so that
enrich_from_archive.py does not make it again. Idempotent.
Usage: python3 tools/drop_first_phase_pages_from_finals_2026_12_09.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "drop_first_phase_pages_from_finals_2026_12_09.py"
YEARS = (2005, 2006, 2007)


def main() -> int:
    series = cat.load_series()
    doc = series["brazil"]
    first = {c["id"]: c for c in series["brazil-first-phase"]["contests"]}
    rp = ROOT / "data" / "removed-sources.json"
    removed = json.loads(rp.read_text())
    n = 0
    for c in doc["contests"]:
        for y in YEARS:
            if c["id"] != f"brazil-{y}":
                continue
            url = f"https://maratona.sbc.org.br/hist/{y}/primeira-fase/"
            assert cat.find_source(first[f"brazil-first-phase-{y}"], url), f"the first phase of {y} does not cite its page"
            if not any(s["url"] == url for s in c.get("sources") or []):
                continue
            c["sources"] = [s for s in c["sources"] if s["url"] != url]
            c.setdefault("provenance", []).append(
                f"{url} is no longer a source (2026-12-09): it is the first phase's page, with the first phase's "
                f"problems and results, and stays a source of brazil-first-phase-{y}")
            removed.setdefault(c["id"], [])
            if url not in removed[c["id"]]:
                removed[c["id"]].append(url)
            n += 1
    if n:
        cat.dump_series("brazil", doc, TOOL)
        rp.write_text(json.dumps(removed, indent=1, ensure_ascii=False) + "\n")
    print(n, "sources left the finals")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
