#!/usr/bin/env python3
"""The problem packs the contest archive still held go to the problem archive (ruling of 2026-12-02, decision 54).

A pack is an archive with test data or solutions (DEFINITIONS.md, `held_in`). For each of them:
  - its source gets `held_in: icpc-problem-archive/<repo>` (and a `contains:` where it had none)
  - the set gets `repo:` and the holdings the repo has, read from the repo's status.yaml; a holding
    the set already records is never lowered
  - a set that did not exist is made (Taiwan's NCPC and its preliminary), with the letters and titles
    the repo's status.yaml has; where that lists no problems (the repo holds only the application
    division's files) the set records the repo and nothing else
  - korea-2001 gets its two missing letters and rmc-2004 its letter map, both from the repos
rmc-2004's archive holds statements, example data and clarifications only: it is not a pack, keeps
its copy in the contest archive, and its set only gains the repo.

Reads the local clones in ~/GitHub/icpc-problem-archive (override with PROBLEM_ARCHIVE). Run once
from the contests repo root; validate afterwards.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series, normalise_contest, sources  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_packs_2026_12_02.py"
PA = Path(os.environ.get("PROBLEM_ARCHIVE", Path.home() / "GitHub" / "icpc-problem-archive"))
# (contest = repo, address of the pack, contains when the source has none)
NCPC = "https://ncpc.ntnu.edu.tw/file/"
PACKS = [
    ("bapc-2005", "https://2005.bapc.eu/problems/bapc.tar.gz", None),
    ("bapc-2011", "http://2012.bapc.eu/oudeopgaven/Finals.zip", None),
    ("bapc-2013", "https://2013.bapc.eu/docs/BAPC2013.zip", ["statement", "data", "solutions"]),
    ("bapc-2014", "https://2014.bapc.eu/problemset.zip", None),
    ("bulgaria-2012", "http://bcpc.eu/XXIV/files/authors.zip", ["data", "solutions"]),
    ("korea-2001", "http://icpc.baylor.edu/past/icpc2002/regionals/Taejon01/problems_2001.zip", None),
    ("nena-atlantic-2016", "https://scienceatlantic.ca/wp/site/wp-content/uploads/2014/07/Problems16.zip", None),
    ("nena-atlantic-2017", "https://scienceatlantic.ca/wp/site/wp-content/uploads/2018/06/acpc-2017-master.zip", None),
    ("pacnw-1999", "http://acmicpc-pacnw.org/ProblemSet/1999/ForTheWeb.ZIP", None),
    ("pacnw-2007", "http://acmicpc-pacnw.org/ProblemSet/2007/ICPC_PacNW_2007.zip", None),
    *[(f"rmc-{y}", f"https://org.coloradomesa.edu/~wmacevoy/rmrc/{y}/problems.zip", None) for y in range(2005, 2013)],
    ("swerc-2009", "http://pc.fdi.ucm.es/swerc/swerc09/swerc09-problem-set.rar", None),
    ("taiwan-ncpc-2006", NCPC + "95/95C-prob.rar", None),
    ("taiwan-ncpc-2007", NCPC + "96/96C-prob.rar", None),
    ("taiwan-ncpc-2008", NCPC + "97/97C-prob.rar", None),
    ("taiwan-ncpc-2010", NCPC + "99/data.rar", None),
    *[("taiwan-ncpc-2011", NCPC + f"100/100C-prob{i}.rar", None) for i in (1, 2, 3, 4)],
    ("taiwan-ncpc-2013", NCPC + "102/data.rar", None),
    ("taiwan-ncpc-2014", NCPC + "103/103C-prob.zip", None),
    ("taiwan-ncpc-2015", NCPC + "104/NCPC2015R3-data.rar", None),
    ("taiwan-ncpc-2016", NCPC + "105/NCPC16final.zip", ["statement", "data"]),
    ("taiwan-ncpc-2017", NCPC + "106/NCPC17final.rar", ["statement", "data"]),
    ("taiwan-ncpc-2017", NCPC + "106/prob.rar", None),
    ("taiwan-ncpc-2018", NCPC + "107/NCPC18final.rar", ["statement", "data"]),
    ("taiwan-ncpc-2018", NCPC + "107/prob.rar", None),
    ("taiwan-ncpc-2026", NCPC + "115/%E6%B1%BA%E8%B3%BD-115.zip", ["statement", "data"]),
    ("taiwan-ncpc-preliminary-2016", NCPC + "105/NCPC2016P.zip", ["statement", "data"]),
    ("taiwan-ncpc-preliminary-2017", NCPC + "106/NCPC2017P.rar", ["statement", "data"]),
    ("taiwan-ncpc-preliminary-2018", NCPC + "107/NCPC2018P.rar", ["statement", "data"]),
    ("taiwan-ncpc-preliminary-2019", NCPC + "108/%E5%88%9D%E8%B3%BD-108.rar", ["statement", "data"]),
    ("taiwan-ncpc-preliminary-2023", NCPC + "112/NCPC%E5%88%9D%E8%B3%BD%E6%B8%AC%E8%B3%87-112.zip", None),
    ("taiwan-ncpc-preliminary-2025", NCPC + "114/r1-114.zip", ["statement", "data"]),
    # added 2026-12-03: the seven files over the capture cap of 30 MB, fetched straight into the repos
    ("taiwan-ncpc-2009", NCPC + "98/98C-prob.rar", None),
    ("taiwan-ncpc-2016", NCPC + "105/722767652.rar", None),
    ("taiwan-ncpc-2019", NCPC + "108/%E6%B1%BA%E8%B3%BD-108.rar", ["statement", "data"]),
    ("taiwan-ncpc-2022", NCPC + "111/2022NCPC_testcase.zip", None),
    ("taiwan-ncpc-2023", NCPC + "112/NCPC%E6%B1%BA%E8%B3%BD%E6%B8%AC%E8%B3%87-112.zip", None),
    ("taiwan-ncpc-2025", NCPC + "114/r2-114.zip", ["statement", "data"]),
    ("taiwan-ncpc-preliminary-2026", NCPC + "115/%E5%88%9D%E8%B3%BD-115.zip", ["statement", "data"]),
    ("tehran-2012", "https://icpc.ir/2012/problems/TD.zip", None),
    ("tehran-2013", "https://icpc.ir/2013/problems/TD.zip", None),
    ("tehran-2014", "http://icpc.sharif.edu/2014/problems/TD.zip", None),
]
REPO_ONLY = ["rmc-2004"]          # a repo was made, but its archive is not a pack
LETTERS = {   # read off the repos: korea-2001's statements name letter and title; rmc-2004's records/index.html lists A to H
    "korea-2001": {"C": "Modular Multiplication of Polynomials", "H": "Square Destroyer"},
    "rmc-2004": {"A": "Gold Coins", "B": "Shortest Prefixes", "C": "Squares", "D": "Hire and Fire", "E": "Mix and Build",
                 "F": "Blackjack", "G": "Litmus Test", "H": "Scrambled Polygon"},
}
RANK = {"none": 0, "partial": 1, "full": 2}


def pid(setid: str, letter: str, name: str) -> str:
    return "p-" + hashlib.sha1(f"{setid}|{letter}|{name}".encode()).hexdigest()[:8]


def holdings(repo: str) -> tuple[dict, dict, list]:
    probs = yaml.safe_load((PA / repo / "status.yaml").read_text()).get("problems") or []
    n = len(probs)
    have = {"statement": sum(bool(p["statement"]) for p in probs), "data": sum("secret" in p["data"] for p in probs),
            "solutions": sum(bool(p["solutions"]) for p in probs), "package": sum(p["package"] in ("complete", "verified") for p in probs)}
    level = {k: "full" if n and v == n else "partial" if v else "none" for k, v in have.items()}
    if not n and (PA / repo / "statements" / f"{repo}.pdf").exists():
        level["statement"] = "full"
    return level, {k: v for k, v in have.items() if level[k] == "partial"}, probs


def main() -> int:
    ser = load_series()
    where = {c["id"]: sid for sid, doc in ser.items() for c in doc["contests"]}
    touched = set()
    n_src = 0
    for repo, url, what in PACKS:
        c = next(c for c in ser[where[repo]]["contests"] if c["id"] == repo)
        s = next(s for s in sources(c) if s["url"] == url)
        s["held_in"] = f"icpc-problem-archive/{repo}"
        if what and "contains" not in s:
            s["contains"] = what
        s.pop("archived", None)
        n_src += 1
        touched.add(where[repo])
    n_sets = 0
    n_new = 0
    for repo in [*dict.fromkeys(r for r, _, _ in PACKS), *REPO_ONLY]:
        level, counts, probs = holdings(repo)
        p = ROOT / "problemsets" / f"{repo}.yaml"
        if p.exists():
            d = yaml.safe_load(p.read_text())
        else:
            n_new += 1
            if probs:
                d = {"id": repo, "count": len(probs), "contests": [{"contest": repo, "letters": {}}], "problems": []}
                for pr in probs:
                    i = pid(repo, str(pr["label"]), pr["name"])
                    d["problems"].append({"id": i, "name": pr["name"]})
                    d["contests"][0]["letters"][str(pr["label"])] = i
                d["provenance"] = [f"made 2026-12-02: letters and titles as the status.yaml of icpc-problem-archive/{repo} has them, read from the statements held there"]
            else:
                d = {"id": repo, "complete": False, "contests": [{"contest": repo}],
                     "provenance": [f"made 2026-12-02 to record the repo: icpc-problem-archive/{repo} lists no problems (it holds the application division's files, and documents that have not been read as a problem set)"]}
            c = next(c for c in ser[where[repo]]["contests"] if c["id"] == repo)
            assert not c.get("problems"), repo
            c["problems"] = {"set": repo}
            touched.add(where[repo])
        d.setdefault("repo", f"icpc-problem-archive/{repo}")
        assert d["repo"] == f"icpc-problem-archive/{repo}", (repo, d["repo"])
        for k, v in level.items():
            if RANK[v] > RANK.get(d.get(k) or "none", 0):
                d[k] = v
                if v == "partial":
                    d.setdefault("counts", {})[k] = counts[k]
        for k in ("statement", "data", "solutions", "package"):
            d.setdefault(k, "none")
        if repo in LETTERS:
            m = next(e for e in d["contests"] if e["contest"] == repo)
            letters = dict(m.get("letters") or {})
            by = {pr["name"]: pr["id"] for pr in d["problems"]}
            for L, name in LETTERS[repo].items():
                assert letters.get(L) in (None, by[name]), (repo, L)
                letters[L] = by[name]
            m["letters"] = dict(sorted(letters.items()))
            m.pop("labels", None)
            if d.get("letters") == "unknown":
                del d["letters"]
            line = f"letters {', '.join(LETTERS[repo])} read from the material held in icpc-problem-archive/{repo} (2026-12-02)"
            if line not in d.setdefault("provenance", []):
                d["provenance"].append(line)
        p.write_text(dump_set(d))
        n_sets += 1
    for sid in sorted(touched):
        doc = ser[sid]
        doc["contests"] = [normalise_contest(c) for c in doc["contests"]]
        dump_series(sid, doc, TOOL)
    print(f"{n_src} pack sources marked held_in; {n_sets} sets given their repo and holdings ({n_new} new)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
