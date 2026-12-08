#!/usr/bin/env python3
"""Problem-set copies that no contest cites (Fredrik, 2026-12-08: re-home what has a home, hold the rest).

The check of 2026-12-08 found 37 copies (33 addresses) in the problem-set folder of a contest that no
longer cites them and that no other contest cites either.

1. Re-homed: the document is of a contest the catalogue has. It becomes a problem-set source there and
   its copies move to that contest's folder.
     north-russia 2019, 2022, 2023, 2024  nwq-YYYY-statements  -> north-russia-qualification-YYYY
     japan-2014  icpc.jp/2014/domestic/problems/               -> japan-domestic-2014
2. Left where they are (listed in the report, not touched): cerc-2000 and scusa-2001 (the same page the
   contest cites, at its index.html address), and the Taiwan NCPC group files of 2006 and 2007 (they may
   be those contests' sets; the text of 95C/96C names 2005; needs a look).
3. Held: everything else moves to ../archive/_uncited/<its old path>, leaves index.json, and is listed in
   ../archive/_uncited/index.json with its address and the contest it was filed under. Nothing is deleted.
A copy that is published on the replay site is not moved (none was, on 2026-12-08). Idempotent.

Usage: python3 tools/apply_uncited_copies_2026_12_08.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
W = ROOT.parent / "_yearcheck-2026-12-08"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from content_check_pack import norm_key  # noqa: E402

TOOL = "apply_uncited_copies_2026_12_08.py"
REHOME = {("north-russia-2019", "nwq-2019-statements"): "north-russia-qualification-2019",
          ("north-russia-2022", "nwq-2022-statements"): "north-russia-qualification-2022",
          ("north-russia-2023", "nwq-2023-statements"): "north-russia-qualification-2023",
          ("north-russia-2024", "nwq-2024-statements"): "north-russia-qualification-2024",
          ("japan-2014", "icpc.jp/2014/domestic/problems"): "japan-domestic-2014"}
STAY = {"cerc-2000", "scusa-2001", "taiwan-ncpc-2006", "taiwan-ncpc-2007"}


def main() -> int:
    wrong = [w for w in json.loads((W / "wrong-folder.json").read_text()) if not w[1]]
    ip = ARCH / "index.json"
    idx = json.loads(ip.read_text())
    bypath = {c["path"]: c for c in idx["captures"]}
    published = {p["path"] for p in json.loads((ROOT / "data" / "replay-index.json").read_text())["pages"]}
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    cited = {norm_key(s["url"]) for c in byid.values() for s in c.get("sources") or []}
    hp = ARCH / "_uncited" / "index.json"
    held = json.loads(hp.read_text())["copies"] if hp.exists() else []
    touched, n_home, n_hold, skipped = set(), 0, 0, []
    for cid, _citers, url, path in wrong:
        cap = bypath.get(path)
        if not cap or cid in STAY or norm_key(url or "") in cited:
            continue
        if "a/" + path in published:
            skipped.append(path)
            continue
        parts = Path(path).parts
        old_dir = ARCH.joinpath(*parts[:4])
        prefix = "/".join(parts[:4]) + "/"
        to = next((t for (c, frag), t in REHOME.items() if c == cid and frag in (url or "")), None)
        if to:
            tc = byid[to]
            if not any(norm_key(s["url"]) == norm_key(url) for s in tc.get("sources") or []):
                tc.setdefault("sources", []).append({
                    "url": url, "roles": ["problemset"], "contains": ["statement"],
                    "note": f"was filed under {cid}; it is this contest's problem set (check of 2026-12-08)"})
                cat.sort_sources(tc)
                touched.add(where[to])
            tgt_series = next((Path(c["path"]).parts[0] for c in idx["captures"] if c["contest"] == to), where[to])
            new_dir = ARCH / tgt_series / to / parts[2] / parts[3]
            if old_dir.exists() and not new_dir.exists():
                new_dir.parent.mkdir(parents=True, exist_ok=True)
                old_dir.rename(new_dir)
                mf = new_dir / "manifest.json"
                if mf.exists():
                    m = json.loads(mf.read_text())
                    m["contest"] = to
                    m["moved_from"] = f"{prefix[:-1]} (2026-12-08: the document is {to}'s)"
                    mf.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
                for x in idx["captures"]:
                    if x["path"].startswith(prefix):
                        x["path"] = "/".join(new_dir.relative_to(ARCH).parts) + "/" + x["path"][len(prefix):]
                        x["contest"] = to
                n_home += 1
            continue
        new_dir = ARCH / "_uncited" / Path(*parts[:4])
        if old_dir.exists() and not new_dir.exists():
            new_dir.parent.mkdir(parents=True, exist_ok=True)
            old_dir.rename(new_dir)
            gone = [x for x in idx["captures"] if x["path"].startswith(prefix)]
            idx["captures"] = [x for x in idx["captures"] if not x["path"].startswith(prefix)]
            for x in gone:
                held.append({"was": x["path"], "now": "_uncited/" + x["path"], "filed_under": cid, "url": x.get("url"),
                             "source": x.get("source"), "wayback_timestamp": x.get("wayback_timestamp"),
                             "fetched": x.get("fetched"), "sha256": x["sha256"], "size": x.get("size"),
                             "why": f"no contest cites this address; it was taken off {cid} (moved here 2026-12-08)"})
            n_hold += 1
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], TOOL)
    ip.write_text(json.dumps(idx, indent=1, ensure_ascii=False))
    if held:
        hp.parent.mkdir(exist_ok=True)
        hp.write_text(json.dumps({"what": "copies of addresses that no contest cites; kept, not counted as held "
                                          "(contests/tools/apply_uncited_copies_2026_12_08.py)", "copies": held},
                                 indent=1, ensure_ascii=False) + "\n")
    print(f"{n_home} copies re-homed; {n_hold} copies moved to _uncited/; {len(skipped)} published, left; series: {sorted(touched)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
