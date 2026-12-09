#!/usr/bin/env python3
"""Held copies and descriptions follow their source to the round contest (rulings of 2026-12-09).

When the rounds of an event became contests (Croatia 2014, Urals 2002-2004, Gran Premio de México
2015-2026), the sources about one round moved to the round's entry, but their copies in ../archive and
their descriptions stayed filed under the event. This moves them:

- a capture in ../archive/index.json filed under an event, whose address is no longer a source of the
  event and is a source of exactly one of its rounds, moves to
  ../archive/<round series>/<round>/<artifact>/<capture>/ (folder, manifest.json, index.json);
- the `archived:` paths of the round's sources follow;
- the description of such a source moves from the event's file in data/source-descriptions to the round's,
  with its `copy` path.

    python3 tools/move_round_copies_2026_12_09.py [--dry-run]
    then: python3 tools/build_resources.py && python3 tools/publish_by_role.py && python3 tools/validate.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_contests, load_series  # noqa: E402
from describe_apply import Lit, _Dumper  # noqa: E402
from resources import norm_key  # noqa: E402

TOOL = "move_round_copies_2026_12_09.py"
ARCHIVE = ROOT.parent / "archive"
D = ROOT / "data" / "source-descriptions"
DRY = "--dry-run" in sys.argv


def is_round(cid: str) -> bool:
    return "-round-" in cid or "-repechaje-" in cid


def dump_desc(f: Path, doc: dict) -> None:
    for e in doc["sources"]:
        e["description"] = Lit(e["description"])
    f.parent.mkdir(exist_ok=True)
    f.write_text("# Written by tools/describe_apply.py from readings of the copies we hold. See README.md in data/source-descriptions.\n"
                 + yaml.dump(doc, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=10000))


def main() -> int:
    contests = load_contests()
    rounds = {}
    for cid, c in contests.items():
        if is_round(cid) and c.get("parent"):
            rounds.setdefault(c["parent"], set()).add(cid)
    cites = {}
    for cid, c in contests.items():
        for s in c.get("sources") or []:
            cites.setdefault(norm_key(s["url"]), set()).add(cid)

    def home(event: str, url: str):
        homes = cites.get(norm_key(url), set())
        if event in homes:
            return None
        mine = homes & rounds[event]
        return next(iter(mine)) if len(mine) == 1 else None

    ip = ARCHIVE / "index.json"
    index = json.loads(ip.read_text())
    moves = {}  # old dir -> new dir (archive-relative)
    for cap in index["captures"]:
        ev = cap["contest"]
        if ev not in rounds or not cap.get("url"):
            continue
        to = home(ev, cap["url"])
        if not to:
            continue
        parts = cap["path"].split("/")
        old = "/".join(parts[:4])
        new = "/".join([contests[to]["_series"], to] + parts[2:4])
        if moves.setdefault(old, new) != new:
            raise SystemExit(f"{old}: two homes")
        cap["contest"] = to
        cap["path"] = new + cap["path"][len(old):]
    for old, new in sorted(moves.items()):
        print("copy", old, "->", new)
        if DRY:
            continue
        src, dst = ARCHIVE / old, ARCHIVE / new
        if dst.exists():
            raise SystemExit(f"{dst} exists")
        dst.parent.mkdir(parents=True, exist_ok=True)
        src.rename(dst)
        mf = dst / "manifest.json"
        if mf.exists():
            m = json.loads(mf.read_text())
            m["contest"] = new.split("/")[1]
            mf.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
    if moves and not DRY:
        ip.write_text(json.dumps(index, indent=1, ensure_ascii=False) + "\n")

    def repath(p: str) -> str:
        for old, new in moves.items():
            if p == old or p.startswith(old + "/"):
                return new + p[len(old):]
        return p

    series = load_series()
    touched = set()
    for sid, doc in series.items():
        for c in doc["contests"]:
            if not is_round(c["id"]):
                continue
            for s in c.get("sources") or []:
                if s.get("archived"):
                    new = [repath(p) for p in s["archived"]]
                    if new != s["archived"]:
                        s["archived"] = new
                        touched.add(sid)
    n = 0
    for ev in sorted(rounds):
        f = D / contests[ev]["_series"] / f"{ev}.yaml"
        if not f.exists():
            continue
        doc = yaml.safe_load(f.read_text())
        keep = []
        for e in doc.get("sources") or []:
            to = home(ev, e["url"])
            if not to:
                keep.append(e)
                continue
            e["copy"] = repath(e["copy"])
            print("description", ev, "->", to, e["url"])
            n += 1
            if DRY:
                continue
            tf = D / contests[to]["_series"] / f"{to}.yaml"
            tdoc = yaml.safe_load(tf.read_text()) if tf.exists() else {"contest": to, "sources": []}
            if not any(norm_key(x["url"]) == norm_key(e["url"]) for x in tdoc["sources"]):
                tdoc["sources"].append(e)
                dump_desc(tf, tdoc)
        if len(keep) != len(doc.get("sources") or []) and not DRY:
            doc["sources"] = keep
            dump_desc(f, doc)
    if not DRY:
        for sid in sorted(touched):
            dump_series(sid, series[sid], TOOL)
    print(f"{len(moves)} copies, {n} descriptions, series with new paths: {sorted(touched)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
