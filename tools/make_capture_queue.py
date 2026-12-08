#!/usr/bin/env python3
"""Build the capture queue for archive/tools/capture_urls.py (v2 semantics).

One item per capturable SOURCE address (ALL of them — the capture tool itself skips
work already done): {contest, kind, roles, url (catalogue source url), raw_url,
pinned_ts?, pivot}.
- kind: the source's primary capturable role — scoreboard/frozen_scoreboard/standings/
  rankings/problemset, or judge-<judge> for judge pages — which names the archive
  layout <contest>/<kind>/...; `roles` lists every role the address serves.
  A team list or report on a page of its own is captured as teams/report. Sources serving only
  web (or web plus a team list), and the standings pages of the ICPC CMS (an app: their copies
  are rendered from the API data, tools/bake_icpc_standings.py), are not single-page capture targets
  (websites go through make_site_queue.py) and are left out.
- raw_url: the origin URL (wayback links unwrapped)
- pinned_ts: when the catalogue names a snapshot (`as_of`), use it
- pivot: YYYYMMDD to anchor CDX snapshot selection — contest date when known,
  else July 1 of the name-year for fall contests (season == year+1), Jan 1 otherwise.

Needs pyyaml. Writes ../archive/capture-queue-<today>.json.
"""
from __future__ import annotations

import datetime
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import sys  # noqa: E402
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import RANK, RESULT_ROLES, archived, is_cms, load_contests, sources  # noqa: E402
from resources import unwrap  # noqa: E402

# roles captured as single pages, in archive-layout priority order
CAPTURE_ROLES = ("scoreboard", "frozen_scoreboard", "standings", "rankings", "winners", "problemset", "problem", "editorial")
# captured as single pages only when the address serves none of the roles above (2026-11-15): a team
# list or a report on its own page. Kept apart so an address that also serves a role above keeps its kind.
FALLBACK_ROLES = ("teams", "report")


def capture_kind(s: dict, skip: set[str] = frozenset()) -> str | None:
    """Archive artifact kind for a source: its highest-ranked capturable role
    (a problem set or problem on a judge -> judge-<judge>), or None when nothing on it is captured this way.
    Roles in `skip` are not considered."""
    if s["url"].lower().startswith("news:"):   # a Usenet message: taken from a newsgroup archive, never fetched
        return None
    if is_cms(s) or s.get("held_in"):   # held_in: a problem pack; its content is in the problem archive, never captured here
        return None
    roles = [r for r in s["roles"] if r in CAPTURE_ROLES and r not in skip]
    if not roles and not any(r in CAPTURE_ROLES or r == "web" for r in s["roles"]):
        roles = [r for r in s["roles"] if r in FALLBACK_ROLES]
    if not roles:
        return None
    r = min(roles, key=lambda r: RANK[r])
    return f"judge-{s['judge']}" if r in ("problemset", "problem") and s.get("judge") else r


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--fresh-days", type=int, default=0,
                    help="leave out sources that already have an archived copy AND were live-checked "
                         "within this many days (0 = include everything; the capture tool still dedupes)")
    args = ap.parse_args()
    cutoff = (datetime.date.today() - datetime.timedelta(days=args.fresh_days)).isoformat() if args.fresh_days else None
    queue, stats = [], Counter()
    for c in load_contests().values():
        if c.get("status") == "upcoming":
            continue
        year = int(c["id"].rsplit("-", 1)[1])
        if c.get("date"):
            pivot = c["date"].replace("-", "")
        elif c.get("season") == year + 1:
            pivot = f"{year}0701"
        else:
            pivot = f"{year}0101"

        def add(kind: str, roles: list[str], url: str, as_of):
            item = {"contest": c["id"], "kind": kind, "roles": roles, "url": url, "pivot": pivot}
            raw, ts, via = unwrap(url)
            item["raw_url"] = raw
            ts = as_of or ts
            if ts:
                item["pinned_ts"] = ts
                stats["pinned via as_of"] += 1
            else:
                stats["cdx pick needed"] += 1
            if via:
                stats["wrapper url still in catalogue (run migrate_resources)"] += 1
            stats[f"{kind} item"] += 1
            queue.append(item)

        for s in sources(c):
            # --fresh-days: `archived` tracks the result-tier capture of the address, so a
            # fresh source drops its result roles from consideration; the address stays
            # queued when it also serves a problemset / judge page (as before the sources model)
            fresh = bool(cutoff and archived(s) and (s.get("url_checked") or "") >= cutoff)
            kind = capture_kind(s, set(RESULT_ROLES) if fresh else frozenset())
            if kind is not None:
                add(kind, list(s["roles"]), s["url"], s.get("as_of"))
            elif fresh and capture_kind(s) is not None:
                stats[f"left out: archived + checked within {args.fresh_days}d"] += 1
    out = ROOT.parent / "archive" / f"capture-queue-{datetime.date.today().isoformat()}.json"
    out.write_text(json.dumps({"generated": datetime.date.today().isoformat(),
                               "queue": queue}, indent=1))
    print(dict(stats), "| total:", len(queue), "->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
