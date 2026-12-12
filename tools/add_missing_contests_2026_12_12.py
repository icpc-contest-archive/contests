#!/usr/bin/env python3
"""Contests the census remainder of 2026-12-12 found documents for (Fredrik 2026-12-12, "Agreed": contests of their
own; mainline where they advanced teams, the registry otherwise). Idempotent.

- kolkata-kanpur-preliminary-2018 exists already: its rules and selection criteria (PrelimRules.pdf) become a source.
- kanpur-online-2022 (mainline, to kanpur-2022): the Kanpur preliminary online contest of the 2022-23 season; its rules
  and selection criteria (Prelim_rules.pdf, linked as "Rules for Preliminary Online Contest (Selection Criteria)").
  The day is not known.
- tehran-first-round-2002 (mainline, to tehran-2002): the Tehran site's preliminary contest of 2002. Its problems page
  https://icpc.sharif.edu/2002/problems.html (8 problems, Substrings to Street Crossing; the final had 7) was filed as
  tehran-2002's set and moves here, with its eight statements A.doc to H.doc. Its set is held in the repo
  tehran-preliminary-2002 (statements, inputs and expected outputs). The day is not known.
- ukraine-stage-1-2025 (mainline, to ukraine-2025): "Першість України з програмування 2025 - 1 етап" (Ukrainian
  programming championship 2025, stage 1), 12 October 2025; its Algotester standings (contest 10014) were filed under
  ukraine-2025 and move here; the regulations cover both stages.
- Registry: ningbo-invitational-2009 (宁波理工杯全国邀请赛, Níngbō Lǐgōng Bēi quánguó yāoqǐngsài, Ningbo Institute of
  Technology Cup national invitational), its participation reply form (参赛回执, cānsài huízhí); and the Vietnam
  Northern, Central and Southern provincial contests of 2017 to 2026 as icpcvn.github.io lists them (scoreboards,
  problem sets, editorials; problems.zip archives have no repo and are not sources), non-mainline until a page shows
  that they qualified teams for the national contest.
Usage: python3 tools/add_missing_contests_2026_12_12.py"""
import json, pathlib, re, sys, uuid, hashlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402
TOOL = "add_missing_contests_2026_12_12.py"
ADDED = "(added 2026-12-12)"
series = cat.load_series()
byc = {c["id"]: c for d in series.values() for c in d["contests"]}
touched = set()
PREL = "https://icpc.sharif.edu/2002/problems.html"
ST10014 = "https://icpc2025.algotester.com/uk/Contest/ViewScoreboard/10014?showUnofficial=False"
REGS = "https://icpc.algotester.com/files/10100-icpc2025-regulations.pdf"

# 1. kolkata-kanpur-preliminary-2018
c = byc["kolkata-kanpur-preliminary-2018"]
u = "http://icpckolkata.in/PrelimRules.pdf"
if not cat.find_source(c, u):
    cat.add_source(c, u, "report", note="the rules of the preliminary online contest of 23 October 2018 and the selection "
                   "criteria for the onsite round, linked from http://icpckolkata.in/result-of-onsite-round/ " + ADDED + "; not read yet")
    touched.add("kolkata-kanpur-preliminary")

# 2. kanpur-online-2022
doc = series["kanpur-online"]
if "kanpur-online-2022" not in byc:
    prev = next(x for x in doc["contests"] if x["id"] == "kanpur-online-2019")
    doc["contests"].insert(doc["contests"].index(prev) + 1, {
        "id": "kanpur-online-2022", "season": 2023, "name": "Asia Kanpur Preliminary Online Contest 2022",
        "cms_ids": [], "parent": "kanpur-2022",
        "sources": [{"url": "https://kanpur.indiaicpc.in/Prelim_rules.pdf", "roles": ["report"],
                     "note": "the contest's rules and selection criteria, linked as \"Rules for Preliminary Online Contest "
                             "(Selection Criteria)\" from https://kanpurarchive2022.indiaicpc.in/?page_id=724 " + ADDED +
                             "; the address now serves the current Kanpur page; not read yet"}],
        "provenance": ["ran: the Kanpur 2022 site links the rules of its preliminary online contest (Fredrik 2026-12-12: "
                       "a preliminary round is a contest of its own); the day is not known"]})
    prev["next"] = "kanpur-online-2022"
    touched.add("kanpur-online")

