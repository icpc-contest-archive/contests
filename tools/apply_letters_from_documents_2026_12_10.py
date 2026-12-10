#!/usr/bin/env python3
"""Letters the problem sets lacked, read from the organisers' documents (Fredrik 2026-12-10, "Sounds good. Go
ahead."). The per-problem files captured on 2026-12-10 are headed with their letter and title ("Problem F
“The dog task”", "Problem B Soldiers", ...); each repo's status.yaml already carries the same letters. A set
problem with no letter gets the letter of the repo problem of the same name. For acpc-2007 and -2008 the
Live Archive problem sources with no letter get the letter of the set problem whose Live Archive number they are.
tehran-2004's tc04.zip gets held_in (the repo holds data for all eight problems).
Idempotent. Usage: python3 tools/apply_letters_from_documents_2026_12_10.py"""
import re, sys
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
import merge_problemsets as mp  # noqa: E402
TOOL = "apply_letters_from_documents_2026_12_10.py"
REPOS = Path.home() / "mnt" / "icpc-problem-archive"
if not REPOS.exists():
    REPOS = Path.home() / "GitHub" / "icpc-problem-archive"
SETS = ["cerc-2001", "neerc-1998", "neerc-2001", "seerc-2001", "acpc-2007", "acpc-2008"]


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


sets = cat.load_sets()
n = {}
for sid in SETS:
    d = sets[sid]
    ent = next(e for e in d["contests"] if e["contest"] == sid)
    let = ent.setdefault("letters", {})
    have = set(let.values())
    repo = yaml.safe_load((REPOS / sid / "status.yaml").read_text())["problems"]
    byname = {norm(p["name"]): str(p["label"]) for p in repo}
    added = []
    for p in d["problems"]:
        if p["id"] in have:
            continue
        L = byname.get(norm(p["name"]))
        if L and L not in let and len(L) == 1:
            let[L] = p["id"]; added.append(f"{L} {p['name']}")
    if added:
        ent["letters"] = dict(sorted(let.items()))
        d.setdefault("provenance", []).append(
            "letters " + ", ".join(added) + " from the organisers' per-problem statements (headed with letter and title, "
            "read 2026-12-10), as the repo's status.yaml has them")
        (ROOT / "problemsets" / f"{sid}.yaml").write_text(mp.dump_set(d))
        n[sid] = len(added)

sets = cat.load_sets()
series = cat.load_series()
for sid in ("acpc-2007", "acpc-2008"):
    d = sets[sid]
    ent = next(e for e in d["contests"] if e["contest"] == sid)
    inv = {v: k for k, v in ent["letters"].items()}
    lanum = {}
    for p in d["problems"]:
        for j in p.get("judges") or []:
            if j.get("judge") == "livearchive":
                lanum[str(j.get("id"))] = inv.get(p["id"])
    for c in series["acpc"]["contests"]:
        if c["id"] != sid:
            continue
        for s in cat.sources(c):
            m = re.search(r"/external/\d+/(\d+)\.pdf$", s["url"])
            if "problem" in s["roles"] and not s.get("problem") and m and lanum.get(m.group(1)):
                s["problem"] = lanum[m.group(1)]
                n[sid + " sources"] = n.get(sid + " sources", 0) + 1
cat.dump_series("acpc", series["acpc"], TOOL)
# tehran-2004: the organisers' tc04.zip is held in the repo (data/<short_name>/ non-empty for all eight problems)
for c in series["tehran"]["contests"]:
    if c["id"] == "tehran-2004":
        s = cat.find_source(c, "https://icpc.ir/2004/problems/tc04.zip")
        if s and not s.get("held_in"):
            s["held_in"] = "icpc-problem-archive/tehran-2004"
            n["tehran-2004 held_in"] = 1
            cat.dump_series("tehran", series["tehran"], TOOL)
print(n)
