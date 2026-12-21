#!/usr/bin/env python3
"""Northern Eurasia regionals, second round, 2026-12-21 (after apply_ne_regionals_2026_12_21.py).

- central-russia-2012 gets the data and solutions of the organisers' jury archive; central-russia-2009 its statements.
- urals-qualification-2020, 2021 (editorial only), 2024 and 2025, east-siberia-qualification-2017 and 2018 get sets;
  east-siberia-qualification-2018 leaves the triage registry.
- shared sets: the Ural qualifications of 2022 and 2023, azerbaijan-2024 and azerbaijan-qualification-2025 used the
  Northwestern Russia qualification's set of the same day (the Russian texts are the same); the two Azerbaijani set
  files are replaced (aliases keep their ids).
A second run changes nothing. The replaced files are moved to --trash DIR when it is given.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_ne_regionals_2_2026_12_21.py [--trash DIR]
"""
from __future__ import annotations

import re
import shutil
import sys

import yaml

from apply_ne_regionals_2026_12_21 import ARCHIVE, BSU, CID, DAY, ROOT, pid
from catalogue import add_source, dump_series, find_source, load_series
from merge_problemsets import dump_set

TOOL = "apply_ne_regionals_2_2026_12_21.py"
UQ, EQ, NQ = "urals-qualification-", "east-siberia-qualification-", "north-russia-qualification-"
OWN = ["central-russia-2009", UQ + "2020", UQ + "2021", UQ + "2024", UQ + "2025", EQ + "2017", EQ + "2018"]
SHARED = {UQ + "2022": NQ + "2022", UQ + "2023": NQ + "2023", "azerbaijan-2024": NQ + "2024", "azerbaijan-qualification-2025": NQ + "2025"}
ORDER = ["id", "name", "aliases", "repo", "complete", "count", "statement", "data", "solutions", "package", "counts", "contests"]


