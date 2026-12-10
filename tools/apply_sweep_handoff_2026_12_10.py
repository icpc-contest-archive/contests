#!/usr/bin/env python3
"""The catalogue catches up with the problem repos after the Wayback sweep, 2026-12-10
(reports/catalogue-changes-wanted-2026-12-09.md in the ICPC contests project).

Statement wins: for each set below the problem list and labels are read off the repo's status.yaml, which
follows the organisers' document. A catalogue problem is kept (with its id, uuid and judge links) when its name
matches a repo problem, or else when it sits at the same label; repo problems with no catalogue problem get a new
id; catalogue problems the document does not have are dropped (named in the provenance line).
moscow-2021 loses the statement it never had. A second run changes nothing.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_sweep_handoff_2026_12_10.py [--dry-run]
"""
from __future__ import annotations
import difflib, hashlib, os, re, sys
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402
ARCHIVE = Path(os.environ.get("ICPC_PROBLEM_ARCHIVE", Path.home() / "GitHub" / "icpc-problem-archive"))
SYNC = {
    "mausa-2012": "the organisers' problem set (MidAtlantic2012.pdf) has B Component Testing and G A Terribly Grimm Problem; St. Ives is not in it (it was lettered P and is on Baekjoon as 4696, so it was probably the practice problem)",
    "kuala-lumpur-2008": "letters and names from the organisers' problem set (kual2008.pdf); A is ASCII Diamond",
    "beijing-2002": "letters from the organisers' Word document (problemset_ICPCBeijing.doc), which runs A Moving Object Recognition to H Mileage Bank",
    "mcpc-1996": "the organisers' statements number the problems 1 to 8 (\\probno in each TeX source on the judges' disk)",
    "kabul-2018": "problem list from the table of contents of the regional's problem set (A-J)",
    "south-africa-2015": "letters from the problem set (each problem is headed 'Problem X — <colour> Balloon')",
    "south-africa-2017": "letters from the problem set (each problem is headed 'Problem X — <colour> Balloon')",
    "south-africa-2019": "titles from the problem set; the names held before were the balloon colours of the headings",
    "shanghai-1999": "letters from the problem set (Shanghai.pdf), A Paint the Map to I Princess and Hero",
}
STAMP = "(sweep handoff 2026-12-10)"
norm = lambda t: re.sub(r"[^a-z0-9]", "", (t or "").lower())  # noqa: E731


def sync(sid: str, why: str) -> bool:
    f = ROOT / "problemsets" / f"{sid}.yaml"
    doc = yaml.safe_load(f.read_text())
    st = yaml.safe_load((ARCHIVE / sid / "status.yaml").read_text())
    repo = [(str(p["label"]), p["name"]) for p in st["problems"]]
    old = doc.get("problems") or []
    con = next(c for c in doc["contests"] if c["contest"] == sid)
    oldletters = {str(k): v for k, v in (con.get("letters") or {}).items()}
    byid = {p["id"]: p for p in old}
    byname = {}
    for p in old:
        for n in [p["name"], *(p.get("other_names") or [])]:
            byname.setdefault(norm(n), p)
    used, new, letters, renamed = set(), [], {}, []
    for lab, name in repo:
        p = byname.get(norm(name))
        if p is None or p["id"] in used:
            q = byid.get(oldletters.get(lab))
            p = q if q is not None and q["id"] not in used and not any(norm(q["name"]) == norm(n) for _, n in repo) else None
        if p is None:
            close = [q for q in old if q["id"] not in used and difflib.SequenceMatcher(None, norm(q["name"]), norm(name)).ratio() >= 0.85]
            p = close[0] if len(close) == 1 else None
        if p is None:
            p = {"id": "p-" + hashlib.sha1(f"{sid}|{lab}|{name}".encode()).hexdigest()[:8], "name": name}
        elif p["name"] != name:
            p = dict(p, name=name)
            if norm(byid[p["id"]]["name"]) != norm(name) and "Balloon" not in byid[p["id"]]["name"]:
                renamed.append(f'{byid[p["id"]]["name"]} -> {name}')
        used.add(p["id"]); new.append(p); letters[lab] = p["id"]
    dropped = [p["name"] for p in old if p["id"] not in used]
    if [p.get("name") for p in old] == [p["name"] for p in new] and oldletters == letters and doc.get("count") == len(repo):
        return False
    doc["problems"] = new
    doc["count"] = len(repo)
    doc.pop("letters", None) if doc.get("letters") == "unknown" else None
    con.pop("labels", None)
    con["letters"] = letters
    line = f"problem list and labels read off icpc-problem-archive/{sid}/status.yaml: {why}"
    if renamed:
        line += "; renamed: " + ", ".join(renamed)
    if dropped:
        line += "; dropped: " + ", ".join(dropped)
    doc.setdefault("provenance", []).append(f"{line} {STAMP}")
    if "--dry-run" not in sys.argv:
        f.write_text(dump_set(doc))
    print(sid, "count", len(repo), "renamed", renamed, "dropped", dropped)
    return True


def moscow_2021() -> None:
    f = ROOT / "problemsets" / "moscow-2021.yaml"
    doc = yaml.safe_load(f.read_text())
    if doc.get("repo") != "icpc-problem-archive/statement-only":
        return
    doc.pop("repo"); doc["statement"] = "none"
    for k in ("data", "solutions", "package"):
        doc.setdefault(k, "none")
    doc["provenance"] = [p for p in doc.get("provenance", []) if "statement-only/moscow-2021" not in p]
    doc["provenance"].append("the file held as statement-only/moscow-2021.pdf was the NERC 2021 set (same bytes as "
                             "icpc-problem-archive/nerc-2021/statements/nerc-2021.pdf) and was removed; no statement of "
                             f"the Moscow 2021 subregional is held {STAMP}")
    if "--dry-run" not in sys.argv:
        f.write_text(dump_set(doc))
    print("moscow-2021 statement removed")


if __name__ == "__main__":
    for sid, why in SYNC.items():
        sync(sid, why)
    moscow_2021()
