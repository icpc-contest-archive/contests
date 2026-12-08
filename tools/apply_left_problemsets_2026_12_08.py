#!/usr/bin/env python3
"""The 88 problem-set sources left over from the contains round of 2026-12-06 (2026-12-08).

data/contains-2026-12-06-left.json listed problem-set sources whose copy the readers could not file
under `contains:`. Ruling of 2026-12-06: a source that does not hold what it claims is fixed: dropped,
or reclassified when it is something else. Applied here, read one by one:

- LINK pages of the contest's own site (a problems page that only links to the files, a download
  page, a directory listing, a page that said "TBA"): role `web` instead of `problemset`.
- Index pages of a third-party archive (ETH Zürich's ProblemSetArchive): dropped; the file they
  link to is added.
- ADD: the problem files those pages link to, where the contest does not cite them yet (statements,
  per-problem files with their letter, test data and solution archives, an editorial), each to the
  contest whose file it is (bapc.nl's page links the 2006 and 2007 files of five contests,
  olp.vn's the Vietnam regionals of 2010-2017, unisa.edu.au's the South Pacific divisionals and
  regional finals). Queued for capture: ../archive/topup-left-2026-12-08.json.
- DROP, another contest's document: gny-2025 (the address redirects to the 2023 problems page),
  amritapuri-2016 (a 2013 practice session's list), mausa-2003 (the 1997-2001 index, in every
  snapshot), central-america-2005 (khalo.qro.itesm.mx serves the 2004 statements, IP Address ...),
  hangzhou-2005 (Zhejiang provincial, ZJU and Zhongshan University contests' sets), korea-2002's
  copy of the 2003 Seoul page is a crawl; its 2002 snapshot is queued instead (as seerc-2003's).
- LOST: kanpur-2024 and ukiepc-2014's PDFs now serve a 2026 front page and no snapshot exists:
  `url_state: replaced`, kept as the citation.
- CONTAINS from the reading, for the sources the collector could not place (an address spelled
  with :80, contests outside the main list).
Viewer pages (GitHub file view, Google Drive, CodeChef contest page) are right: their copies are the
viewer's frame. They are queued for capture_browser.py, which fetches the file a viewer wraps and
renders the CodeChef list (../archive/topup-left-browser-2026-12-08.json); the CodeChef frames are
marked as not the document (../archive/reports/content-check-2026-12-08-left.json).

Usage: python3 tools/apply_left_problemsets_2026_12_08.py [--dry-run]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_left_problemsets_2026_12_08.py"
DAY = "2026-12-08"
NOTE = "left-over problem sets 2026-12-08"

WEB = [
    ("bapc-prelims-2005", "https://2005.bapc.eu/problems.shtml.html"),
    ("nwerc-2012", "https://2012.nwerc.eu/en/results/problems/"),
    ("nwerc-2013", "https://2013.nwerc.eu/en/results/problems/"),
    ("bapc-2017", "https://2017.bapc.eu/problems"),
    ("vietnam-2013", "http://acm-icpc.olp.vn/results/problems"),
    ("japan-2006", "http://www.acm-japan.org/icpc2006/regional/problems.html"),
    ("mcerc-2000", "http://acm.informatik.uni-freiburg.de/2000/problems/"),
    ("chengdu-2005", "http://acm.scu.edu.cn/icpc/problems.htm"),
    ("guangzhou-2003", "http://acm.zsu.edu.cn/jstm.htm"),
    ("south-pacific-west-2016", "*unisa.edu.au/index.php/regional-contest-current/55-"),
    ("south-pacific-2017", "*unisa.edu.au/index.php/regional-contest-current/56-"),
    ("bapc-prelims-2007", "http://www.bapc.nl/?p=problems"),
    ("bulgaria-2013", "http://bcpc.eu/XXV/tasks.html"),
    ("cerc-2003", "http://cepc.mimuw.edu.pl/pages/problems.html"),
    ("korea-2003", "http://cs.kaist.ac.kr/~acmicpc/problem.html"),
    ("seerc-2001", "http://www.cs.pub.ro/acm/problems.htm"),
    ("south-africa-2002", "http://www.cs.up.ac.za/acm/Problems.html"),
    ("nena-2003", "http://cs.wsc.ma.edu/acm/problems.html"),
    ("kanpur-2001", "http://www.cse.iitk.ac.in/acm2001/problems.htm"),
    ("kolkata-roorkee-2003", "http://www.cse.iitk.ac.in/users/acm/questionpaper.htm"),
    ("japan-2001", "http://www.fun.ac.jp/icpc/Problems.html"),
    ("singapore-2001", "http://icpc.baylor.edu/past/icpc2002/Regionals/Singapor01/problems.html"),
    ("tehran-2003", "https://icpc.ir/2003/problems.html"),
    ("tehran-2004", "https://icpc.ir/2004/problems.html"),
    ("japan-2014", "https://icpc.jp/2014/regional/problems/"),
    ("tehran-2002", "https://icpc.sharif.edu/2002/finalcontest/problems.html"),
    ("japan-domestic-2011", "http://icpc2011.ait.kyushu-u.ac.jp/domestic-contest/problems"),
    ("taiwan-2018", "http://icpc2018.ntu.edu.tw/problem.html"),
    ("taiwan-2020", "https://icpc2020.ntub.edu.tw/problem-set/"),
    ("india-2016", "http://icpcindiafinal.in/category/problems-of-india-final-2016/"),
    ("brazil-first-phase-2008", "*maratona.sbc.org.br/hist/2008/primeira-fase/testset2008/"),
    ("urals-2002", "https://sp.urfu.ru/chu/2002/"),
    ("japan-2008", "http://sparth.u-aizu.ac.jp/icpc2008/r_data.php"),
    ("south-america-south-2008", "http://www.dc.uba.ar/events/icpc/2008/problems.html"),
]
DROP = [
    ("nwerc-1998", "http://www.acm.inf.ethz.ch/ProblemSetArchive/B_EU_NWRC/1998/index.html"),
    ("seerc-1995", "*acm.inf.ethz.ch/ProblemSetArchive/B_EU_SERC/1995/"),
    ("kanpur-2001", "http://www.acm.inf.ethz.ch/ProblemSetArchive/B_VV_Asian/2001/Kanpur/"),
    ("gny-2025", "http://acmgnyr.org/year2025/problems.shtml"),
    ("amritapuri-2016", "http://icpc.amrita.ac.in/problems/"),
    ("mausa-2003", "http://midatl.cs.vt.edu/problems/"),
    ("central-america-2005", "http://khalo.qro.itesm.mx/~acm/Problems.html"),
    ("hangzhou-2005", "http://acm.zju.edu.cn/icpc2005/chinese/prom/ZJPCPC2005.pdf"),
    ("hangzhou-2005", "http://acm.zju.edu.cn/icpc2005/problems/ZJUPC2005.pdf"),
    ("hangzhou-2005", "http://acm.zju.edu.cn/icpc2005/problems/ZSUCPC2005.pdf"),
]
LOST = [("kanpur-2024", "https://kanpur.indiaicpc.in/Problem_Set2024.pdf"),
        ("ukiepc-2014", "https://ukiepc.info/2014/2014/ncpc2014problems.pdf")]
CONTAINS = [("urals-2012", "http://acm.urfu.ru:80/qf/2012/qf_12_eng.pdf", ["statement"]),
            ("bapc-2006", "http://www.bapc2006.nl:80/download/bapc2006.pdf", ["statement"]),
            ("nena-west-2009", "http://www.cs.fredonia.edu:80/acm/2009_questions.pdf", ["statement"]),
            ("mausa-2002", "http://midatl.cs.vt.edu:80/2002/problems/MidAtlantic2002.pdf", ["statement"]),
            ("mausa-1998", "http://midatl.cslab.vt.edu:80/problems/index.html", ["names"]),
            ("atlantic-canada-2020", "https://open.kattis.com/contests/xfokus/problems", ["names"]),
            ("alberta-2005", "http://webdocs.cs.ualberta.ca/~acpc/2005/ACPC2005_Problems.pdf", ["statement"])]
PINNED = [("korea-2002", "http://cs.kaist.ac.kr/~acmicpc/problem.html", "20021208195414", "20021102"),
          ("seerc-2003", "http://www.acm.ro/problems.htm", "20031206204522", "20031018")]

# (contest, url, role, letter or None)
P, Q, E = "problemset", "problem", "editorial"
ADD = [
    ("bapc-prelims-2005", "https://2005.bapc.eu/problems/prebapc/in_out/BAPC2005_qualifiers_in_out.tar.gz", P, None),
    ("bapc-prelims-2005", "https://2005.bapc.eu/problems/prebapc/solutions/BAPC2005_qualifiers_solutions.tar.gz", P, None),
    ("nwerc-2012", "https://2012.nwerc.eu/media/NWERC_2012_ProblemSet_FINAL.pdf", P, None),
    ("nwerc-2012", "https://2012.nwerc.eu/media/NWERC_2012_ProblemSet_TestCases_Solutions.zip", P, None),
    ("nwerc-2012", "https://2012.nwerc.eu/media/ProblemSet-presentation.pdf", E, None),
    ("nwerc-2013", "https://2013.nwerc.eu/media/filer_public/2013/12/03/nwerc-2013-problems-solutions-testcases.zip", P, None),
    ("bapc-2017", "https://2017.bapc.eu/files/problemset-bapc-2017.zip", P, None),
    ("bapc-prelims-2017", "https://2017.bapc.eu/files/preliminaries.zip", P, None),
    ("vietnam-2013", "http://acm-icpc.olp.vn/results/problems/2013_ACM_ICPC%20Danang%20Problems_final.pdf?attredirects=0&d=1", P, None),
    ("vietnam-2012", "http://acm-icpc.olp.vn/results/problems/Final%20Problems%20ACM_ICPC%20Hanoi%202012.pdf?attredirects=0&d=1", P, None),
    ("vietnam-2015", "http://acm-icpc.olp.vn/results/problems/2015HanoiRegional_Problem%20Sets.pdf?attredirects=0&d=1", P, None),
    ("vietnam-2016", "http://acm-icpc.olp.vn/results/problems/NhaTrangRegional2016_Problemsets.PDF?attredirects=0&d=1", P, None),
    ("vietnam-2017", "http://acm-icpc.olp.vn/results/problems/Asia%20Hochiminh2017-problems.PDF?attredirects=0&d=1", P, None),
    ("vietnam-2010", "http://acm-icpc.olp.vn/results/problems/ProblemDescription2010.pdf?attredirects=0&d=1", P, None),
    ("japan-2006", "http://www.acm-japan.org/icpc2006/final/sample-io.zip", P, None),
    ("japan-2006", "http://www.acm-japan.org/icpc2006/final/judge-io.zip", P, None),
    ("nwerc-1998", "http://www.acm.inf.ethz.ch/ProblemSetArchive/B_EU_NWRC/1998/final2.pdf", P, None),
    ("kanpur-2001", "http://www.cse.iitk.ac.in/acm2001/problemset2001.pdf", P, None),
    ("kanpur-2001", "http://www.acm.inf.ethz.ch/ProblemSetArchive/B_VV_Asian/2001/Kanpur/problemset2001.pdf", P, None),
    ("mcerc-2000", "http://acm.informatik.uni-freiburg.de/2000/problems/final.pdf", P, None),
    ("chengdu-2005", "http://acm.scu.edu.cn/icpc/problems.zip", P, None),
    ("south-pacific-2016", "https://acmicpc.unisa.edu.au/images/Problem_PDF/2016/regionalproblems2016.pdf", P, None),
    ("south-pacific-2016", "http://public.webdev.aut.ac.nz/ACM/ACM_ProblemSets/2016/Regional_Data.zip", P, None),
    ("south-pacific-2017", "https://acmicpc.unisa.edu.au/images/Problem_PDF/2017/problemset.pdf", P, None),
    ("south-pacific-2017", "http://public.webdev.aut.ac.nz/ACM/ACM_ProblemSets/2017/Regional_2017_Data.zip", P, None),
    ("bapc-prelims-2007", "http://www.bapc.nl/problems/problems-prelim2007-oneside.pdf", P, None),
    ("bapc-prelims-2007", "http://www.bapc.nl/problems/tests-prelim2007.zip", P, None),
    ("bapc-prelims-2007", "http://www.bapc.nl/problems/solutions-prelim2007.zip", P, None),
    ("bapc-2007", "http://www.bapc.nl/problems/problems-bapc2007-oneside.pdf", P, None),
    ("bapc-2007", "http://www.bapc.nl/problems/tests-bapc2007.zip", P, None),
    ("bapc-2007", "http://www.bapc.nl/problems/solutions-bapc2007.zip", P, None),
    ("bapc-prelims-2006", "http://www.bapc.nl/problems/problems-qual2006.pdf", P, None),
    ("bapc-prelims-2006", "http://www.bapc.nl/problems/tests-qual2006.tar.gz", P, None),
    ("bapc-prelims-2006", "http://www.bapc.nl/problems/solutions-qual2006.tar.gz", P, None),
    ("bapc-2006", "http://www.bapc.nl/problems/problems-bapc2006.pdf", P, None),
    ("bapc-2006", "http://www.bapc.nl/problems/tests-bapc2006.tar.gz", P, None),
    ("bapc-2006", "http://www.bapc.nl/problems/solutions-bapc2006.tar.gz", P, None),
    ("nwerc-2006", "http://www.bapc.nl/problems/problems-nwerc2006.pdf", P, None),
    ("nwerc-2006", "http://www.bapc.nl/problems/tests-nwerc2006.tar.gz", P, None),
    ("nwerc-2006", "http://www.bapc.nl/problems/solutions-nwerc2006.tar.gz", P, None),
    ("cerc-2003", "http://cepc.mimuw.edu.pl/pages/cepc-2003.tgz", P, None),
    *[("cerc-2003", f"http://cepc.mimuw.edu.pl/pages/problems/{x}.pdf", Q, x.upper()) for x in "abcdefghi"],
    *[("korea-2003", f"http://cs.kaist.ac.kr/~acmicpc/Problems/pdf_{x}.pdf", Q, x.upper()) for x in "abcdefghi"],
    ("seerc-2001", "http://www.cs.pub.ro/acm/probleme_2001/problems.zip", P, None),
    ("south-africa-2002", "http://www.cs.up.ac.za/acm/ProblemSet.pdf", P, None),
    ("nena-east-2003", "http://www.deas.harvard.edu/~hc3/bospre/2003/problems/bospre-2003-problems.pdf", P, None),
    ("nena-central-2003", "http://cs.wsc.ma.edu/~larry/acm/WNECProblems.pdf", P, None),
    ("nena-west-2003", "http://cs.wsc.ma.edu/~larry/acm/RIT_Contest_Questions_2003.pdf", P, None),
    ("kolkata-roorkee-2003", "http://www.cse.iitk.ac.in/users/acm/Questionpaper.pdf", P, None),
    ("tehran-2003", "http://sharif.ir/~acmicpc/acmicpc03/acm-82-tc.zip", P, None),
    *[("tehran-2003", f"https://icpc.ir/2003/problems/{x}.doc", Q, x) for x in "ABCDEFGH"],
    ("tehran-2004", "https://icpc.ir/2004/problems/all-problems.zip", P, None),
    ("tehran-2004", "https://icpc.ir/2004/problems/tc04.zip", P, None),
    ("tehran-2002", "http://sharif.ir/~acmicpc/acmicpc02/finalcontest/problems/io.zip", P, None),
    *[("tehran-2002", f"https://icpc.sharif.edu/2002/finalcontest/problems/{x}.DOC", Q, x) for x in "ABCDEFG"],
    ("japan-2014", "https://storage.googleapis.com/wp-content.icpc.jp/2014/09/problems.pdf", P, None),
    ("japan-2014", "https://fileserv.icpc.jp/regional2014/icpc2014-dataset.zip", P, None),
    ("japan-domestic-2011", "http://icpc2011.ait.kyushu-u.ac.jp/files/qualify11_ans.tar.gz", P, None),
    ("india-2016", "http://icpcindiafinal.in/problems.pdf", P, None),
]
BROWSER = [  # viewer pages: capture_browser fetches the file a GitHub or Google Drive viewer wraps, renders CodeChef
    "egypt-2019", "egypt-2020", "egypt-2021", "egypt-2022", "egypt-2024", "ethiopia-2020", "tap-2014", "morocco-2021",
    "niger-2016", "togo-2016", "vietnam-national-2013", "benin-2017", "burkina-faso-2017", "ivory-coast-2017",
    "niger-2017", "senegal-2017", "togo-2017",
    "india-2016", "kharagpur-2016", "kolkata-2016", "gwalior-2017", "amritapuri-2024", "chennai-2024", "chennai-2025"]
SHELL = (f"content check {DAY}: the page's frame only; its problem list is drawn by a script and is not in this copy")
CODECHEF = ["ACM16INF", "ACM16KGP", "ACM16KOL", "GWR17ROL", "ICPCAMROS24", "ICPCCHNOS24", "ICPCCHNOS25"]


def match(s: dict, url: str) -> bool:
    if url.startswith("*"):
        return url[1:] in s["url"]
    return cat.norm_key(s["url"]) == cat.norm_key(url) if hasattr(cat, "norm_key") else s["url"] == url


def main() -> int:
    dry = "--dry-run" in sys.argv
    series = cat.load_series()
    reg_path = ROOT / "registry" / "non-mainline.yaml"
    contests = {}
    for sid, doc in series.items():
        for c in doc["contests"]:
            contests[c["id"]] = (sid, c)
    nonmain = {c["id"]: c for c in cat.load_non_mainline()}
    touched, log = set(), []
    removed = json.loads((ROOT / "data" / "removed-sources.json").read_text())

    def find(cid, url):
        c = contests[cid][1] if cid in contests else nonmain.get(cid)
        if c is None:
            raise SystemExit(f"no contest {cid}")
        hits = [s for s in c.get("sources") or [] if match(s, url)]
        return c, hits

    def mark(cid):
        touched.add(contests[cid][0] if cid in contests else "registry")

    for cid, url in WEB:
        c, hits = find(cid, url)
        for s in hits:
            if "problemset" in s["roles"]:
                s["roles"] = sorted((set(s["roles"]) - {"problemset"}) | {"web"})
                s.pop("contains", None)
                s["note"] = f"{NOTE}: a page that links to the problem files, not the problems: `web`"
                mark(cid); log.append(("web", cid, s["url"]))
    for cid, url in DROP:
        c, hits = find(cid, url)
        for s in hits:
            c["sources"].remove(s)
            if s["url"] not in removed.setdefault(cid, []):
                removed[cid].append(s["url"])
            mark(cid); log.append(("drop", cid, s["url"]))
    for cid, url in LOST:
        c, hits = find(cid, url)
        for s in hits:
            if s.get("url_state") != "replaced":
                s["url_state"], s["url_checked"] = "replaced", DAY
                mark(cid); log.append(("lost", cid, s["url"]))
    for cid, url, cont in CONTAINS:
        c, hits = find(cid, url)
        for s in hits:
            if s.get("contains") != cont and {"problemset", "problem"} & set(s["roles"]):
                s["contains"] = cont
                mark(cid); log.append(("contains", cid, s["url"]))
    queue = []
    for cid, url, role, letter in ADD:
        c, hits = find(cid, url)
        if not hits:
            fields = {"note": f"{NOTE}: linked from the contest's problems page"}
            if letter:
                fields["problem"] = letter
            cat.add_source(c, url, role, **fields)
            cat.sort_sources(c)
            mark(cid); log.append(("add", cid, url))
        queue.append({"contest": cid, "kind": role, "roles": [role], "url": url, "raw_url": url,
                      "pivot": str(c.get("date") or "").replace("-", "")})
    for cid, url, ts, pivot in PINNED:
        queue.append({"contest": cid, "kind": "problemset", "roles": ["problemset"], "url": url, "raw_url": url,
                      "pinned_ts": ts, "pivot": pivot})
    browser = []
    for cid in BROWSER:
        c = contests[cid][1]
        for s in c.get("sources") or []:
            u = s["url"]
            if "problemset" in s["roles"] and ("github.com/" in u and "/blob/" in u or "drive.google.com/file/" in u
                                               or any(u.rstrip("/").endswith("/" + k) for k in CODECHEF)):
                browser.append({"contest": cid, "kind": "problemset", "roles": ["problemset"], "url": u, "raw_url": u,
                                "pivot": str(c.get("date") or "").replace("-", "")})
    for e in log:
        print(*e)
    print(f"{len(log)} changes; {len(queue)} queued for capture, {len(browser)} for the browser")
    if dry:
        return 0
    for sid in sorted(touched - {"registry"}):
        cat.dump_series(sid, series[sid], TOOL)
    if "registry" in touched:   # outside the main list: only `contains:` lines, inserted as text after the roles
        text = reg_path.read_text()
        for cid, url, cont in CONTAINS:
            if cid in nonmain:
                key = f"  - url: {url}\n    roles:\n    - problemset\n"
                if key in text and key + "    contains:" not in text:
                    text = text.replace(key, key + "    contains:\n" + "".join(f"    - {x}\n" for x in cont), 1)
        reg_path.write_text(text)
    (ROOT / "data" / "removed-sources.json").write_text(json.dumps(removed, indent=1, ensure_ascii=False) + "\n")
    (ARCH / "topup-left-2026-12-08.json").write_text(json.dumps({"generated": DAY, "queue": queue}, indent=1) + "\n")
    (ARCH / "topup-left-browser-2026-12-08.json").write_text(json.dumps({"generated": DAY, "queue": browser}, indent=1) + "\n")
    idx = json.loads((ARCH / "index.json").read_text())["captures"]
    marks = [{"path": x["path"], "contest": x["contest"], "url": x["url"], "caveat": SHELL} for x in idx
             if any((x.get("url") or "").rstrip("/").endswith("/" + k) for k in CODECHEF) and "www.codechef.com" in (x.get("url") or "")
             and x.get("source") == "live" and not x.get("content_caveat")]
    (ARCH / "reports" / "content-check-2026-12-08-left.json").write_text(json.dumps({"marks": marks}, indent=1) + "\n")
    print(f"{len(marks)} CodeChef frames to mark")
    return 0


if __name__ == "__main__":
    sys.exit(main())
