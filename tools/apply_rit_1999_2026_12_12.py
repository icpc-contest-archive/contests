#!/usr/bin/env python3
"""RIT's RIT_1999.pdf is the 1998 regional final's problem set, not the 1999 Western preliminary's.

Paul Tymann's Word files on cs.rit.edu/~icpc/questions are titled "RIT Contest Questions <year>"; RIT_1999.pdf
holds the six problems of nena-1998 (textually the same as HQ's NENA98/problems.pdf, which Bill Poucher saved
as "ritq"), and its first sample output is 1998. The source moves from nena-west-1999 back to nena-1998, with
its two copies and its description. nena-west-1999 keeps no problem set. Run once from the contests repo root.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
URL = "https://www.cs.rit.edu/~icpc/questions/RIT_1999.pdf"
DAY = "2026-12-12"


def block(text: str, cid: str) -> tuple[int, int]:
    a = text.index(f"- id: {cid}\n")
    b = text.find("\n- id: ", a + 1)
    return a, (len(text) if b < 0 else b + 1)


def main() -> int:
    # nena-west-1999 loses the source
    p = ROOT / "series" / "nena-west.yaml"
    t = p.read_text()
    a, b = block(t, "nena-west-1999")
    blk = t[a:b]
    src = f"  sources:\n  - url: {URL}\n    roles:\n    - problemset\n    contains:\n    - statement\n"
    assert src in blk, "source block not found"
    blk = blk.replace(src, "")
    old = ("  - 'problem set: the regional''s later site lists it as the RIT preliminary''s set of this year "
           "(cs.rit.edu/~icpc/prob.html)'\n")
    assert old in blk, "provenance line not found"
    blk = blk.replace(old, (
        "  - 'no problem set is held. The regional''s later site (cs.rit.edu/~icpc/prob.html) lists RIT_1999.pdf as the\n"
        "    \"1999 RIT Preliminary\", but that file holds the problems of the 1998 regional final, and is cited there\n"
        f"    ({DAY})'\n"))
    p.write_text(t[:a] + blk + t[b:])

    # nena-1998 gets it back
    p = ROOT / "series" / "nena.yaml"
    t = p.read_text()
    a, b = block(t, "nena-1998")
    blk = t[a:b]
    anchor = "  problems:\n    set: nena-1998\n"
    assert anchor in blk and URL not in blk
    blk = blk.replace(anchor, f"  - url: {URL}\n    roles:\n    - problemset\n    contains:\n    - statement\n" + anchor)
    old = ("  - 'the RIT preliminary''s problem set that was filed here is a source of nena-west now (ruling of 2026-12-02:\n"
           "    a round''s problems belong to the round''s own contest)'\n")
    assert old in blk, "nena-1998 provenance line not found"
    blk = blk.replace(old, (
        "  - 'RIT_1999.pdf, which the regional''s later site lists as the \"1999 RIT Preliminary\", is this contest''s\n"
        "    problem set: the same six problems as HQ''s NENA98/problems.pdf, titled \"RIT Contest Questions 1999\" by its\n"
        "    author Paul Tymann (RIT) after the season, as HQ named the season''s regionals; back here from nena-west-1999\n"
        f"    ({DAY}). RIT_1998.pdf, the other file filed here before 2026-12-02, stays on nena-west-1998'\n"))
    p.write_text(t[:a] + blk + t[b:])

    # removed-sources: RIT_1999 is a source of nena-1998 again
    rp = ROOT / "data" / "removed-sources.json"
    rem = json.loads(rp.read_text())
    rem["nena-1998"] = [u for u in rem.get("nena-1998", []) if u != URL]
    rp.write_text(json.dumps(rem, indent=1, ensure_ascii=False) + "\n")

    # the copies
    ip = ARCH / "index.json"
    idx = json.loads(ip.read_text())
    moved = 0
    for c in idx["captures"]:
        if c["contest"] != "nena-west-1999" or c.get("url") != URL:
            continue
        parts = Path(c["path"]).parts
        old_dir = ARCH.joinpath(*parts[:4])
        new_dir = ARCH / "nena" / "nena-1998" / parts[2] / parts[3]
        assert old_dir.exists() and not new_dir.exists(), (old_dir, new_dir)
        old_dir.rename(new_dir)
        mf = new_dir / "manifest.json"
        m = json.loads(mf.read_text())
        m["contest"] = "nena-1998"
        m["moved_from"] = f"{'/'.join(parts[:4])} ({DAY}: the 1998 regional final's problem set, cited by nena-1998)"
        mf.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
        c["path"] = "/".join(["nena", "nena-1998", parts[2], parts[3]] + list(parts[4:]))
        c["contest"] = "nena-1998"
        moved += 1
    ip.write_text(json.dumps(idx, indent=1, ensure_ascii=False))

    # the description
    dw = ROOT / "data" / "source-descriptions" / "nena-west" / "nena-west-1999.yaml"
    dn = ROOT / "data" / "source-descriptions" / "nena" / "nena-1998.yaml"
    w = dw.read_text()
    i = w.index("- url: " + URL)
    entry = w[i:].replace("nena-west/nena-west-1999/problemset/", "nena/nena-1998/problemset/")
    n = dn.read_text()
    assert URL not in n
    dn.write_text(n.rstrip("\n") + "\n" + entry.rstrip("\n") + "\n")
    trash = ROOT.parent / "_to_delete" / "source-descriptions-nena-west-1999.yaml"
    dw.rename(trash)
    print(f"nena-west-1999: source and description removed; nena-1998: source and description added; {moved} copies moved")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
