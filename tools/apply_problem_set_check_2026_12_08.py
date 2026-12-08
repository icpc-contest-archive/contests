#!/usr/bin/env python3
"""The check of held problem-set documents against their contest (2026-12-08): the mechanical part.

Every held problem-set copy was read (2,427 distinct files): the years on its first page against the
contest's year, the set's problem titles against its text, and whether the contest in whose folder it
sits cites it at all. This applies what needs no ruling:

1. Practice and warm-up sets cited as the contest's problem set with no `scope`: `scope: practice session`
   (the catalogue's word; 11 sources had it). The address and the document both say practice or warm-up.
2. Copies that sit in the folder of a contest that no longer cites them, while exactly one other contest
   does (the source was moved in the catalogue, the copy stayed): the copy moves to that contest's folder
   (Fredrik, 2026-12-08: copies in the wrong place are confusing). None of them is published.
3. Three copies that are the host's present home page, fetched at a problem set's old address: marked as
   not the document (../archive/reports/content-check-2026-12-08-problem-sets.json).
The lists come from ../_yearcheck-2026-12-08/ (practice.json, wrong-folder.json). Idempotent.

Usage: python3 tools/apply_problem_set_check_2026_12_08.py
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

TOOL = "apply_problem_set_check_2026_12_08.py"
HOME_PAGES = [("nwerc-2017", "https://people.bath.ac.uk/masjhd/NWERC/news/index.html"),
              ("nwerc-2016", "https://people.bath.ac.uk/masjhd/2016.NWERC/nwerc2016practice.pdf"),
              ("ukiepc-2014", "https://ukiepc.info/2014/2014/ncpc2014problems.pdf")]
CAVEAT = "content check 2026-12-08: the host's present home page, served at the old address of a problem set"


def main() -> int:
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    touched = set()
    # 1
    n = 0
    for cid, url, _word in json.loads((W / "practice.json").read_text()):
        for s in byid[cid].get("sources") or []:
            if s["url"] == url and not s.get("scope"):
                s["scope"] = "practice session"
                touched.add(where[cid])
                n += 1
    print(f"{n} practice and warm-up sets given their scope")
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], TOOL)
    # 2
    ip = ARCH / "index.json"
    idx = json.loads(ip.read_text())
    caps = {c["path"]: c for c in idx["captures"]}
    moved, skipped = 0, []
    for cid, citers, url, path in json.loads((W / "wrong-folder.json").read_text()):
        if len(citers) != 1 or path not in caps:
            continue
        to = citers[0]
        old_dir = (ARCH / path).parent
        parts = Path(path).parts               # <series folder>/<contest>/<artifact>/<capture>/<file>
        tgt_series = next((Path(c["path"]).parts[0] for c in idx["captures"] if c["contest"] == to), where[to])
        new_dir = ARCH / tgt_series / to / parts[2] / parts[3]
        if new_dir.exists() or not old_dir.exists():
            skipped.append(path)
            continue
        new_dir.parent.mkdir(parents=True, exist_ok=True)
        old_dir.rename(new_dir)
        mf = new_dir / "manifest.json"
        if mf.exists():
            m = json.loads(mf.read_text())
            m["contest"] = to
            m["moved_from"] = f"{'/'.join(parts[:4])} (2026-12-08: cited by {to}, no longer by {cid})"
            mf.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
        prefix = "/".join(parts[:4]) + "/"
        for c in idx["captures"]:
            if c["path"].startswith(prefix):
                c["path"] = f"{tgt_series}/{to}/{parts[2]}/{parts[3]}/" + c["path"][len(prefix):]
                c["contest"] = to
        moved += 1
    # 3
    marks = []
    for cid, url in HOME_PAGES:
        for c in idx["captures"]:
            if c["contest"] == cid and norm_key(c.get("url") or "") == norm_key(url) and not c.get("content_caveat") \
                    and c["path"].endswith((".html", ".htm")):
                body = (ARCH / c["path"]).read_bytes()[:400]
                if not body.startswith(b"%PDF"):
                    marks.append({"path": c["path"], "contest": cid, "url": url, "caveat": CAVEAT})
    ip.write_text(json.dumps(idx, indent=1, ensure_ascii=False))
    if marks:
        (ARCH / "reports" / "content-check-2026-12-08-problem-sets.json").write_text(
            json.dumps({"generated": "2026-12-08", "marks": marks}, indent=1, ensure_ascii=False) + "\n")
    print(f"{moved} copies moved to the contest that cites them; {len(skipped)} left (target exists or source gone); {len(marks)} home-page copies to mark")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
