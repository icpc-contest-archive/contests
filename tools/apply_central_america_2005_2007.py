#!/usr/bin/env python3
"""central-america-2005 and central-america-2007 leave the Latin America sets (open issue of 2026-12-05,
checked 2026-12-06 the way ruling 4 settled central-america-2006).

The Mexico and Central America regional ran on its own day with its own seven problems:
  2005 (30 October; the Latin America regional was 12 November): "X ICPC de ACM Región México y Centro
       América", https://academicos.azc.uam.mx/franz/acm/problems2005.pdf
  2007 (4 November; Latin America 10 November): "12th México and Central America ACM International
       Collegiate Programming Contest 2007", https://academicos.azc.uam.mx/franz/acm/problems2007.pdf, the
       seven files problem_1-7.pdf that cidi.uaq.mx/acm/problems.html links (Wayback 2007-12-06)
Both had been joined to the Latin America sets through Baekjoon's categories 571 and 569, which are
"South America Regional Contests 2005/2007". Franz's statement files are added as sources and captured
(fetched 2026-12-06). Idempotent.

  python3 tools/apply_central_america_2005_2007.py --pdf-dir ../_describe/run5/_work/ca
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_central_america_2005_2007.py"
WHY = "checked 2026-12-06 as ruling 4 of 2026-12-05 (central-america-2006)"
HEAD = "# Problem set (DEFINITIONS.md, Problems): holdings, member contests with letter maps, problems.\n"
YEARS = {
    2005: dict(names=["Sudoku", "Magic Square", "FCC Geometry", "Fire Risk Areas", "Robot", "Game", "Switch text"],
               heading="X ICPC de ACM Región México y Centro América", pdf="p2005.pdf"),
    2007: dict(names=["Remedial Forecast", "Counting Squares", "Last Digit", "Decode Messages",
                      "Geophysics Prospection", "Domino Art", "Friend Numbers"],
               heading="12th México and Central America ACM International Collegiate Programming Contest 2007",
               pdf="p2007.pdf"),
}
FETCHED = "2026-12-06T02:15:00+00:00"


def pid(setid, letter, name):
    return "p-" + hashlib.sha1(f"{setid}|{letter}|{name}".encode()).hexdigest()[:8]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf-dir", required=True, help="the two statement files as fetched (p2005.pdf, p2007.pdf)")
    args = ap.parse_args()
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    touched = set()
    for y, info in YEARS.items():
        cid, big_id = f"central-america-{y}", f"latam-{y}"
        url = f"https://academicos.azc.uam.mx/franz/acm/problems{y}.pdf"
        # the big set loses the contest
        big_f = ROOT / "problemsets" / f"{big_id}.yaml"
        big = yaml.safe_load(big_f.read_text())
        if any(e["contest"] == cid for e in big["contests"]):
            big["contests"] = [e for e in big["contests"] if e["contest"] != cid]
            if big.get("aliases"):
                big["aliases"] = [a for a in big["aliases"] if a != cid]
                if not big["aliases"]:
                    del big["aliases"]
            big["provenance"].append(
                f"2026-12-06: {cid} leaves: its own statements ({url}) are seven other problems; it had joined through "
                f"Baekjoon's category for the South America contest ({WHY}, tools/{TOOL})")
            big_f.write_text(HEAD + yaml.dump(big, sort_keys=False, allow_unicode=True, width=110))
        # its own set
        own_f = ROOT / "problemsets" / f"{cid}.yaml"
        if not own_f.exists():
            rows = [{"id": pid(cid, str(i), n), "name": n} for i, n in enumerate(info["names"], 1)]
            own = {"id": cid, "count": len(rows),
                   "contests": [{"contest": cid, "letters": {str(i): r["id"] for i, r in enumerate(rows, 1)}}],
                   "problems": rows,
                   "provenance": [
                       f"problem names and numbers read from our copy of {url}, headed '{info['heading']}' "
                       f"(2026-12-06, tools/{TOOL})",
                       f"split from {big_id}, where the merge of 2026-11-12 had placed the contest ({WHY})"]}
            own_f.write_text(HEAD + yaml.dump(own, sort_keys=False, allow_unicode=True, width=110))
        c = byid[cid]
        if (c.get("problems") or {}).get("set") != cid:
            c.setdefault("problems", {})["set"] = cid
            touched.add(where[cid])
        # the statement file: source and capture
        body = (Path(args.pdf_dir) / info["pdf"]).read_bytes()
        h8 = hashlib.sha256(("live:" + url).encode()).hexdigest()[:8]
        rel = f"central-america/{cid}/problemset/{FETCHED[:10].replace('-', '')}-live-{h8}"
        dest = ARCH / rel
        if not (dest / "manifest.json").exists():
            dest.mkdir(parents=True, exist_ok=True)
            name = url.rsplit("/", 1)[1]
            (dest / name).write_bytes(body)
            (dest / "manifest.json").write_text(json.dumps({
                "schema_version": 1, "contest": cid, "artifact": "problemset", "url": url, "fetch_url": url,
                "final_url": url, "source": "live", "fetched": FETCHED, "http_status": 200, "content_file": name,
                "content_type": "application/pdf", "size": len(body), "sha256": hashlib.sha256(body).hexdigest(),
                "tool": TOOL}, indent=1) + "\n")
        s, changed = cat.add_source(c, url, "problemset")
        if changed or s.get("contains") != ["statement"]:
            s["contains"] = ["statement"]
            s["url_state"], s["url_checked"] = "live", FETCHED[:10]
            cat.add_archived(s, f"{rel}/{url.rsplit('/', 1)[1]}")
            cat.sort_sources(c)
            touched.add(where[cid])
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], TOOL)
    print("series written:", sorted(touched))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
