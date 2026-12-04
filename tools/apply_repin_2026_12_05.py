#!/usr/bin/env python3
"""Run5 follow-up (2026-12-05): sources whose `as_of` pins a copy that is worse than the live copy
an earlier round described (an empty Luogu app shell, a Codeforces bot check, a page captured before
the results went up, the goo.gl sunset notice). The earlier description was read from the live copy
and is right for it, so `as_of` moves to that live capture, and run5's reading of the pinned copy is
taken out of the run (marked no-copy in run5's pack and result, originals kept in run5/_repinned/)
so that describe_apply keeps the earlier description.
Usage: apply_repin_2026_12_05.py RUN5_DIR [--write]. Idempotent.
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

CASES = [("aec-2019", 5), ("aec-2020", 4), ("aec-2021", 2), ("aec-2021", 5), ("aec-2022", 3), ("bapc-2020", 5),
         ("germany-2025", 2), ("gran-premio-centroamerica-2026", 2), ("hangzhou-2024", 5), ("macau-2021", 9),
         ("nanjing-2021", 8), ("nanjing-2022", 7), ("nanjing-2023", 7), ("nanjing-2024", 5), ("naq-2024", 4),
         ("nerc-2021", 8), ("qingdao-2018", 8), ("seerc-2018", 7), ("seerc-2019", 8), ("shanghai-2020", 4),
         ("shanghai-2021", 2), ("ukraine-2017", 2), ("xian-2025", 4), ("mausa-1999", 2), ("nena-2021", 3),
         ("nerc-2020", 2), ("nerc-2023", 2), ("vietnam-2018", 4)]


def live_ts(url):
    res = json.loads((ROOT / "data" / "resources.json").read_text())["locators"]
    from content_check_pack import norm_key
    L = {norm_key(x["url"]): x for x in res.values()}.get(norm_key(url)) or {}
    best = None
    for r in (L.get("resources") or {}).values():
        for c in r.get("captures") or []:
            if c.get("source") != "live":
                continue
            m = json.loads((ARCH / c["path"]).parent.joinpath("manifest.json").read_text()) if (ARCH / c["path"]).is_file() else {}
            f = m.get("fetched") or c.get("fetched") or ""
            ts = "".join(ch for ch in f[:19] if ch.isdigit()).ljust(14, "0")[:14]
            if not best or ts > best[0]:
                best = (ts, c["path"])
    return best


def main():
    run, write = Path(sys.argv[1]), "--write" in sys.argv
    series = cat.load_series()
    where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    dirty = set()
    for cid, n in CASES:
        pack = json.loads((run / cid / "pack.json").read_text())
        q = next(s for s in pack["sources"] if s["n"] == n)
        sid, c = where[cid]
        s = cat.find_source(c, q["url"])
        best = live_ts(q["url"])
        print(f"{cid} s{n}: as_of {s.get('as_of')} -> {best[0] if best else None}  ({best[1] if best else 'NO LIVE COPY'})")
        if not (write and best and s):
            continue
        if s.get("as_of") != best[0]:
            s["as_of"] = best[0]
            dirty.add(sid)
        if q.get("copy") is not None:
            keep = run / "_repinned" / cid
            keep.mkdir(parents=True, exist_ok=True)
            for f in ("pack.json", "result.json"):
                if not (keep / f).exists():
                    shutil.copy2(run / cid / f, keep / f)
            res = json.loads((run / cid / "result.json").read_text())
            r = next(x for x in res["sources"] if x["n"] == n)
            q["copy"] = None
            r.update(verdict="no-copy", roles=[], description=None,
                     evidence=f"Taken out after the run: as_of re-pinned to the live copy the earlier round described ({TOOL})")
            (run / cid / "pack.json").write_text(json.dumps(pack, indent=1, ensure_ascii=False) + "\n")
            (run / cid / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    for sid in sorted(dirty):
        cat.dump_series(sid, series[sid], TOOL)
    print("series written:", sorted(dirty))


TOOL = "apply_repin_2026_12_05.py"
if __name__ == "__main__":
    main()
