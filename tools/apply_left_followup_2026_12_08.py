#!/usr/bin/env python3
"""After the capture runs of the left-over problem sets (2026-12-08): states, contents, a retry queue.

- The viewer pages (GitHub file view, Google Drive) were captured as the file they wrap; the capture
  run called them `replaced` because the bytes are not the page. The address serves the file's viewer:
  `live`.
- `contains:` from the copies, read 2026-12-08 (pdftotext of the first pages, archive listings):
  statements, test data, solutions; CodeChef contest pages rendered list the problems (names).
- seerc-2003's acm.ro/problems.htm at its 2003-12-06 snapshot links A-I and the zips: `web`.
  korea-2002's cs.kaist.ac.kr page at its 2002-12-08 snapshot names the Taejon 2002 problems.
- nena-central-2003's WNECProblems.pdf: the only snapshot (2005-05-01) is the 2004-05 Northeast regional's
  set, another document at the same address; the copy is marked, the source keeps no `contains:`.
- Items the first run could not take (the Wayback Machine closed connections, timed out) are
  queued again: ../archive/topup-left-retry-2026-12-08.json (capture_urls.py --no-live).

Usage: python3 tools/apply_left_followup_2026_12_08.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_left_followup_2026_12_08.py"
DAY = "2026-12-08"
VIEWERS = ("github.com/", "drive.google.com/file/")
S, D, SO, N = "statement", "data", "solutions", "names"
CONTAINS = {
    ("bapc-prelims-2005", "https://2005.bapc.eu/problems/prebapc/in_out/BAPC2005_qualifiers_in_out.tar.gz"): [D],
    ("bapc-prelims-2005", "https://2005.bapc.eu/problems/prebapc/solutions/BAPC2005_qualifiers_solutions.tar.gz"): [SO],
    ("nwerc-2012", "https://2012.nwerc.eu/media/NWERC_2012_ProblemSet_FINAL.pdf"): [S],
    ("nwerc-2012", "https://2012.nwerc.eu/media/NWERC_2012_ProblemSet_TestCases_Solutions.zip"): [S, D, SO],
    ("nwerc-1998", "http://www.acm.inf.ethz.ch/ProblemSetArchive/B_EU_NWRC/1998/final2.pdf"): [S],
    ("kanpur-2001", "http://www.acm.inf.ethz.ch/ProblemSetArchive/B_VV_Asian/2001/Kanpur/problemset2001.pdf"): [S],
    ("mcerc-2000", "http://acm.informatik.uni-freiburg.de/2000/problems/final.pdf"): [S],
    ("south-pacific-2016", "https://acmicpc.unisa.edu.au/images/Problem_PDF/2016/regionalproblems2016.pdf"): [S],
    ("cerc-2003", "http://cepc.mimuw.edu.pl/pages/cepc-2003.tgz"): [S, D, SO],
    **{("cerc-2003", f"http://cepc.mimuw.edu.pl/pages/problems/{x}.pdf"): [S] for x in "abcdefghi"},
    ("korea-2003", "http://cs.kaist.ac.kr/~acmicpc/Problems/pdf_a.pdf"): [S],
    ("korea-2003", "http://cs.kaist.ac.kr/~acmicpc/Problems/pdf_b.pdf"): [S],
    ("korea-2003", "http://cs.kaist.ac.kr/~acmicpc/Problems/pdf_e.pdf"): [S],
    ("nena-west-2003", "http://cs.wsc.ma.edu/~larry/acm/RIT_Contest_Questions_2003.pdf"): [S],
    ("korea-2003", "http://cs.kaist.ac.kr/~acmicpc/Problems/pdf_h.pdf"): [S],
    ("korea-2002", "http://cs.kaist.ac.kr/~acmicpc/problem.html"): [N],
    ("kolkata-roorkee-2003", "http://www.cse.iitk.ac.in/users/acm/Questionpaper.pdf"): [S],
    ("tehran-2003", "http://sharif.ir/~acmicpc/acmicpc03/acm-82-tc.zip"): [D],
    **{("tehran-2003", f"https://icpc.ir/2003/problems/{x}.doc"): [S] for x in "ABCDEFGH"},
    ("tehran-2004", "https://icpc.ir/2004/problems/all-problems.zip"): [S],
    ("tehran-2004", "https://icpc.ir/2004/problems/tc04.zip"): [D],
    ("tehran-2002", "http://sharif.ir/~acmicpc/acmicpc02/finalcontest/problems/io.zip"): [D],
    ("tehran-2002", "https://icpc.sharif.edu/2002/finalcontest/problems/A.DOC"): [S],
    ("japan-2014", "https://storage.googleapis.com/wp-content.icpc.jp/2014/09/problems.pdf"): [S],
    ("japan-2014", "https://fileserv.icpc.jp/regional2014/icpc2014-dataset.zip"): [D],
    ("japan-domestic-2011", "http://icpc2011.ait.kyushu-u.ac.jp/files/qualify11_ans.tar.gz"): [D],
}
WEB = [("seerc-2003", "http://www.acm.ro/problems.htm")]


def main() -> int:
    browser = json.loads((ARCH / "topup-left-browser-2026-12-08.json").read_text())["queue"]
    first = json.loads((ARCH / "topup-left-2026-12-08.json").read_text())["queue"]
    caps = json.loads((ARCH / "index.json").read_text())["captures"]
    held = {(c["contest"], c.get("url")) for c in caps if not c.get("content_caveat")}
    for x in browser:   # the files a viewer wraps, and the rendered CodeChef lists
        u = x["url"]
        CONTAINS.setdefault((x["contest"], u), [N] if "codechef.com" in u else [S])
    viewers = {(x["contest"], x["url"]) for x in browser if any(v in x["url"] for v in VIEWERS)}
    n = {"live": 0, "contains": 0, "web": 0}
    for sid, doc in cat.load_series().items():
        changed = False
        for c in doc["contests"]:
            for s in c.get("sources") or []:
                k = (c["id"], s["url"])
                if k in viewers and s.get("url_state") != "live":
                    s["url_state"], s["url_checked"] = "live", DAY
                    n["live"] += 1; changed = True
                if k in WEB and "problemset" in s["roles"]:
                    s["roles"] = sorted((set(s["roles"]) - {"problemset"}) | {"web"})
                    s.pop("contains", None)
                    n["web"] += 1; changed = True
                want = CONTAINS.get(k)
                if want and k in held and {"problemset", "problem"} & set(s["roles"]) and s.get("contains") != want:
                    s["contains"] = want
                    n["contains"] += 1; changed = True
        if changed:
            cat.dump_series(sid, doc, TOOL)
    retry = [dict(x) for x in first if (x["contest"], x["url"]) not in held]
    rp = ARCH / "topup-left-retry-2026-12-08.json"
    if not rp.exists():   # the retry ran once (2026-12-08): what it could not take has no snapshot
        rp.write_text(json.dumps({"generated": DAY, "queue": retry}, indent=1) + "\n")
    print(n, f"{len(retry)} not held")
    return 0


if __name__ == "__main__":
    sys.exit(main())
