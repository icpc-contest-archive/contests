#!/usr/bin/env python3
"""Northern Eurasia regionals, 2026-12-21: the catalogue catches up with the problem repos.

- Northwestern Russia: the jury archives of 2018, 2021 and the qualifications of 2019 and 2021-2026 are sorted.
- Far Eastern Russia: the problem sets on the organisers' CATS judge are in the repos (2003-2025); the
  qualifications of 2017-2021, 2025 and 2026 get their sets, and 2018, 2020 and 2026 leave the triage registry.
- Belarus Qualification 2019 and 2024-2026: sets from the organisers' judge; 2026 leaves the triage registry.
`data` is full only where every test input is held for every problem; the counts are in PARTIAL below.
A second run changes nothing.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_ne_regionals_2026_12_21.py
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
from catalogue import add_source, dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_ne_regionals_2026_12_21.py"
ARCHIVE = Path(os.environ.get("ICPC_PROBLEM_ARCHIVE", Path.home() / "GitHub" / "icpc-problem-archive"))
DAY = "2026-12-21"
Q, F, FQ, BQ = "north-russia-qualification-", "far-east-russia-", "far-east-russia-qualification-", "west-neerc-qualification-"
CID = {F + "2003": 3991, F + "2004": 509770, F + "2005": 537878, F + "2006": 565452, F + "2007": 608547, F + "2008": 651996,
       F + "2009": 706495, F + "2010": 758557, F + "2011": 806900, F + "2012": 869774, F + "2013": 904847, F + "2014": 958810,
       F + "2015": 1013317, F + "2016": 1089459, F + "2017": 1206924, F + "2018": 1821567, F + "2019": 2626943, F + "2020": 4998079,
       F + "2021": 5481581, F + "2025": 6466158, FQ + "2017": 1179963, FQ + "2018": 1821559, FQ + "2019": 2626950,
       FQ + "2020": 4914531, FQ + "2021": 5400553, FQ + "2025": 6447528, FQ + "2026": 6801982}
BSU = {BQ + "2019": (83, None), BQ + "2024": (242, "bsu2024stud"), BQ + "2025": (271, "icpc2025"), BQ + "2026": (288, "icpc2026qual")}
FULL_DATA = {"north-russia-2018", Q + "2025", Q + "2026"}
# tests held as files / tests used, as far as the jury archives have them (the rest come from the generators)
PARTIAL = {"north-russia-2021": "26 of 779", Q + "2019": "94 of 367", Q + "2021": "130 of 700", Q + "2022": "128 of 320",
           Q + "2023": "130 of 489", Q + "2024": "80 of 481"}
NEW = {FQ + "2018": (3676, 2019, "2018 Far Eastern Qualification", "2018-10-06"),
       FQ + "2020": (4560, 2021, "2020 Far Eastern Qualification", None),
       FQ + "2026": (9786, 2027, "2026 ICPC Far Eastern Russia Qualification", "2026-11-01"),
       BQ + "2026": (9795, 2027, "2026 ICPC Belarus Qualification", "2026-10-11")}


def pid(sid: str, label: str, name: str) -> str:
    return "p-" + hashlib.sha1(f"{sid}|{label}|{name}".encode()).hexdigest()[:8]


def level(n: int, cnt: int) -> str:
    return "none" if not n else ("full" if n >= cnt else "partial")


def main() -> int:
    series = load_series()
    where = {c["id"]: (sid, c) for sid, s in series.items() for c in s["contests"]}
    touched: set[str] = set()

    # contests that leave the triage registry
    tf = ROOT / "registry" / "cms-triage.yaml"
    rows = re.split(r"(?m)(?=^- cms_id: \d+$)", tf.read_text())
    drop = {v[0] for v in NEW.values()} | {9784}
    keep = [b for b in rows if not (m := re.match(r"- cms_id: (\d+)\n", b)) or int(m.group(1)) not in drop]
    if len(keep) != len(rows):
        tf.write_text("".join(keep))
    c = where[Q + "2026"][1]
    if not c.get("cms_ids"):
        items = list(c.items())
        at = [k for k, _ in items].index("date") + 1
        c.clear()
        c.update(items[:at] + [("cms_ids", [9784])] + items[at:])
        c["provenance"] = [p.replace("; no ICPC CMS record known", "") for p in c["provenance"]]
        c["provenance"].append("ICPC CMS record 9784 (same name and day; it was in the triage registry), 2026-12-21")
        touched.add("north-russia-qualification")
    for cid, (cms, season, name, date) in NEW.items():
        if cid in where:
            continue
        ser, year = cid.rsplit("-", 1)
        c = {"id": cid, "season": season, "name": name, **({"date": date} if date else {}), "cms_ids": [cms],
             "parent": ser.replace("-qualification", "") + "-" + year, "sources": [],
             "provenance": [f"name{', date' if date else ''} and the contest it advances to from the ICPC CMS record {cms}",
                            f"in the triage registry as a preliminary until {DAY} (rulings: a round is a contest, and it enters the "
                            "catalogue when we hold something of it)"]}
        lst = series[ser]["contests"]
        lst.append(c)
        lst.sort(key=lambda x: x["id"])
        i = lst.index(c)
        if i:
            lst[i - 1]["next"] = cid
        if i + 1 < len(lst):
            c["next"] = lst[i + 1]["id"]
        where[cid] = (ser, c)
        touched.add(ser)

    # sources
    live = dict(url_state="live", url_checked=DAY)
    for sid, n in CID.items():
        s, c = where[sid]
        ch = False
        if sid.startswith(FQ):
            ch |= add_source(c, f"https://imcs.dvfu.ru/cats/problems?cid={n};lang=en;rows=100", "problemset", contains=["names"], judge="cats", **live)[1]
            ch |= add_source(c, f"https://imcs.dvfu.ru/cats/rank_table_content?cache=1;cid={n};clist={n};hide_ooc=1;hide_virtual=1;sid=", "scoreboard",
                             note="the organisers' judge", **live)[1]
        langs = ["en", "ru"] if (ARCHIVE / sid / "statements" / sid / f"{sid}-en.html").exists() else [None]
        for lang in langs:
            ch |= add_source(c, f"https://imcs.dvfu.ru/cats/static/problem_text-cid-{n}{'-pl-' + lang if lang else ''}.html?nosubmit=1", "problemset",
                             contains=["statement"], judge="cats", note="the whole set for printing" + (", in Russian" if lang == "ru" else ""), **live)[1]
        if ch:
            touched.add(s)
    for sid, (n, pdf) in BSU.items():
        s, c = where[sid]
        ch = add_source(c, f"https://acm.bsu.by/contests/{n}/problems/", "problemset", contains=["names"], note="the organisers' judge", **live)[1]
        ch |= add_source(c, f"https://acm.bsu.by/contests/{n}/standings/", "scoreboard", note="the organisers' judge", **live)[1]
        if pdf:
            ch |= add_source(c, f"https://acm.bsu.by/contests/{n}/statements/{pdf}.pdf", "problemset", contains=["statement"], note="in Russian", **live)[1]
        if ch:
            touched.add(s)

    # sets
    n_sets = 0
    for sid in [*FULL_DATA, *PARTIAL, *CID, *BSU]:
        repo = yaml.safe_load((ARCHIVE / sid / "status.yaml").read_text())["problems"]
        f = ROOT / "problemsets" / f"{sid}.yaml"
        doc = yaml.safe_load(f.read_text()) if f.exists() else {"id": sid, "contests": [{"contest": sid}]}
        cnt = len(repo)
        if not doc.get("problems"):
            ids = [pid(sid, r["label"], r["name"]) for r in repo]
            doc["count"] = cnt
            doc["contests"][0]["letters"] = {r["label"]: i for r, i in zip(repo, ids)}
            doc["problems"] = [{"id": i, "name": r["name"], "short_name": r["short_name"]} for r, i in zip(repo, ids)]
            doc.setdefault("provenance", []).append(f"problems, letters and count read off icpc-problem-archive/{sid}/status.yaml ({DAY})")
        assert doc["count"] == cnt, sid
        letters = next((m["letters"] for m in doc["contests"] if m.get("letters")), {})
        rowof = {p["id"]: p for p in doc["problems"]}
        norm = lambda t: re.sub(r"\W", "", t.lower())  # noqa: E731
        names = {norm(p["name"]): p for p in doc["problems"]}
        for r in repo:
            p = names.get(norm(r["name"])) or rowof.get(letters.get(r["label"]))
            assert p, (sid, r)
            p.setdefault("short_name", r["short_name"])
        doc["repo"] = f"icpc-problem-archive/{sid}"
        rank = {None: 0, "none": 0, "partial": 1, "full": 2}
        got = {"statement": level(sum(bool(r["statement"]) for r in repo), cnt), "solutions": level(sum(bool(r["solutions"]) for r in repo), cnt),
               "package": level(sum(r["package"] in ("complete", "verified") for r in repo), cnt),
               "data": "full" if sid in FULL_DATA else "partial" if any(r["data"] for r in repo) else "none"}
        for k in ("statement", "data", "solutions", "package"):
            if rank[got[k]] >= rank[doc.get(k)]:
                doc[k] = got[k]
        cs = doc.pop("counts", None) or {}
        cs = {k: v for k, v in cs.items() if doc[k] == "partial" and k != "data"}
        for k in ("statement", "solutions"):
            if doc[k] == "partial":
                cs[k] = sum(bool(r[k]) for r in repo)
        if cs:
            doc["counts"] = cs
        line = (f"solutions sorted from the jury archive in {doc['repo']}; its tests are only the hand-written ones, {PARTIAL[sid]}, the rest come from "
                f"the generators ({DAY})" if sid in PARTIAL else
                f"data and solutions sorted from the jury archive in {doc['repo']} ({DAY})" if sid in FULL_DATA else
                f"statements from the organisers' judge in {doc['repo']} ({DAY})")
        order = ["id", "name", "repo", "complete", "count", "statement", "data", "solutions", "package", "counts", "contests"]
        doc = {**{k: doc[k] for k in order if k in doc}, **{k: v for k, v in doc.items() if k not in order}}
        if line not in doc.setdefault("provenance", []):
            doc["provenance"].append(line)
        text = dump_set(doc)
        if not f.exists() or f.read_text() != text:
            f.write_text(text)
            n_sets += 1
        s, c = where[sid]
        if not c.get("problems"):
            c["problems"] = {"set": sid}
            touched.add(s)
    for s in sorted(touched):
        dump_series(s, series[s], TOOL)
    print("series changed:", ", ".join(sorted(touched)) or "none", "| sets changed:", n_sets)
    return 0


if __name__ == "__main__":
    sys.exit(main())
