#!/usr/bin/env python3
"""Merge the catalogue fragments written by the workers that filed the Wayback sweep's parked finds (2026-12-10).

Each fragment (LS/catalogue-fragments/<group>-fragment.yaml) may hold:
  registry_entries   new non-mainline contests (appended to registry/non-mainline.yaml as text, so no other entry
                     is re-wrapped)
  registry_updates   {id, add, note}: keys added to an existing registry or series contest (lists extended without
                     duplicates, mappings merged, other keys set only when absent; `next`/`prev` set)
  series_entries     {series id: [contests]}: new mainline contests, placed in date order
  series_updates     as registry_updates, for series contests
  problemsets        {set id: set}: new problem sets (an existing set file is never overwritten; a set naming a
                     contest the catalogue does not have is held back and listed)
  problemset_updates {id, set: {holdings keys}, note}: repo and holdings of an existing set (a provenance line added)
  questions          listed, not applied
Ids already in the catalogue are skipped. A CMS id that a merged contest now carries leaves registry/cms-triage.yaml. A second run changes nothing.

Usage: python3 tools/merge_sweep_fragments_2026_12_10.py FRAGMENT.yaml ... [--write]
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import Dumper, dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "merge_sweep_fragments_2026_12_10.py"
REG = ROOT / "registry" / "non-mainline.yaml"
WRITE = "--write" in sys.argv


def dump_item(e: dict) -> str:
    return yaml.dump([e], Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100)


def clean_sources(srcs: list) -> None:
    """`held_in` marks a pack of problem material; a statement-only document is not one (DEFINITIONS.md)."""
    for s in srcs or []:
        if "held_in" in s and set(s.get("contains") or []) <= {"statement"}:
            s.pop("held_in")


def merge(c: dict, add: dict) -> bool:
    clean_sources(add.get("sources"))
    changed = False
    for k, v in add.items():
        if k == "sources":
            have = {(s.get("url"), s.get("as_of")) for s in c.get("sources") or []}
            for s in v:
                if (s.get("url"), s.get("as_of")) not in have:
                    c.setdefault("sources", []).append(s); changed = True
        elif isinstance(v, list):
            cur = c.setdefault(k, [])
            for x in v:
                if x not in cur:
                    cur.append(x); changed = True
        elif isinstance(v, dict) and isinstance(c.get(k), dict):
            for kk, vv in v.items():
                if c[k].get(kk) != vv:
                    if kk in c[k]:
                        print(f"  ! {c['id']}.{k}.{kk}: kept {c[k][kk]!r}, fragment has {vv!r}")
                        continue
                    c[k][kk] = vv; changed = True
        elif c.get(k) is None:
            c[k] = v; changed = True
        elif c[k] != v and k in ("next", "prev"):
            print(f"  ! {c['id']}.{k}: kept {c[k]!r}, fragment has {v!r}")
    return changed


def main() -> int:
    frags = [Path(a) for a in sys.argv[1:] if not a.startswith("--")]
    series = load_series()
    by_series = {c["id"]: (sid, c) for sid, d in series.items() for c in d["contests"]}
    text = REG.read_text()
    reg = yaml.safe_load(text)["non_mainline_contests"]
    by_reg = {c["id"]: c for c in reg}
    touched_series, reg_new, reg_changed, touched_contests = set(), [], set(), set()
    sets_dir = ROOT / "problemsets"
    questions, pending_sets, held = [], [], []
    for f in frags:
        d = yaml.safe_load(f.read_text()) or {}
        print(f"== {f.name}")
        for e in d.get("registry_entries") or []:
            if e["id"] in by_reg or e["id"] in by_series:
                print("  skip existing", e["id"]); continue
            clean_sources(e.get("sources"))
            reg_new.append(e); by_reg[e["id"]] = e
        se = d.get("series_entries") or {}
        if isinstance(se, list):  # [{series, entry}]
            grouped: dict = {}
            for x in se:
                grouped.setdefault(x["series"], []).append(x["entry"])
            se = grouped
        for sid, entries in se.items():
            for e in entries:
                if e["id"] in by_series or e["id"] in by_reg:
                    print("  skip existing", e["id"]); continue
                clean_sources(e.get("sources"))
                cs = series[sid]["contests"]
                cs.append(e)
                cs.sort(key=lambda c: (c.get("season", 0), c.get("date", ""), c["id"]))
                i = cs.index(e)  # link the new edition between its neighbours
                if i + 1 < len(cs) and "next" not in e:
                    e["next"] = cs[i + 1]["id"]
                if i > 0 and cs[i - 1].get("next") in (None, e.get("next")):
                    cs[i - 1]["next"] = e["id"]
                by_series[e["id"]] = (sid, e); touched_series.add(sid); touched_contests.add(e["id"])
                print("  series entry", e["id"])
        for u in (d.get("registry_updates") or []) + (d.get("series_updates") or []):
            cid = u["id"]
            if cid in by_reg:
                if merge(by_reg[cid], u.get("add") or {}):
                    reg_changed.add(cid); print("  registry update", cid)
            elif cid in by_series:
                sid, c = by_series[cid]
                if merge(c, u.get("add") or {}):
                    touched_series.add(sid); touched_contests.add(cid); print("  series update", cid)
            else:
                print("  ! update of unknown contest", cid)
        pending_sets.append((f, d))
    for f, d in pending_sets:
        for sid, s in (d.get("problemsets") or {}).items():
            p = sets_dir / f"{sid}.yaml"
            if p.exists():
                print("  set exists, skipped", sid); continue
            missing = [m["contest"] for m in s.get("contests") or [] if m["contest"] not in by_reg and m["contest"] not in by_series]
            if missing:
                held.append((sid, missing)); continue
            if WRITE:
                p.write_text(dump_set(s))
            print("  new set", sid)
        for u in d.get("problemset_updates") or []:
            p = sets_dir / f"{u['id']}.yaml"
            s = yaml.safe_load(p.read_text())
            new = {k: v for k, v in (u.get("set") or u.get("add") or {}).items() if s.get(k) != v}
            if new:
                s.update(new)
                s.setdefault("provenance", []).append(f"{u['note']} (sweep parked finds 2026-12-10)")
                if WRITE:
                    p.write_text(dump_set(s))
                print("  set update", u["id"], new)
        questions += [(f.name, q) for q in d.get("questions") or []]
    if WRITE:
        for sid in sorted(touched_series):
            dump_series(sid, series[sid], TOOL)
        if reg_changed:
            lines = text.split("\n")
            starts = [i for i, l in enumerate(lines) if l.startswith("- id: ")]
            for cid in reg_changed:
                if cid not in {e["id"] for e in reg_new}:
                    i = next(i for i in starts if lines[i] == f"- id: {cid}")
                    j = next((k for k in starts if k > i), None)
                    j = j if j is not None else len(lines) - (0 if lines[-1] else 1)
                    lines[i:j] = dump_item(by_reg[cid]).rstrip("\n").split("\n")
                    starts = [k for k, l in enumerate(lines) if l.startswith("- id: ")]
            text = "\n".join(lines)
        if reg_new:
            text = text.rstrip("\n") + "\n" + "".join(dump_item(e) for e in reg_new)
        REG.write_text(text)
        carried = {i for e in reg_new for i in e.get("cms_ids") or []}
        carried |= {i for c in by_reg.values() for i in c.get("cms_ids") or [] if c["id"] in reg_changed}
        carried |= {i for cid in touched_contests for i in by_series[cid][1].get("cms_ids") or []}
        tri = ROOT / "registry" / "cms-triage.yaml"
        tl = tri.read_text().split("\n")
        out, skip, gone = [], False, []
        for l in tl:
            if l.startswith("- cms_id: "):
                n = int(l.split(":")[1])
                skip = n in carried
                if skip:
                    gone.append(n)
            elif l and not l.startswith(" "):
                skip = False
            if not skip:
                out.append(l)
        if gone:
            tri.write_text("\n".join(out))
            print("cms-triage: removed", gone)
    print(f"registry: {len(reg_new)} new, {len(reg_changed)} updated; series files: {sorted(touched_series)}")
    for sid, missing in held:
        print("HELD set", sid, "(no contest", ", ".join(missing) + ")")
    for name, q in questions:
        print(f"Q [{name}] {q if isinstance(q, str) else yaml.safe_dump(q, allow_unicode=True, width=200).strip()}"[:600])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
