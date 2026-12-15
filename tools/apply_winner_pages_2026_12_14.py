#!/usr/bin/env python3
"""Web-only sources whose own page states results get the role of what the page shows.

Decision 24 (a page gets the roles of what it shows itself) and decision 25 (a page that names the
winners is `winners` plus `report`, with a scope). Rows: data/winner-pages-2026-12-14.json, each read
from the copy its description names. Before a row is applied the tool opens that copy again and
looks for the row's `must` text; a row whose text is not found is not applied.
ECNA's home pages of 2002 to 2009 carry a table of the first 10 to 15 teams with problems solved and
total time: `standings` with a scope.

  python3 tools/apply_winner_pages_2026_12_14.py [--write]
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT.parent / "replay" / "tools"))
import catalogue as cat  # noqa: E402
import bake  # noqa: E402

TOOL = "apply_winner_pages_2026_12_14.py"


def text_of(row: dict) -> str:
    m = json.loads((ARCH / row["copy"] / "site-manifest.json").read_text())
    p = m["pages"][row["page"]]
    raw = (ARCH / row["copy"] / "files" / p["file"]).read_bytes()
    raw, _how = bake.decoded(raw)
    raw, _enc = bake.to_utf8(raw, str(p.get("ctype") or ""), row["url"])
    t = raw.decode("utf-8", "replace")
    t = re.sub(r"(?is)<(script|style).*?</\1>", "", t)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


def main() -> int:
    write = "--write" in sys.argv
    data = json.loads((ROOT / "data" / "winner-pages-2026-12-14.json").read_text())
    series = cat.load_series()
    where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    touched, done, skipped = set(), 0, []
    for row in data["rows"]:
        if row["contest"] not in where:
            skipped.append((row["contest"], row["url"], "not a catalogue contest"))
            continue
        sid, c = where[row["contest"]]
        s = next((x for x in cat.sources(c) if x["url"] == row["url"] and str(x.get("as_of") or "") == str(row.get("as_of") or "")), None)
        if s is None:
            skipped.append((row["contest"], row["url"], "no such source"))
            continue
        if not re.search(row["must"], text_of(row), re.S):
            skipped.append((row["contest"], row["url"], "the text was not found in the copy"))
            continue
        roles = set(s.get("roles") or [])
        if set(row["add_roles"]) <= roles:
            continue
        if roles & set(cat.RESULT_ROLES):
            skipped.append((row["contest"], row["url"], f"has a result role already: {sorted(roles)}"))
            continue
        s["roles"] = sorted(roles | set(row["add_roles"]), key=cat.RANK.get)
        if not s.get("scope"):
            s["scope"] = row["scope"]
        what = "a table of the first teams with problems solved and time" if "standings" in row["add_roles"] else "the first teams"
        line = f"the page itself states {what} (read 2026-12-14)"
        s["note"] = f"{s['note']}; {line}" if s.get("note") else line
        new = cat.normalise_source(s)
        s.clear()
        s.update(new)
        touched.add(sid)
        done += 1
    for a in skipped:
        print("skipped:", *a)
    print(f"{done} sources re-filed in {len(touched)} series; {len(skipped)} skipped" + ("" if write else " (dry run)"))
    if write:
        for sid in sorted(touched):
            cat.dump_series(sid, series[sid], TOOL)
    return 0


if __name__ == "__main__":
    sys.exit(main())
