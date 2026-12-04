#!/usr/bin/env python3
"""Ruling of 2026-12-05: `winners` is a role of its own, below `rankings` on the results ladder.

A `rankings` source becomes:
  winners  the champion or the top few places (fewer than 10): scope champion(s), top N<10, winners,
           medallists of a top-3/5 kind, "qualifier, runner-up ...";
  report   one university's own placings (team-history and achievements pages: Rice, UCF, MIT,
           Cornell, UNL, MIMUW, UC, "one team's place");
  teams    an unordered list of the teams that advanced or qualified;
and stays `rankings` otherwise (full lists, top 10 or more, one site's or one division's full list).
The scope text is kept. Idempotent; prints what it changed.
"""
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_winners_2026_12_05.py"


def decide(scope: str) -> str:
    sc = scope.lower()
    if "prize winners" in sc:
        return "rankings"                   # the NCPC prize lists (得獎名單) run past ten places
    if "university only" in sc:
        return "report"
    m = re.search(r"\btop[- ](\d+)\b", sc)
    if re.search(r"medallist", sc) and not re.search(r"\btop \d\b|top 5", sc):
        return "rankings"                   # medal lists run to about 12 places
    if m and int(m.group(1)) >= 10 and "of each" not in sc:
        return "rankings"
    if re.search(r"\b(ucf|rice|mit|unl|uc|mimuw)\b.*team|team.*\b(ucf|rice|mit|unl)\b|cornell's place|one team's place|mit's place", sc) \
            and not re.search(r"top-?\d|medallists|top \d", sc):
        return "report"
    if re.search(r"advanc|qualified for|classified for", sc):
        return "teams"
    if re.search(r"champion|winner|winning|\btop[- ]\d\b|runner-up|top five|top 6|top 8", sc):
        return "winners"
    return "rankings"


def main() -> int:
    series = cat.load_series()
    n = Counter()
    for sid, doc in series.items():
        changed = False
        for c in doc["contests"]:
            for s in cat.sources(c):
                if "rankings" not in s["roles"] or not s.get("scope"):
                    continue
                to = decide(s["scope"])
                if to == "rankings":
                    continue
                s["roles"] = sorted({r for r in s["roles"] if r != "rankings"} | {to}, key=lambda r: cat.RANK[r])
                c.setdefault("provenance", []).append(
                    f"{s['url']}: rankings -> {to} ({s['scope']}) (ruling of 2026-12-05: winners is a role of its own)")
                n[to] += 1
                print(f"{c['id']:30} {to:8} {s['scope']}")
                changed = True
        if changed:
            for c in doc["contests"]:
                cat.normalise_contest(c)
            cat.dump_series(sid, doc, TOOL)
    print(dict(n))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
