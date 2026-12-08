#!/usr/bin/env python3
"""Fredrik's rulings of 2026-12-08 on the questions left from the left-over problem sets.

1. Practice sets are kept as the practice session's problems: `scope: practice session` (swerc-2023,
   seusa-2000 had none) and `contains:` from their copies. tools/coverage.py no longer counts a
   practice-session source toward the contest's problems.
2. chennai-2015's CodeChef ACM15CHN is the Chennai onsite contest (CHN01-CHN12); its title "Kolkata
   Site" is CodeChef's slip. Names held (2019 Wayback copy). The live copies of ACM15CHN and CHN15MOS
   are CodeChef's empty frame: marked, queued for a rendered capture.
3. taiwan-2006's testdata.txt (input and output of pa-pi, beside the set's problems.pdf on NSYSU's
   2006 site) is the contest's test data: `contains: [data]`.
4. icpc.ir/2015/iipc/P94.pdf is the 13th Iran Internet Programming Contest (Sharif, 26 Nov 2015), the
   online round: it moves from tehran-2015 to a new tehran-online-2015 (CMS 2933, out of the triage
   registry: a round is a contest and enters the catalogue when we hold something of it).
5. ethiopia-2021's GitHub address is a file's view written with /tree/: rewritten as /blob/ (the same
   file) and queued for the browser, which takes the file it wraps.
6. (West Africa 2017: settled by its PDF, nothing to change.)
7. urals-2002 is the sixth Ural Championship, 22-27 April 2002 at South Ural State University, which was
   also the Eastern (Ural) subregional of 2002-03 (its own page says so): its two rounds' statements
   are added as urals-2003's are, `scope: round 1` and `round 2`. The set itself waits for the
   two-rounds ruling.

Writes ../archive/topup-rulings-2026-12-08.json (plain) and ../archive/topup-rulings-browser-2026-12-08.json,
and ../archive/reports/content-check-2026-12-08-rulings.json (marks).
Usage: python3 tools/apply_left_rulings_2026_12_08.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_left_rulings_2026_12_08.py"
DAY = "2026-12-08"
PRACTICE = {"nwerc-2016": "https://people.bath.ac.uk/masjhd/2016.NWERC/nwerc2016practice.pdf",
            "swerc-2002": "http://swerc.up.pt/2002/Data/swerc2002_practiceset.pdf",
            "swerc-2023": "https://swerc.eu/2023/problemset/practice-problems.pdf",
            "swerc-2024": "https://swerc.eu/2024/problemset/practice_problemset.pdf",
            "seusa-2000": "http://turing.gcsu.edu/~gadkins/P_practice.html"}
CHN = ["https://www.codechef.com/ACM15CHN", "https://www.codechef.com/CHN15MOS"]
SHELL = f"content check {DAY}: the page's frame only; its problem list is drawn by a script and is not in this copy"
IIPC = "https://icpc.ir/2015/iipc/P94.pdf"
ETH_OLD = "https://github.com/mukerem/ICPC-Journey/tree/master/EtCPC%202021/Problem%20set/ETHCPC'21%20Contest%20Problems.pdf"
ETH_NEW = ETH_OLD.replace("/tree/", "/blob/")
URALS = [("https://sp.urfu.ru/chu/2002/problems1.pdf", "round 1"), ("https://sp.urfu.ru/chu/2002/problems2.pdf", "round 2")]


def main() -> int:
    ser = cat.load_series()
    where = {c["id"]: (sid, c) for sid, d in ser.items() for c in d["contests"]}
    touched = set()
    plain, browser = [], []

    def src(cid, url):
        sid, c = where[cid]
        s = cat.find_source(c, url)
        if s is None:
            raise SystemExit(f"{cid}: no source {url}")
        touched.add(sid)
        return c, s

    for cid, url in PRACTICE.items():                       # 1
        c, s = src(cid, url)
        s["scope"] = "practice session"
        s["contains"] = ["statement"]
    c, s = src("chennai-2015", CHN[0])                       # 2
    s["contains"] = ["names"]
    s["note"] = ("CodeChef titles it \"ACM-ICPC Asia-Kolkata Site Onsite round 2015\", but its problems are CHN01-CHN12, "
                 "the Chennai set (Kolkata's are KOL1501-KOL1511): the title is CodeChef's slip")
    for u in CHN:
        browser.append({"contest": "chennai-2015", "kind": "problemset", "roles": ["problemset"], "url": u, "raw_url": u, "pivot": "20160123"})
    c, s = src("taiwan-2006", "https://guan.cse.nsysu.edu.tw/acm06/testdata.txt")   # 3
    s["contains"] = ["data"]
    t15, s = src("tehran-2015", IIPC)                       # 4
    t15["sources"].remove(s)
    s.pop("scope", None)
    s["contains"] = ["statement"]
    s["note"] = "moved from tehran-2015 2026-12-08: the 13th Iran Internet Programming Contest's problems (Sharif, 26 Nov 2015)"
    removed = json.loads((ROOT / "data" / "removed-sources.json").read_text())
    if IIPC not in removed.setdefault("tehran-2015", []):
        removed["tehran-2015"].append(IIPC)
    (ROOT / "data" / "removed-sources.json").write_text(json.dumps(removed, indent=1, ensure_ascii=False) + "\n")
    doc = ser["tehran-online"]
    if not any(c["id"] == "tehran-online-2015" for c in doc["contests"]):
        slug = json.loads((ROOT / "data" / "cms-shortnames.json").read_text())["2933"]
        doc["contests"].append({
            "id": "tehran-online-2015", "season": 2016, "name": "Asia  2015 Tehran - Internet Programming Contest",
            "date": "2015-11-26", "cms_ids": [2933], "parent": "tehran-2015",
            "sources": [{"url": f"https://icpc.global/regionals/finder/{slug}/standings", "roles": ["standings"]}, s],
            "provenance": ["name, date and the contest it advances to from the ICPC CMS record 2933",
                           "the problem set's own heading: 13th Iran Internet Programming Contest, 2015-2016, Sharif University "
                           "of Technology, 26 Nov. 2015 (icpc.ir/2015/iipc/P94.pdf)",
                           "in the triage registry as a preliminary until 2026-12-08 (rulings: a round is a contest, and it enters "
                           "the catalogue when we hold something of it; ruling of 2026-12-08 on the left-over problem sets)"]})
        doc["contests"].sort(key=lambda x: int(x["id"].rsplit("-", 1)[1]))
        for a, b in zip(doc["contests"], doc["contests"][1:]):
            a["next"] = b["id"]
        doc["contests"] = [cat.normalise_contest(c) for c in doc["contests"]]
        touched.add("tehran-online")
        p = ROOT / "registry" / "cms-triage.yaml"
        blocks = re.split(r"(?m)(?=^- cms_id: \d+$)", p.read_text())
        p.write_text("".join(b for b in blocks if not b.startswith("- cms_id: 2933\n")))
    c, s = src("ethiopia-2021", ETH_OLD)                     # 5
    s["url"] = ETH_NEW
    s["note"] = "address written with /blob/ 2026-12-08: the /tree/ form names the same file"
    browser.append({"contest": "ethiopia-2021", "kind": "problemset", "roles": ["problemset"], "url": ETH_NEW, "raw_url": ETH_NEW, "pivot": "20210923"})
    sid, c = where["urals-2002"]                             # 7
    for u, scope in URALS:
        cat.add_source(c, u, "problemset", scope=scope, note="the round's problems, linked from the championship's page (ruling of 2026-12-08)")
        plain.append({"contest": "urals-2002", "kind": "problemset", "roles": ["problemset"], "url": u, "raw_url": u, "pivot": "20020422"})
    cat.sort_sources(c)
    touched.add(sid)
    for sid in sorted(touched):
        cat.dump_series(sid, ser[sid], TOOL)
    (ARCH / "topup-rulings-2026-12-08.json").write_text(json.dumps({"generated": DAY, "queue": plain}, indent=1) + "\n")
    (ARCH / "topup-rulings-browser-2026-12-08.json").write_text(json.dumps({"generated": DAY, "queue": browser}, indent=1) + "\n")
    idx = json.loads((ARCH / "index.json").read_text())["captures"]
    marks = [{"path": x["path"], "contest": x["contest"], "url": x["url"], "caveat": SHELL} for x in idx
             if x.get("url") in CHN and x.get("source") == "live" and not x.get("content_caveat")]
    (ARCH / "reports" / "content-check-2026-12-08-rulings.json").write_text(json.dumps({"marks": marks}, indent=1) + "\n")
    print(f"series: {sorted(touched)}; {len(plain)} plain and {len(browser)} browser items queued; {len(marks)} frames to mark")
    return 0


if __name__ == "__main__":
    sys.exit(main())