def main() -> int:
    trash = sys.argv[sys.argv.index("--trash") + 1] if "--trash" in sys.argv else None
    series = load_series()
    where = {c["id"]: (s, c) for s, d in series.items() for c in d["contests"]}
    touched: set[str] = set()
    n = 0

    def save(doc: dict) -> int:
        f = ROOT / "problemsets" / f"{doc['id']}.yaml"
        text = dump_set({**{k: doc[k] for k in ORDER if k in doc}, **{k: v for k, v in doc.items() if k not in ORDER}})
        if f.exists() and f.read_text() == text:
            return 0
        f.write_text(text)
        return 1

    def load(sid: str) -> dict | None:
        f = ROOT / "problemsets" / f"{sid}.yaml"
        return yaml.safe_load(f.read_text()) if f.exists() else None

    # the 2018 East Siberian qualification leaves the triage registry
    tf = ROOT / "registry" / "cms-triage.yaml"
    rows = re.split(r"(?m)(?=^- cms_id: \d+$)", tf.read_text())
    keep = [b for b in rows if not b.startswith("- cms_id: 3685\n")]
    if len(keep) != len(rows):
        tf.write_text("".join(keep))
    if EQ + "2018" not in where:
        lst = series["east-siberia-qualification"]["contests"]
        c = {"id": EQ + "2018", "season": 2019, "name": "The 2018 East Siberian Qualification", "date": "2018-09-22", "cms_ids": [3685],
             "parent": "east-siberia-2018", "sources": [],
             "provenance": ["name, date and the contest it advances to from the ICPC CMS record 3685; the statements give the same day",
                            f"in the triage registry as a preliminary until {DAY} (rulings: a round is a contest, and it enters the "
                            "catalogue when we hold something of it)"]}
        lst.append(c)
        lst.sort(key=lambda x: x["id"])
        i = lst.index(c)
        lst[i - 1]["next"] = c["id"]
        c["next"] = lst[i + 1]["id"]
        where[c["id"]] = ("east-siberia-qualification", c)
        touched.add("east-siberia-qualification")

    # sources
    def src(cid: str, url: str, role: str, **kw) -> None:
        s, c = where[cid]
        if add_source(c, url, role, **kw)[1]:
            touched.add(s)

    live = dict(url_state="live", url_checked=DAY)
    for y in range(2020, 2026):
        cid, b = f"{UQ}{y}", f"https://sp.urfu.ru/qf/{y}/qual/"
        if y != 2021:  # that address serves the statements of 2020
            src(cid, b + "statements.pdf", "problemset", contains=["statement"], **live)
        src(cid, b + ("editorial.pdf" if y < 2023 else "tutorial.pdf"), "editorial", **live)
        s, c = where[cid]
        for u in ("statements.pdf", "tutorial.pdf"):
            x = find_source(c, b + u)
            if x and x.get("url_state") == "dead":  # answered 200 with the document on 2026-12-21
                x.update(live)
                touched.add(s)
    dead = dict(url_state="dead", url_checked=DAY)
    src("central-russia-2009", "http://rgata.ru/arch/2009_internet_tasks.pdf", "problemset", contains=["statement"], as_of="20130502073749", **dead)
    src("central-russia-2012", "http://rgata.ru/arch/acm_2012_rybinsk_tasks_and_tests.zip", "problemset", contains=["data", "solutions"],
        as_of="20130502081056", **dead)
    ik = "http://ikit.sfu-kras.ru/files/ikit/"
    src(EQ + "2017", ik + "Qual_Qf_Esib_2017_problems.pdf", "problemset", contains=["statement"], as_of="20171013120455", **dead)
    src(EQ + "2018", ik + "qual_qf_esib_2018_problems.pdf", "problemset", contains=["statement"], as_of="20181123162626", **dead)

    # sets of their own
    for sid in OWN:
        repo = yaml.safe_load((ARCHIVE / sid / "status.yaml").read_text())["problems"]
        doc = load(sid) or {"id": sid, "contests": [{"contest": sid}]}
        if not doc.get("problems"):
            ids = [pid(sid, r["label"], r["name"]) for r in repo]
            m = doc["contests"][0]
            assert m.pop("labels", None) in (None, [r["label"] for r in repo]), sid
            m["letters"] = {r["label"]: i for r, i in zip(repo, ids)}
            has = "none" if sid == UQ + "2021" else "full"
            doc.update(repo=f"icpc-problem-archive/{sid}", count=len(repo), statement=has, data="none", solutions="none", package="none",
                       problems=[{"id": i, "name": r["name"], "short_name": r["short_name"]} for r, i in zip(repo, ids)])
            doc.setdefault("provenance", []).append(
                f"problems, letters and count read off icpc-problem-archive/{sid}/status.yaml, from the organisers' "
                + ("editorial (the statements are not published)" if has == "none" else "statements") + f" ({DAY})")
        n += save(doc)
        s, c = where[sid]
        if not c.get("problems"):
            c["problems"] = {"set": sid}
            touched.add(s)

    doc = load("central-russia-2012")
    if doc["data"] != "full":
        repo = {r["name"]: r for r in yaml.safe_load((ARCHIVE / doc["id"] / "status.yaml").read_text())["problems"]}
        assert all(r["data"] and r["solutions"] for r in repo.values())
        doc["data"] = doc["solutions"] = "full"
        doc["provenance"].append("data (566 tests with answers) and solutions from the organisers' acm_2012_rybinsk_tasks_and_tests.zip, "
                                 f"in icpc-problem-archive/central-russia-2012 ({DAY})")
        n += save(doc)

    # where the documents are: held_in, as for the other jury archives and statements
    for sid, c in [(k, where[k][1]) for k in [*OWN, *SHARED, "central-russia-2012", *CID, *BSU]]:
        repo = f"icpc-problem-archive/{SHARED.get(sid, sid)}"
        for x in c["sources"]:
            u = x["url"]
            if "problemset" not in x["roles"]:  # held_in is for problem material; editorials do not take it
                if "sp.urfu.ru/qf/" in u and x.pop("held_in", None):
                    touched.add(where[sid][0])
                continue
            if "held_in" not in x and (("sp.urfu.ru/qf/" in u and re.search(r"/qual/statements\.pdf$", u))
                                       or "/arch/2009_internet_tasks" in u or "2012_rybinsk_tasks_and_tests" in u or "ual_qf_esib_201" in u.lower()
                                       or "/static/problem_text-cid-" in u or ("acm.bsu.by" in u and "/statements/" in u)):
                x["held_in"] = repo
                touched.add(where[sid][0])

    # shared sets
    for cid, sid in SHARED.items():
        doc = load(sid)
        lets = next(m["letters"] for m in doc["contests"] if m["contest"] == sid)
        old = load(cid) if cid != sid else None
        if not any(m["contest"] == cid for m in doc["contests"]):
            order = list(lets.values())
            if cid == UQ + "2023":  # without Поп-ит
                order = [i for i in order if next(p for p in doc["problems"] if p["id"] == i)["name"] != "Поп-ит"]
                assert len(order) == 11
            doc["contests"].append({"contest": cid, "letters": {chr(65 + i): p for i, p in enumerate(order)}})
            why = f"{cid} used this set: same day, and the problem texts of the two Russian statements are the same ({DAY})"
            if old:
                ol = old["contests"][0]["letters"]
                names = {p["id"]: p["name"].lower() for p in old["problems"]}
                rows_ = {p["id"]: p for p in doc["problems"]}
                extra = {k for p in old["problems"] for k in p} - {"id", "name", "short_name", "judges"}
                assert not extra and not any(p.get("judges") for p in old["problems"]), (cid, extra)
                for lab, i in ol.items():
                    assert re.sub(r"\W", "", names[i]) == re.sub(r"\W", "", rows_[lets[lab]]["name"].lower()), (cid, lab)
                    rows_[lets[lab]].setdefault("aliases", []).append(i)
                doc.setdefault("aliases", []).append(cid)
                why += "; its own set is merged into this one"
            doc["provenance"].append(why)
            n += save(doc)
        if old:
            f = ROOT / "problemsets" / f"{cid}.yaml"
            shutil.move(f, trash) if trash else f.unlink()
        s, c = where[cid]
        if (c.get("problems") or {}).get("set") != sid:
            c["problems"] = {**(c.get("problems") or {}), "set": sid}
            c.setdefault("provenance", []).append(f"problem set: the Northwestern Russia qualification's of the same day ({DAY})")
            touched.add(s)

    for s in sorted(touched):
        dump_series(s, series[s], TOOL)
    print("series changed:", ", ".join(sorted(touched)) or "none", "| sets changed:", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
