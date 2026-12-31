#!/usr/bin/env python3
"""Repos built from online-judge copies, and data levels corrected (Fredrik, 2026-12-21: "yes" to both).

- 23 Northern Eurasia sets whose statements are held only from online judges have a repo now: repo, statement and
  short names are read off its status.yaml. south-russia-2003 gets its tenth problem, moscow-2023 its letters.
- far-east-russia-2003, 2004, 2016 and 2018: data is partial. The packages do not hold every test input (the rest are
  generated at judging time); full came from counting any test (apply_repo_holdings_2026_12_08.py).
- urals-2005: the Timus list space=21 is dropped. Its problems name their source as the IX Urals Programming Contest of
  April 2005, which is not the regional of October 2005.
A second run changes nothing.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_judge_repos_2026_12_21.py
"""
from __future__ import annotations

import re
import sys

import yaml

from apply_ne_regionals_2026_12_21 import ARCHIVE, DAY, ROOT, pid
from catalogue import add_source, dump_series, load_series
from merge_problemsets import dump_set

TOOL = "apply_judge_repos_2026_12_21.py"
SETS = ([f"central-russia-{y}" for y in (2000, 2001, 2002, 2003, 2020, 2021)] + ["north-russia-2002"]
        + [f"moscow-{y}" for y in (2018, 2021, 2022, 2023, 2024, 2025)] + [f"south-russia-{y}" for y in (2002, 2003, 2004, 2011)]
        + [f"urals-{y}" for y in (2006, 2007, 2008)] + [f"west-neerc-{y}" for y in (2001, 2003, 2004)])
PARTIAL = ["far-east-russia-2003", "far-east-russia-2004", "far-east-russia-2016", "far-east-russia-2018"]
ORDER = ["id", "name", "aliases", "repo", "count", "complete", "letters", "statement", "data", "solutions", "package", "counts", "contests"]
TIMUS = "https://acm.timus.ru/problemset.aspx?space=21"


def main() -> int:
    n = 0

    def save(doc: dict) -> int:
        f = ROOT / "problemsets" / f"{doc['id']}.yaml"
        text = dump_set({**{k: doc[k] for k in ORDER if k in doc}, **{k: v for k, v in doc.items() if k not in ORDER}})
        if f.read_text() == text:
            return 0
        f.write_text(text)
        return 1

    load = lambda s: yaml.safe_load((ROOT / "problemsets" / f"{s}.yaml").read_text())  # noqa: E731
    norm = lambda t: re.sub(r"\W", "", t.lower())  # noqa: E731
    for sid in SETS:
        repo = yaml.safe_load((ARCHIVE / sid / "status.yaml").read_text())["problems"]
        doc = load(sid)
        if doc.get("repo") == f"icpc-problem-archive/{sid}":
            continue
        rows = {norm(p["name"]): p for p in doc["problems"]}
        if sid == "south-russia-2003":
            u = "https://codeforces.com/problemsets/acmsguru/problem/99999/189"
            doc["problems"].append({"id": pid(sid, "SGU 189", "Perl-like Substr"), "name": "Perl-like Substr",
                                    "judges": [{"judge": "sgu", "url": u, "id": "189"}]})
            rows[norm("Perl-like Substr")] = doc["problems"][-1]
            doc.pop("complete", None)
            doc["provenance"].append(f"Perl-like Substr added: number 189 of the judge's archive names this contest as its source ({DAY})")
        assert len(repo) == len(rows) == len(doc["problems"]), (sid, len(repo), len(rows))
        for r in repo:
            rows[norm(r["name"])].setdefault("short_name", r["short_name"])
        if sid == "moscow-2023":
            doc["contests"][0]["letters"] = {r["label"]: rows[norm(r["name"])]["id"] for r in repo}
            doc["provenance"].append(f"letters: the titles begin with A to M, in the judge's order ({DAY})")
        doc["repo"] = f"icpc-problem-archive/{sid}"
        doc["statement"] = "full"
        for k in ("data", "solutions", "package"):
            doc.setdefault(k, "none")
        doc.setdefault("provenance", []).append(f"statements copied from online judges, in {doc['repo']} ({DAY})")
        n += save(doc)
    for sid in PARTIAL:
        doc = load(sid)
        if doc["data"] == "full" and doc.get("package") != "full":   # a packaged set is always full (ruling 2026-12-31)
            doc["data"] = "partial"
            doc.setdefault("provenance", []).append("data: partial, not full: the packages do not hold every test input, the rest are generated "
                                                    f"at judging time ({DAY})")
            n += save(doc)

    series = load_series()
    c = next(c for c in series["south-russia"]["contests"] if c["id"] == "south-russia-2011")
    if add_source(c, "https://codeforces.com/gym/100151/problems", "problemset", contains=["statement"], judge="codeforces",
                  held_in="icpc-problem-archive/south-russia-2011", note="all the statements on one page", url_state="live", url_checked=DAY)[1]:
        dump_series("south-russia", series["south-russia"], TOOL)
        n += 1
    c = next(c for c in series["urals"]["contests"] if c["id"] == "urals-2005")
    keep = [s for s in c["sources"] if s["url"] != TIMUS]
    if len(keep) != len(c["sources"]):
        c["sources"] = keep
        c.setdefault("provenance", []).append(f"the problem list {TIMUS} was dropped: its problems are the IX Urals Programming Contest's of "
                                              f"April 2005, not this regional's ({DAY})")
        dump_series("urals", series["urals"], TOOL)
        n += 1
    df = ROOT / "data" / "source-descriptions" / "urals" / "urals-2005.yaml"
    blocks = re.split(r"(?m)(?=^- url: )", df.read_text())
    keep_b = [b for b in blocks if not b.startswith(f"- url: {TIMUS}\n")]
    if len(keep_b) != len(blocks):
        df.write_text("".join(keep_b))
        n += 1
    print("files changed:", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
