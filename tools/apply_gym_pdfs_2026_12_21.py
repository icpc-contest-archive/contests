#!/usr/bin/env python3
"""Statement PDFs attached to Codeforces gyms, downloaded by Fredrik on 2026-12-21, are in the problem repos.

kyrgyzstan-2026 gets its set (statements and editorials, English and Russian), south-russia-2026 its problems and
statement; moscow-2021's whole-set document replaces the gym's problem pages in its repo. A second run changes nothing.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_gym_pdfs_2026_12_21.py
"""
from __future__ import annotations

import sys

import yaml

from apply_ne_regionals_2026_12_21 import ARCHIVE, DAY, ROOT, pid
from catalogue import add_source, dump_series, load_series
from merge_problemsets import dump_set

TOOL = "apply_gym_pdfs_2026_12_21.py"
PDFS = {
    "kyrgyzstan-2026": [(106802, "40548/contest-64363-en.pdf", "problemset", None), (106802, "40547/contest-64363-ru.pdf", "problemset", "in Russian"),
                        (106802, "40550/tutorial-64363-en.pdf", "editorial", None), (106802, "40549/tutorial-64363-ru.pdf", "editorial", "in Russian")],
    "south-russia-2026": [(106825, "40780/qf-2026.pdf", "problemset", None)],
    "moscow-2021": [(104848, "23357/2021-2022-icpc-moscow-subregional-statements.pdf", "problemset", None)],
}
ORDER = ["id", "name", "aliases", "repo", "count", "complete", "letters", "statement", "data", "solutions", "package", "counts", "contests"]


def main() -> int:
    series = load_series()
    where = {c["id"]: (s, c) for s, d in series.items() for c in d["contests"]}
    touched, n = set(), 0
    for sid, pdfs in PDFS.items():
        s, c = where[sid]
        for gym, path, role, note in pdfs:
            kw = {"contains": ["statement"], "held_in": f"icpc-problem-archive/{sid}"} if role == "problemset" else {}
            if add_source(c, f"https://codeforces.com/gym/{gym}/attachments/download/{path}", role, judge="codeforces" if role == "problemset" else None,
                          note=note, url_state="live", url_checked=DAY, **kw)[1]:
                touched.add(s)
        f = ROOT / "problemsets" / f"{sid}.yaml"
        doc = yaml.safe_load(f.read_text()) if f.exists() else {"id": sid, "contests": [{"contest": sid}]}
        repo = yaml.safe_load((ARCHIVE / sid / "status.yaml").read_text())["problems"]
        if not doc.get("problems"):
            m = doc["contests"][0]
            assert m.pop("labels", None) in (None, [r["label"] for r in repo]), sid
            ids = [pid(sid, r["label"], r["name"]) for r in repo]
            m["letters"] = {r["label"]: i for r, i in zip(repo, ids)}
            gym = pdfs[0][0]
            doc["problems"] = [{"id": i, "name": r["name"], "short_name": r["short_name"], "judges": [
                {"judge": "codeforces", "url": f"https://codeforces.com/gym/{gym}/problem/{r['label']}", "id": f"{gym}/{r['label']}"}]}
                for r, i in zip(repo, ids)]
            doc["count"] = len(repo)
        line = f"the contest's statement document, attached to its Codeforces gym, is in icpc-problem-archive/{sid} ({DAY})"
        if line not in doc.get("provenance", []):
            doc.setdefault("provenance", []).append(line)
        doc.update(repo=f"icpc-problem-archive/{sid}", statement="full", **{k: doc.get(k, "none") for k in ("data", "solutions", "package")})
        text = dump_set({**{k: doc[k] for k in ORDER if k in doc}, **{k: v for k, v in doc.items() if k not in ORDER}})
        if not f.exists() or f.read_text() != text:
            f.write_text(text)
            n += 1
        if not c.get("problems"):
            c["problems"] = {"set": sid}
            touched.add(s)
    for s in sorted(touched):
        dump_series(s, series[s], TOOL)
    print("series changed:", ", ".join(sorted(touched)) or "none", "| sets changed:", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
