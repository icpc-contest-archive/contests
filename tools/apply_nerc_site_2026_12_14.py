#!/usr/bin/env python3
"""The NERC site check of 2026-12-14 (reports/nerc-site-check-2026-12-14.md): the catalogue catches up.

- The files of nerc.itmo.ru/archive/ that the problem repos now hold, and the documents they held
  already, become sources of every contest that uses the set: packs with `held_in`, statements and
  editorials without. An address a contest already cites on one of the site's host names is left alone.
- nerc-2026 ran on 2026-12-13: date, location, standings, problem set, editorial.
- north-russia-qualification-2026 is added; the qualification sets of 2019, 2025 and 2026 are made.
Holdings are then set by tools/apply_repo_holdings_2026_12_08.py. A second run changes nothing.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_nerc_site_2026_12_14.py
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
from catalogue import add_source, dump_series, load_series, load_sets  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_nerc_site_2026_12_14.py"
ARCHIVE = Path(os.environ.get("ICPC_PROBLEM_ARCHIVE", Path.home() / "GitHub" / "icpc-problem-archive"))
BASE = "https://nerc.itmo.ru/archive/"
JURY = "the jury archive: one folder per problem with statement source, tests or generators, solutions and checker"
TESTS = "the jury's tests"
SRC = "the statements' LaTeX sources"

# (set, path under /archive/, role, contains, pack, note)
ROWS = [
    ("neerc-2001", "2001/problems-html.zip", "problemset", ["statement"], False, "the statements as HTML pages"),
    ("neerc-2001", "2001/problems-rtf.zip", "problemset", ["statement"], False, "the statements as RTF documents"),
    ("neerc-2003", "2003/problems.ps", "problemset", ["statement"], False, None),
    ("neerc-2005", "2005/problems/problems.ps", "problemset", ["statement"], False, None),
    ("neerc-2016", "2016/neerc-2016-archive.zip", "problemset", ["package"], True, JURY),
    ("neerc-2016", "2016/neerc-2016-tests.zip", "problemset", ["data"], True, TESTS),
    ("nerc-2017", "2017/neerc-2017-tests.zip", "problemset", ["data"], True, TESTS),
    ("nerc-2019", "2019/nerc-2019-archive.zip", "problemset", ["package"], True, JURY),
    ("nerc-2020", "2020/nerc-2020-offline-archive.7z", "problemset", ["package"], True, JURY),
    ("nerc-online-2020", "2020/nerc-2020-online-archive.7z", "problemset", ["package"], True, JURY),
    ("nerc-2021", "2021/nerc-2021-archive.zip", "problemset", ["package"], True, JURY),
    ("nerc-2022", "2022/nef-2022-archive.zip", "problemset", ["package"], True, JURY),
    ("nerc-2023", "2023/nef-2023-archive.zip", "problemset", ["package"], True, JURY),
    ("nerc-2024", "2024/nef-2024-archive.zip", "problemset", ["package"], True, JURY),
    ("north-russia-2003", "2003/northern/archive.rar", "problemset", ["package"], True, JURY),
    ("north-russia-2004", "2004/northern/problems-sources.rar", "problemset", ["statement"], False, SRC),
    ("north-russia-2005", "2005/northern/problems.rar", "problemset", ["data", "solutions"], True, "tests, solutions and checkers, one folder per problem"),
    ("north-russia-2005", "2005/northern/statements-sources.rar", "problemset", ["statement"], False, SRC),
    ("north-russia-2009", "2009/northern/problems.ps", "problemset", ["statement"], False, None),
    ("north-russia-2009", "2009/northern/north-2009-analysis.pps", "editorial", None, False, None),
    ("north-russia-2010", "2010/northern/problems.ps", "problemset", ["statement"], False, None),
    ("north-russia-2010", "2010/northern/analysis.pdf", "editorial", None, False, None),
    ("north-russia-2010", "2010/northern/analysis-presentation.pdf", "editorial", None, False, None),
    ("north-russia-2011", "2011/northern/north-2011-statements.rar", "problemset", ["statement"], False, SRC),
    ("north-russia-2014", "2014/northern/north-2014-analysis.pdf", "editorial", None, False, None),
    ("north-russia-2016", "2016/northern/north-2016-archive.7z", "problemset", ["package"], True, JURY),
    ("north-russia-2016", "2016/northern/north-2016-statements.7z", "problemset", ["statement"], False, SRC),
    ("north-russia-2017", "2017/northern/north-2017-archive.7z", "problemset", ["package"], True, JURY),
    ("north-russia-2017", "2017/northern/north-2017-statements.7z", "problemset", ["statement"], False, SRC),
    ("north-russia-2017", "2017/northern/north-2017-tests.7z", "problemset", ["data"], True, TESTS),
    ("north-russia-2017", "2017/northern/north-2017-analysis.pdf", "editorial", None, False, None),
    ("north-russia-2018", "2018/northern/north-2018-archive.zip", "problemset", ["package"], True, JURY),
    ("north-russia-2018", "2018/northern/north-2018-analysis.pdf", "editorial", None, False, None),
    ("north-russia-2021", "2021/northern/arhive.zip", "problemset", ["package"], True, JURY),
    ("north-russia-2023", "2023/northern/archive.zip", "problemset", ["package"], True, JURY),
    ("north-russia-2023", "2023/northern/tutorial.pdf", "editorial", None, False, None),
    ("north-russia-2024", "2024/northern/tutorial.pdf", "editorial", None, False, None),
    ("north-russia-qualification-2019", "2019/northern/nwq-2019-archive.7z", "problemset", ["package"], True, JURY),
    ("north-russia-qualification-2019", "2019/northern/nwq-2019-tutorials.pdf", "editorial", None, False, None),
    ("north-russia-qualification-2021", "2021/northern/nwq-2021-archive.zip", "problemset", ["package"], True, JURY),
    ("north-russia-qualification-2022", "2022/northern/nwq-2022-archive.zip", "problemset", ["package"], True, JURY),
    ("north-russia-qualification-2022", "2022/northern/nwq-2022-tutorials.pdf", "editorial", None, False, None),
    ("north-russia-qualification-2023", "2023/northern/nwq-2023-archive.zip", "problemset", ["package"], True, JURY),
    ("north-russia-qualification-2023", "2023/northern/nwq-2023-tutorials.pdf", "editorial", None, False, None),
    ("north-russia-qualification-2024", "2024/northern/nwq-2024-archive.zip", "problemset", ["package"], True, JURY),
    ("north-russia-qualification-2024", "2024/northern/nwq-2024-statements-ru.pdf", "problemset", ["statement"], False, "the statements in Russian"),
    ("north-russia-qualification-2024", "2024/northern/nwq-2024-tutorial.pdf", "editorial", None, False, None),
    ("north-russia-qualification-2025", "2025/northern/nwq-2025-archive.7z", "problemset", ["package"], True, JURY),
    ("north-russia-qualification-2025", "2025/northern/nwq-2025-statements.pdf", "problemset", ["statement"], False, None),
    ("north-russia-qualification-2025", "2025/northern/nwq-2025-statements-ru.pdf", "problemset", ["statement"], False, "the statements in Russian"),
    ("north-russia-qualification-2025", "2025/northern/nwq-2025-tutorial.pdf", "editorial", None, False, None),
    ("north-russia-qualification-2025", "2025/northern/nwq-2025-tutorial-ru.pdf", "editorial", None, False, "in Russian"),
    ("north-russia-qualification-2026", "2026/northern/nwq-2026-archive.7z", "problemset", ["package"], True, JURY),
    ("north-russia-qualification-2026", "2026/northern/nwq-2026-statements-ru.pdf", "problemset", ["statement"], False, "the statements, published in Russian only"),
    ("north-russia-qualification-2026", "2026/northern/nwq-2026-tutorial-ru.pdf", "editorial", None, False, "in Russian"),
    ("nerc-2026", "2026/nef-2026-statement.pdf", "problemset", ["statement"], False, None),
    ("nerc-2026", "2026/nef-2026-tutorial.pdf", "editorial", None, False, None),
]
# cited by one contest only, whatever set it uses
CONTEST_ROWS = [
    ("azerbaijan-2024", "2024/azerbaijan/statements-ru.pdf", "problemset", ["statement"], "the statements in Russian"),
    ("nerc-2026", "2026/standings.html", "scoreboard", None, "final board ('5:00:00 of 5:00:00, status: over') as served 2026-12-15"),
    ("nerc-2026", "2026.html", "web", None, "the organisers' archive page of the 2026-2027 NERC season"),
]
NEW_SETS = ["nerc-2026", "north-russia-qualification-2019", "north-russia-qualification-2025", "north-russia-qualification-2026"]


def key(u: str) -> str:
    u = re.sub(r"^https?://", "", u)
    u = re.sub(r"^(neerc\.ifmo\.ru|nerc\.ifmo\.ru|neerc\.itmo\.ru)", "nerc.itmo.ru", u)
    return u.replace("/past/", "/archive/").lower()


def pid(sid: str, label: str, name: str) -> str:
    return "p-" + hashlib.sha1(f"{sid}|{label}|{name}".encode()).hexdigest()[:8]


def main() -> int:
    series = load_series()
    where = {c["id"]: (sid, c) for sid, s in series.items() for c in s["contests"]}
    touched: set[str] = set()
    made = added = 0

    # north-russia-qualification-2026: a new contest
    q = series["north-russia-qualification"]
    if "north-russia-qualification-2026" not in where:
        c = {"id": "north-russia-qualification-2026", "season": 2027, "name": "2026 ICPC Northwestern Russia Qualification",
             "date": "2026-10-25", "parent": "north-russia-2026", "sources": [],
             "provenance": ["added 2026-12-14 from the organisers' pages (https://nerc.itmo.ru/archive/2026/northern/): name and date from "
                            "the statements, headed 'Квалификация Северо-Запада России, ICPC 2026-2027 … 25 октября 2026'; "
                            "the contest it advances to as in earlier years; no ICPC CMS record known"]}
        q["contests"].append(c)
        where[c["id"]] = ("north-russia-qualification", c)
        prev = where["north-russia-qualification-2025"][1]
        prev.setdefault("next", c["id"])
        touched.add("north-russia-qualification")

    # nerc-2026 ran
    sid, c = where["nerc-2026"]
    if c.get("status") == "upcoming":
        del c["status"]
        c["date"] = "2026-12-13"
        c["location"] = "St. Petersburg, Novosibirsk, Almaty, Tbilisi"
        c.setdefault("provenance", []).append(
            "ran on 2026-12-13: date and location from the statements (https://nerc.itmo.ru/archive/2026/nef-2026-statement.pdf, headed "
            "'St. Petersburg, Novosibirsk, Almaty, Tbilisi, December 13th, 2026'), 2026-12-14")
        touched.add(sid)

    # the new sets, from the repos' status.yaml
    for setid in NEW_SETS:
        f = ROOT / "problemsets" / f"{setid}.yaml"
        if not f.exists():
            sf = ARCHIVE / setid / "status.yaml"
            doc = {"id": setid, "contests": [{"contest": setid}]}
            rows = (yaml.safe_load(sf.read_text()) or {}).get("problems") if sf.exists() else None
            if rows:
                ids = [pid(setid, r["label"], r["name"]) for r in rows]
                doc["count"] = len(rows)
                doc["contests"][0]["letters"] = {r["label"]: i for r, i in zip(rows, ids)}
                provisional = setid == "north-russia-qualification-2026"   # short names there are our own translation
                doc["problems"] = [{"id": i, "name": r["name"], **({} if provisional else {"short_name": r["short_name"]})}
                                   for r, i in zip(rows, ids)]
                doc["provenance"] = [f"set made 2026-12-14: problems, letters and count read off icpc-problem-archive/{setid}/status.yaml"
                                     + ("; titles in Russian as published, no short names yet" if provisional else "")]
            else:
                doc["repo"] = f"icpc-problem-archive/{setid}"
                doc["provenance"] = [f"set made 2026-12-14: the archive has the repo icpc-problem-archive/{setid}, whose material is not sorted yet"]
            f.write_text(dump_set(doc))
            made += 1
        s, c = where[setid]
        if not c.get("problems"):
            c["problems"] = {"set": setid}
            touched.add(s)

    sets = load_sets()

    def cite(cid: str, path: str, role: str, contains, held, note) -> None:
        nonlocal added
        s, c = where[cid]
        url = BASE + path
        if any(key(x["url"]) == key(url) for x in c.get("sources") or []):
            return
        fields = {"note": note}
        if contains:
            fields["contains"] = contains
        if held:
            fields["held_in"] = held
        _, ch = add_source(c, url, role, **fields)
        if ch:
            added += 1
            touched.add(s)

    for setid, path, role, contains, pack, note in ROWS:
        doc = sets[setid]
        for m in doc["contests"]:
            cite(m["contest"], path, role, contains, f"icpc-problem-archive/{setid}" if pack else None, note)
    for cid, path, role, contains, note in CONTEST_ROWS:
        cite(cid, path, role, contains, None, note)

    for s in sorted(touched):
        dump_series(s, series[s], TOOL)
    print(f"{made} sets made, {added} sources added, {len(touched)} series files changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
