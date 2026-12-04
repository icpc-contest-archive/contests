#!/usr/bin/env python3
"""The catalogue after the import of the icpc/* North America repos into icpc-problem-archive (2026-12-04/05).

  - ncna-2023 and ncna-2024: the lists are completed from the booklets held in the repos (12 problems
    each); jigsawpuzzle moves from 2023 to 2024 and whichnumberkindisit2 leaves ncna-2024 (it was a
    Mid-Central problem), both on Fredrik's word and the contests' own Kattis sites
  - gny-2023: the eight problems it shares with east-na-2023 get that set's uuids
    (tools/unify_shared_problems.py then gives them one id)
  - ecna-2023 is merged into east-na-2023: the same twelve problems, catalogued twice
  - east-na-2026: ecna-2026, gny-2026 and nena-2026 join it (the four scoreboards are views of one
    scoreboard, east.na.icpc.global/scoreboard/2026/eastdiv); its fourteen problems are listed from
    the packages in icpc-problem-archive/east-na-2026
  - mcpc-2026 becomes central-na-2026 (Fredrik, 2026-12-04) and gets the Mid-Central Division 2:
    Division 1 was sat by the Mid-Central and the Rocky Mountain regional, Division 2 by the
    Mid-Central only (nacentral26.kattis.com, contests nacentral26d1 and nacentral26d2)
  - mcpc-2008: letters A (Parity) and D (The Bridges of San Mochti), from the booklet order
  - short names from the Kattis lookup of 2026-12-04 (data/kattis-lookup-2026-12-04.json) where a row had none
  - `repo:` and the four holdings for every set whose repo was filled, read off the repo's status.yaml

Needs the local clones under ~/GitHub/icpc-problem-archive (ARCHIVE below). Run once from the contests
repo root, then tools/unify_shared_problems.py, then validate.
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_na_import_2026_12_05.py"
ARCHIVE = Path(os.environ.get("PROBLEM_ARCHIVE", Path.home() / "GitHub" / "icpc-problem-archive"))
PS = ROOT / "problemsets"
TRASH = ROOT.parent / "_to_delete" / "problemsets-2026-12-05"
NOTE = f"(tools/{TOOL}, 2026-12-05)"


def norm(t):
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())


def load(sid):
    f = PS / f"{sid}.yaml"
    return yaml.safe_load(f.read_text()) if f.exists() else None


def save(doc):
    (PS / f"{doc['id']}.yaml").write_text(dump_set(doc))


def drop(sid):
    TRASH.mkdir(parents=True, exist_ok=True)
    shutil.move(str(PS / f"{sid}.yaml"), str(TRASH / f"{sid}.yaml"))


def prov(doc, line):
    p = doc.setdefault("provenance", [])
    if line not in p:
        p.append(line)


def status(repo):
    f = ARCHIVE / repo / "status.yaml"
    return yaml.safe_load(f.read_text()) if f.exists() else None


def pkg_uuid(repo, short):
    f = ARCHIVE / repo / "problems" / short / "problem.yaml"
    if not f.exists():
        return None
    m = re.search(r"^uuid:[ \t]*[\"']?([0-9a-fA-F-]{36})", f.read_text(errors="replace"), re.M)
    return m.group(1).lower() if m else None


def pid(uuid):
    return "p-" + hashlib.sha1(uuid.lower().encode()).hexdigest()[:8]


def rows_by_uuid(*sids):
    out = {}
    for s in sids:
        d = load(s)
        for p in (d or {}).get("problems") or []:
            if p.get("uuid"):
                out.setdefault(p["uuid"].lower(), p)
    return out


relink: dict[str, str] = {}


def fill_from_repo(sid, repo, donors=(), contests=None, section="problems"):
    """Make the set's list the repo's list: rows by uuid (existing, a donor set's, or new), letters from the labels."""
    doc = load(sid)
    st = status(repo)
    have = {p["uuid"].lower(): p for p in doc.get("problems") or [] if p.get("uuid")}
    donor = rows_by_uuid(*donors)
    rows, letters = [], {}
    for e in st[section]:
        u = pkg_uuid(repo, e["short_name"])
        if not u:
            raise SystemExit(f"{repo}: {e['short_name']} has no uuid")
        row = have.get(u) or ({k: v for k, v in donor[u].items()} if u in donor else {"id": pid(u), "uuid": u, "name": e["name"]})
        rows.append(row)
        letters[str(e["label"])] = row["id"]
    return doc, rows, letters


def main() -> int:
    series = load_series()
    where = {c["id"]: (sid, c) for sid, d in series.items() for c in d["contests"]}

    # ---- ncna-2023, ncna-2024
    if load("ncna-2023") and len(load("ncna-2023")["problems"]) < 12:
        for y, donors in ((2023, ["rmc-2023", "ncna-2023", "ncna-2024"]), (2024, ["mcpc-2024", "rmc-2024", "ncna-2023", "ncna-2024"])):
            sid = f"ncna-{y}"
            doc, rows, letters = fill_from_repo(sid, sid, donors)
            gone = [p["name"] for p in doc["problems"] if p["id"] not in {r["id"] for r in rows}]
            doc["problems"] = rows
            doc["contests"][0]["letters"] = letters
            doc["contests"][0].pop("labels", None)
            doc["count"] = len(rows)
            doc.pop("complete", None)
            prov(doc, f"list and letters from the booklet in icpc-problem-archive/{sid} ({len(rows)} problems)"
                      + (f"; left this set: {', '.join(gone)}" if gone else "") + f" {NOTE}")
            save(doc)
            print(f"{sid}: {len(rows)} problems; left: {gone}")

    # ---- gny-2023: uuids of the problems shared with east-na-2023
    g, e = load("gny-2023"), load("east-na-2023")
    by_name = {norm(p["name"]): p for p in e["problems"]}
    n = 0
    for p in g["problems"]:
        q = by_name.get(norm(p["name"]))
        if q and not p.get("uuid"):
            p["uuid"] = q["uuid"]
            n += 1
    if n:
        prov(g, f"uuids of the {n} problems shared with east-na-2023, matched by title {NOTE}")
        save(g)
    print(f"gny-2023: {n} uuids")

    # ---- ecna-2023 into east-na-2023
    old = load("ecna-2023")
    if old:
        e = load("east-na-2023")
        keep = {norm(p["name"]): p for p in e["problems"]}
        idmap = {}
        for p in old["problems"]:
            k = keep[norm(p["name"])]
            idmap[p["id"]] = k["id"]
            k["aliases"] = sorted(set(k.get("aliases") or []) | {p["id"]} | set(p.get("aliases") or []))
            seen = {(j["judge"], j["url"]) for j in k.get("judges") or []}
            for j in p.get("judges") or []:
                if (j["judge"], j["url"]) not in seen:
                    k.setdefault("judges", []).append(j)
        for c in old["contests"]:
            c2 = {"contest": c["contest"]}
            if c.get("letters"):
                c2["letters"] = {L: idmap[i] for L, i in c["letters"].items()}
            e["contests"].append(c2)
            relink[c["contest"]] = "east-na-2023"
        e["contests"].sort(key=lambda c: c["contest"])
        e["aliases"] = sorted(set(e.get("aliases") or []) | {"ecna-2023"})
        for line in old.get("provenance") or []:
            prov(e, line)
        prov(e, f"ecna-2023 merged in: the same twelve problems, catalogued twice (Fredrik, 2026-12-04) {NOTE}")
        save(e)
        drop("ecna-2023")
        print("east-na-2023: ecna-2023 merged in")

    # ---- east-na-2026
    e = load("east-na-2026")
    if not e.get("problems"):
        _doc, rows, letters = fill_from_repo("east-na-2026", "east-na-2026")
        e["problems"] = rows
        entries = [{"contest": "east-na-2026", "letters": dict(letters)}]
        for m in ("ecna-2026", "gny-2026", "nena-2026"):
            d = load(m)
            if d.get("problems") or d["count"] != len(rows):
                raise SystemExit(f"{m}: not an empty set of {len(rows)}")
            entries.append({"contest": m, "letters": dict(letters)})
            relink[m] = "east-na-2026"
            for line in d.get("provenance") or []:
                prov(e, f"{m}: {line}")
            drop(m)
        e["contests"] = sorted(entries, key=lambda c: c["contest"])
        e["aliases"] = ["ecna-2026", "gny-2026", "nena-2026"]
        prov(e, "ecna-2026, gny-2026 and nena-2026 sat this set: their scoreboards are views of the one at "
                f"east.na.icpc.global/scoreboard/2026/eastdiv; names, uuids and letters from the packages and booklet in icpc-problem-archive/east-na-2026 {NOTE}")
        save(e)
        print("east-na-2026: 14 problems, 4 contests")

    # ---- mcpc-2026 -> central-na-2026, with the Mid-Central Division 2
    m = load("mcpc-2026")
    if m:
        d1 = dict(m["contests"][0]["letters"])
        by_u = {p["uuid"].lower(): p for p in m["problems"]}
        st = status("central-na-2026")
        d2 = {}
        for e2 in st["problems"]:
            lab = str(e2["label"])
            if "/" not in lab:
                continue
            a, b = lab.split("/")
            u = pkg_uuid("central-na-2026", e2["short_name"])
            row = by_u.get(u)
            if not row:
                row = {"id": pid(u), "uuid": u, "name": e2["name"], "short_name": e2["short_name"],
                       "judges": [{"judge": "kattis", "url": f"https://nacentral26.kattis.com/contests/nacentral26d2/problems/{e2['short_name']}", "id": e2["short_name"]}]}
                m["problems"].append(row)
                by_u[u] = row
            if a not in ("–", "-") and d1.get(a) != row["id"]:
                raise SystemExit(f"central-na-2026: Division 1 letter {a} disagrees for {e2['short_name']}")
            if b not in ("–", "-"):
                d2[b] = row["id"]
        if len(d2) != 13:
            raise SystemExit(f"central-na-2026: {len(d2)} Division 2 letters")
        m["id"] = "central-na-2026"
        m["name"] = "North America Central Division 2026"
        m["aliases"] = ["mcpc-2026"]
        m["count"] = len(m["problems"])
        m["contests"] = [{"contest": "mcpc-2026", "divisions": {"Division 1": d1, "Division 2": dict(sorted(d2.items()))}},
                         {"contest": "rmc-2026", "letters": d1}]
        prov(m, "renamed from mcpc-2026 (Fredrik, 2026-12-04); Division 2, sat by the Mid-Central regional only, added from "
                f"nacentral26.kattis.com/contests/nacentral26d2 and the packages in icpc-problem-archive/central-na-2026 {NOTE}")
        save(m)
        drop("mcpc-2026")
        relink["mcpc-2026"] = relink["rmc-2026"] = "central-na-2026"
        print(f"central-na-2026: {m['count']} problems")

    # ---- mcpc-2008 letters
    d = load("mcpc-2008")
    L = d["contests"][0].setdefault("letters", {})
    by = {norm(p["name"]): p["id"] for p in d["problems"]}
    add = {k: v for k, v in (("A", by["parity"]), ("D", by["thebridgesofsanmochti"])) if k not in L}
    if add:
        L.update(add)
        d["contests"][0]["letters"] = dict(sorted(L.items()))
        prov(d, f"letters A and D from the order of the booklet in icpc/mcna (archive/2008) {NOTE}")
        save(d)
        print("mcpc-2008: letters", sorted(add))

    # ---- series: contests point at their set
    touched = set()
    for cid, sid in relink.items():
        ssid, c = where[cid]
        if (c.get("problems") or {}).get("set") != sid:
            c.setdefault("problems", {})["set"] = sid
            touched.add(ssid)
    for ssid in sorted(touched):
        dump_series(ssid, series[ssid], TOOL)
    print("series files rewritten:", sorted(touched))

    # ---- Kattis short names from the lookup of 2026-12-04
    import json
    kn = {r["uuid"]: r["problem_name"] for r in json.loads((ROOT / "data" / "kattis-lookup-2026-12-04.json").read_text())["rows"]}
    ns = 0
    for f in sorted(PS.glob("*.yaml")):
        doc = yaml.safe_load(f.read_text())
        ch = False
        for p in doc.get("problems") or []:
            name = kn.get((p.get("uuid") or "").lower())
            if name and not p.get("short_name") and not name.startswith("oldkattis."):
                p["short_name"] = name
                ch = True
                ns += 1
        if ch:
            f.write_text(dump_set(doc))
    print(f"{ns} short names from the Kattis lookup")

    # ---- repo and holdings
    n = 0
    for f in sorted(PS.glob("*.yaml")):
        doc = yaml.safe_load(f.read_text())
        repo = doc["id"]
        st = status(repo)
        if not st or not (ARCHIVE / repo / "problems").is_dir() and not (ARCHIVE / repo / "data").is_dir():
            continue
        if repo not in REPOS:
            continue
        cnt = doc.get("count")
        probs = st.get("problems") or []
        k = {"statement": sum(1 for e in probs if e.get("statement")), "data": sum(1 for e in probs if e.get("data")),
             "solutions": sum(1 for e in probs if e.get("solutions")),
             "package": sum(1 for e in probs if e.get("package") in ("complete", "verified"))}
        new = {"repo": f"icpc-problem-archive/{repo}"}
        counts = {}
        for kind, v in k.items():
            new[kind] = "full" if cnt and v >= cnt else ("none" if v == 0 else "partial")
            if new[kind] == "partial":
                counts[kind] = v
        before = {x: doc.get(x) for x in (*new, "counts")}
        doc.update(new)
        if counts:
            doc["counts"] = counts
        else:
            doc.pop("counts", None)
        for p in doc.get("problems") or []:
            p.pop("have", None)
        if before != {x: doc.get(x) for x in (*new, "counts")}:
            prov(doc, f"repo and holdings read off icpc-problem-archive/{repo}/status.yaml {NOTE}")
            f.write_text(dump_set(doc))
            n += 1
    print(f"repo and holdings set on {n} sets")
    return 0


REPOS = set("""mcpc-1993 mcpc-1994 mcpc-1995 mcpc-1996 mcpc-1997 mcpc-1998 mcpc-1999 mcpc-2000 mcpc-2001 mcpc-2002 mcpc-2003
mcpc-2004 mcpc-2005 mcpc-2006 mcpc-2007 mcpc-2008 mcpc-2009 mcpc-2010 mcpc-2011 mcpc-2012 mcpc-2013 mcpc-2014 mcpc-2015
mcpc-2016 mcpc-2017 mcpc-2018 mcpc-2024 mcpc-2025 central-na-2026 rmc-2018 rmc-2019 rmc-2020 rmc-2021 rmc-2022 rmc-2023
rmc-2024 rmc-2025 ncna-2023 ncna-2024 ncna-2025 ncna-2026 ecna-2018 ecna-2019 ecna-2020 ecna-2021 ecna-2022 nena-2022
east-na-2023 gny-2023 east-na-2024 east-na-ecna-2025 east-na-2026""".split())

if __name__ == "__main__":
    sys.exit(main())
