#!/usr/bin/env python3
"""The regional's RIT_Contest_Questions_2003.pdf is the 2003 regional final's problem set, not the Western preliminary's.

The regional's problems page of 2003-04 (cs.wsc.ma.edu/acm/problems.html, Wayback 2004-02-06) links it as "Problem Set
for finals" and links RIT_prelim.pdf for the Western Preliminary; its problems are those of NENA_Final_2003.pdf (Code
777 to The Game of Jawbreaker) and the PDF was made on 10 November 2003, two days after the final. The source moves
from nena-west-2003 to nena-2003 with its copy. Run once from the contests repo root.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
URL = "http://cs.wsc.ma.edu/~larry/acm/RIT_Contest_Questions_2003.pdf"
DAY = "2026-12-12"


def block(text: str, cid: str) -> tuple[int, int]:
    a = text.index(f"- id: {cid}\n")
    b = text.find("\n- id: ", a + 1)
    return a, (len(text) if b < 0 else b + 1)


def main() -> int:
    src = (f"  - url: {URL}\n    roles:\n    - problemset\n"
           "    note: 'left-over problem sets 2026-12-08: linked from the contest''s problems page'\n"
           "    url_state: dead\n    url_checked: '2026-12-08'\n    as_of: '20040730033622'\n    contains:\n    - statement\n")
    p = ROOT / "series" / "nena-west.yaml"
    t = p.read_text()
    a, b = block(t, "nena-west-2003")
    blk = t[a:b]
    assert src in blk, "source block not found"
    blk = blk.replace(src, "")
    old = ("  - 'problem set: the regional''s later site lists it as the RIT preliminary''s set of this year "
           "(cs.rit.edu/~icpc/prob.html)'\n")
    assert old in blk
    blk = blk.replace(old, old + (
        "  - 'the regional''s RIT_Contest_Questions_2003.pdf, cited here from 2026-12-08, is the final''s problem set\n"
        "    (its problems page links it as \"Problem Set for finals\" and RIT_prelim.pdf for this contest) and is cited\n"
        f"    on nena-2003 ({DAY})'\n"))
    p.write_text(t[:a] + blk + t[b:])

    p = ROOT / "series" / "nena.yaml"
    t = p.read_text()
    a, b = block(t, "nena-2003")
    blk = t[a:b]
    anchor = "  problems:\n    set: nena-2003\n"
    assert anchor in blk and URL not in blk and "  provenance:\n" not in blk
    new_src = src.replace("linked from the contest''s problems page", "linked from the contest''s problems page as \"Problem Set for finals\"")
    blk = blk.replace(anchor, new_src + anchor + (
        "  provenance:\n"
        "  - 'RIT_Contest_Questions_2003.pdf from the regional''s site holds the same eight problems as NENA_Final_2003.pdf;\n"
        f"    moved here from nena-west-2003 ({DAY}), where it had been filed as a left-over problem set on 2026-12-08'\n"))
    p.write_text(t[:a] + blk + t[b:])

    ip = ARCH / "index.json"
    idx = json.loads(ip.read_text())
    moved = 0
    for c in idx["captures"]:
        if c["contest"] != "nena-west-2003" or c.get("url") != URL:
            continue
        parts = Path(c["path"]).parts
        old_dir = ARCH.joinpath(*parts[:4])
        new_dir = ARCH / "nena" / "nena-2003" / parts[2] / parts[3]
        assert old_dir.exists() and not new_dir.exists(), (old_dir, new_dir)
        old_dir.rename(new_dir)
        mf = new_dir / "manifest.json"
        m = json.loads(mf.read_text())
        m["contest"] = "nena-2003"
        m["moved_from"] = f"{'/'.join(parts[:4])} ({DAY}: the 2003 regional final's problem set, cited by nena-2003)"
        mf.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
        c["path"] = "/".join(["nena", "nena-2003", parts[2], parts[3]] + list(parts[4:]))
        c["contest"] = "nena-2003"
        moved += 1
    ip.write_text(json.dumps(idx, indent=1, ensure_ascii=False))
    print(f"source moved from nena-west-2003 to nena-2003; {moved} copies moved")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
