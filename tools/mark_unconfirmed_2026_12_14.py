#!/usr/bin/env python3
"""Mark the contests whose day or place is not confirmed (Fredrik, 2026-12-14: an unconfirmed day or place counts
on the contest data ladder, but never at the top level).

Until now "not confirmed" was wording in a provenance line (DEFINITIONS.md, "The date of a contest"; the rulings on
announced places). This writes it as a field the tools can read: `unconfirmed: [date]`, `[place]` or both.
  date   the contest's last provenance line about its date says the day is not confirmed, planned or announced
         (a later line that confirms the day takes the mark away: nwerc-1994);
  place  a provenance line about its location or sites says so, and no later line about them names another document
         (a line that only places the catalogue's own location text in the tree does not confirm anything).
Idempotent: the field is recomputed from the provenance on every run. Usage: python3 tools/mark_unconfirmed_2026_12_14.py [--write]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402

WORDS = re.compile(r"not confirmed|unconfirmed|planned|announced", re.I)
PLACE = re.compile(r"(location|sites?)\b", re.I)


def unconfirmed(c: dict) -> list[str]:
    lines = [str(p) for p in c.get("provenance") or []]
    dates = [p for p in lines if p.lower().startswith("date")]
    places = [p for p in lines if PLACE.match(p)]
    out = []
    if dates and WORDS.search(dates[-1]) and c.get("date"):
        out.append("date")
    marked = [i for i, p in enumerate(places) if WORDS.search(p)]
    if marked and not [p for p in places[marked[-1] + 1:] if "location text" not in p] and (c.get("sites") or c.get("location")):
        out.append("place")
    return out


def main() -> None:
    write, n, rows = "--write" in sys.argv, 0, []
    for sid, doc in load_series().items():
        changed = False
        for i, c in enumerate(doc["contests"]):
            u = unconfirmed(c)
            if (c.get("unconfirmed") or []) == u:
                rows += [(c["id"], u)] if u else []
                continue
            changed = True
            new = {k: v for k, v in c.items() if k != "unconfirmed"}
            if u:
                after = next(k for k in ("sites", "location", "date", "id") if k in new)
                new = {k2: v2 for k, v in new.items() for k2, v2 in ((k, v), *((("unconfirmed", u),) if k == after else ()))}
                rows.append((c["id"], u))
            doc["contests"][i] = new
        if changed:
            n += 1
            if write:
                dump_series(sid, doc, "mark_unconfirmed_2026_12_14.py")
    print(f"{len(rows)} contests marked: {sum('date' in u for _c, u in rows)} date, {sum('place' in u for _c, u in rows)} place; "
          f"{n} series files {'written' if write else 'would change'}")


if __name__ == "__main__":
    main()