# 3. tehran-first-round-2002 and its set
doc = series["tehran-first-round"]
t2002 = byc["tehran-2002"]
if "tehran-first-round-2002" not in byc:
    moved = cat.find_source(t2002, PREL)
    srcs = []
    if moved:
        t2002["sources"].remove(moved)
        moved["note"] = ((moved.get("note") or "") + "; " if moved.get("note") else "") + \
            "the preliminary contest's problems page (8 problems); filed under tehran-2002 until 2026-12-12"
        srcs.append(moved)
    for L in "ABCDEFGH":
        srcs.append({"url": f"https://icpc.sharif.edu/2002/problems/{L}.doc", "roles": ["problem"], "problem": L,
                     "contains": ["statement"],
                     "note": f"published on the contest's site, linked from {PREL} {ADDED}; not read yet"})
    doc["contests"].insert(0, {
        "id": "tehran-first-round-2002", "season": 2003, "name": "2002 Tehran Preliminary Contest",
        "cms_ids": [], "parent": "tehran-2002", "next": "tehran-first-round-2012", "sources": srcs,
        "provenance": ["ran: tehran-2002's final-contest problems page links \"Problems used in Tehran Preliminary Contest\" "
                       "(http://sina.sharif.edu/~acmicpc/acmicpc02/problems.html); the day is not known",
                       "problem set: the repo tehran-preliminary-2002 (statements, inputs, expected outputs)"],
        "problems": {"set": "tehran-first-round-2002"}})
    t2002.setdefault("provenance", []).append(
        f"source moved: {PREL} (problemset) is the Tehran preliminary contest's set and went to tehran-first-round-2002 (2026-12-12)")
    touched.update({"tehran-first-round", "tehran"})
ps = ROOT / "problemsets" / "tehran-first-round-2002.yaml"
if not ps.exists():
    import yaml
    st = yaml.safe_load(open(pathlib.Path.home() / "mnt/icpc-problem-archive/tehran-preliminary-2002/status.yaml"))
    rows, letters = [], {}
    for p in st["problems"]:
        u4 = str(uuid.uuid4()); pid = "p-" + hashlib.sha1(u4.encode()).hexdigest()[:8]
        rows.append({"id": pid, "uuid": u4, "name": p["name"], "short_name": p["short_name"]})
        letters[str(p["label"])] = pid
    ps.write_text(dump_set({"id": "tehran-first-round-2002", "repo": "icpc-problem-archive/tehran-preliminary-2002",
                            "count": len(rows), "statement": "full", "data": "full", "solutions": "none", "package": "none",
                            "contests": [{"contest": "tehran-first-round-2002", "letters": letters}], "problems": rows,
                            "provenance": ["titles, letters and holdings from the repo tehran-preliminary-2002 (status.yaml, "
                                           "README: statements X.doc, inputs X.IN, expected outputs X.cor); new UUIDs (2026-12-12)"]}))

# 4. ukraine-stage-1-2025, a series of its own
sf = ROOT / "series" / "ukraine-stage-1.yaml"
u25 = byc["ukraine-2025"]
if not sf.exists():
    moved = cat.find_source(u25, ST10014)
    srcs = []
    if moved:
        u25["sources"].remove(moved)
        moved["note"] = ((moved.get("note") or "") + "; " if moved.get("note") else "") + \
            "the standings of stage 1 (\"Першість України з програмування 2025 - 1 етап\"); filed under ukraine-2025 until 2026-12-12"
        srcs.append(moved)
    srcs.append({"url": REGS, "roles": ["report"], "note": "the regulations of both stages, linked from the contest's "
                 "Algotester pages (also a source of ukraine-2025) " + ADDED})
    doc = {"series": {"id": "ukraine-stage-1", "name": "ICPC Ukraine National Programming Contest, Stage 1",
                      "tier": "subregional", "region": "Europe", "naming": "season-start"},
           "contests": [{"id": "ukraine-stage-1-2025", "season": 2026,
                         "name": "2025 Ukrainian Programming Championship, Stage 1 (Першість України з програмування 2025 - 1 етап)",
                         "date": "2025-10-12", "cms_ids": [], "parent": "ukraine-2025", "sources": srcs,
                         "provenance": ["ran: its Algotester standings (contest 10014, 635 teams) and the regulations of "
                                        "both stages; date from the regulations (census remainder, 2026-12-12)"]}]}
    cat.dump_series("ukraine-stage-1", doc, TOOL)
    u25.setdefault("provenance", []).append(f"source moved: {ST10014} (standings) is stage 1's and went to ukraine-stage-1-2025 (2026-12-12)")
    touched.add("ukraine")
for sid in sorted(touched):
    cat.dump_series(sid, series[sid], TOOL)

# removed-sources, so enrich does not put the moved sources back
rp = ROOT / "data" / "removed-sources.json"
rs = json.loads(rp.read_text())
for cid, u in (("tehran-2002", PREL), ("ukraine-2025", ST10014)):
    rs.setdefault(cid, [])
    if u not in rs[cid]:
        rs[cid].append(u)
rp.write_text(json.dumps(rs, indent=1, ensure_ascii=False) + "\n")

# 5. registry
REG = ROOT / "registry" / "non-mainline.yaml"
t = REG.read_text()
add = []
def q(s): return "'" + s.replace("'", "''") + "'"
if "- id: ningbo-invitational-2009\n" not in t:
    add += ["- id: ningbo-invitational-2009",
            "  name: " + q("2009 Ningbo Institute of Technology Cup National Invitational (宁波理工杯全国邀请赛)"),
            "  cms_ids: []", "  sources:"]
    for ext in ("doc", "pdf"):
        add += [f"  - url: http://acmasia09.nit.net.cn/inter/cshz.{ext}", "    roles:", "    - report",
                "    note: " + q("the participation reply form (参赛回执, cānsài huízhí, participation reply form) of the invitational, "
                                 "linked from http://acmasia09.nit.net.cn/ (the Ningbo regional's site) " + ADDED + "; not read yet")]
    add.append("  reason: " + q("outside the advancement hierarchy: an invitational held beside the 2009 Ningbo regional "
                                "(Fredrik 2026-12-12)"))
VN = {"northern": "Northern", "central": "Central", "southern": "Southern"}
links = json.loads((ROOT / "data" / "vietnam-provincial-links-2026-12-12.json").read_text())
for key, files in sorted(links.items()):
    year, reg = key.split("/")
    cid = f"vietnam-{reg}-{year}"
    if f"- id: {cid}\n" in t:
        continue
    add += [f"- id: {cid}", "  name: " + q(f"{year} ICPC Vietnam {VN[reg]} Provincial Programming Contest"), "  cms_ids: []", "  sources:"]
    for f in files:
        u = f"https://icpcvn.github.io/{year}/{reg}/{f}"
        low = f.lower()
        if low.endswith(".zip"):
            continue
        role, extra = ("scoreboard", []) if low.startswith("scoreboard") else \
                      ("editorial", []) if low.startswith("editorial") else ("problemset", ["    contains:", "    - statement"])
        add += [f"  - url: {u}", "    roles:", f"    - {role}"] + extra + \
               ["    note: " + q("published on the Vietnam ICPC archive (icpcvn.github.io, formerly acmicpc-vietnam.github.io), "
                               "linked from https://icpcvn.github.io/ " + ADDED + "; not read yet")]
    add.append("  reason: " + q("not shown to advance teams: a provincial contest of the Vietnam ICPC, listed beside the national "
                                "and regional contests on icpcvn.github.io; non-mainline until a page shows that it qualified teams "
                                "for the national contest (Fredrik 2026-12-12)"))
if add:
    REG.write_text(t.rstrip("\n") + "\n" + "\n".join(add) + "\n")
print("done; registry lines", len(add))
