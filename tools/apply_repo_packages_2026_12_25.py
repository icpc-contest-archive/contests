#!/usr/bin/env python3
"""The catalogue catches up with the packages in the problem repos, 2026-12-25 (5,627 new packages in 532 repos).

Replaces tools/apply_repo_packages_2026_12_14.py, whose test for a made-up UUID (not in the Kattis export of
2026-11-01) no longer holds: the UUIDs of the 2026-12-15 export would have been overwritten.

Every package problems/<short_name>/ (problem.yaml plus data/) of a set's repo that status.yaml lists is matched to a
row of the set in the same list (problems, practice, unused): by short name, else by title among the rows without a
short name; it must pick out exactly one. Never by letter alone. Then, by the rulings of 2026-12-14 to 2026-12-16:
  - a UUID the catalogue has stays; a problem without one takes the package's, for a problem used in several sets
    that of the earliest contest, on every row of the problem;
  - a short name the catalogue has stays; a problem without one takes the folder's name if no other problem of the
    catalogue or of Kattis has it (the oldest first), else the next free number (fence, fence2, ...);
  - pairs in data/possible-same-problems-*.json (same folder name, and statements or tests that agree) wait for a
    ruling: a problem of such a pair gets no new short name or UUID;
  - packages listed as unused or practice problems that no row matches are added there, and a set with no
    problem list at all gets the list of its repo.
What the repos have to change to agree (folder names, UUIDs) is written to --repo-changes.
The Kattis export is read only for the names and UUIDs that are taken; it is never committed. A second run changes nothing.

    python3 tools/apply_repo_packages_2026_12_25.py <problem-archive dir> <kattis export.jsonl> [--write] [--date YYYY-MM-DD] [--repo-changes out.json]
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402

LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
NOTE = "short names and UUIDs read off the repo's packages (repo package scan {})"
SECTION = {"problems": "problems", "practice-problems": "practice", "unused-problems": "unused"}


def norm(s) -> str:
    s = unicodedata.normalize("NFKD", str(s or "")).casefold()
    return "".join(ch for ch in s if ch.isalnum())


def git(repo: Path, *a, stdin: bytes | None = None) -> bytes:
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, input=stdin).stdout


def packages(repo: Path) -> tuple[dict, dict]:
    """status.yaml and {folder: problem.yaml} of the packages, at HEAD."""
    folders, blobs = defaultdict(set), {}
    for line in git(repo, "ls-tree", "-r", "HEAD", "problems/", "status.yaml").decode().splitlines():
        meta, path = line.split("\t", 1)
        x = path.split("/")
        if path == "status.yaml" or (len(x) == 3 and x[2] == "problem.yaml"):
            blobs[path] = meta.split()[2]
        if len(x) >= 3:
            folders[x[1]].add(x[2])
    raw, pos, docs = git(repo, "cat-file", "--batch", stdin="".join(h + "\n" for h in blobs.values()).encode()), 0, {}
    for path in blobs:
        end = raw.index(b"\n", pos)
        n = int(raw[pos:end].split()[2])
        docs[path] = yaml.load(raw[end + 1:end + 1 + n].decode("utf-8", "replace"), Loader=LOADER) or {}
        pos = end + n + 2
    status = docs.pop("status.yaml", {})
    return status, {p.split("/")[1]: d for p, d in docs.items() if "data" in folders[p.split("/")[1]]}


def main() -> int:
    arch, export = Path(sys.argv[1]).expanduser(), sys.argv[2]
    write = "--write" in sys.argv
    note = NOTE.format(sys.argv[sys.argv.index("--date") + 1] if "--date" in sys.argv else "2026-12-25")
    kattis = [json.loads(x) for x in open(export, encoding="utf-8") if x.strip()]
    kattis_name = {k["problem_name"]: k["problem_uuid"].lower() for k in kattis}
    wait = {i for x in (q for f in sorted((ROOT / "data").glob("possible-same-problems-*.json")) for q in json.loads(f.read_text())["pairs"]) if not x.get("ruling") for i in x["ids"]}
    tally: Counter = Counter()
    held: list[str] = []
    docs = {f: yaml.load(f.read_text(), Loader=LOADER) for f in sorted((ROOT / "problemsets").glob("*.yaml"))}
    date: dict[str, str] = {}
    for f in (ROOT / "series").glob("*.yaml"):
        for c in yaml.load(f.read_text(), Loader=LOADER).get("contests") or []:
            date[c["id"]] = str(c.get("date") or "")
    for c in yaml.load((ROOT / "registry" / "non-mainline.yaml").read_text(), Loader=LOADER)["non_mainline_contests"]:
        date[c["id"]] = str(c.get("date") or "")

    def when(doc) -> tuple:
        d = min((date.get(e["contest"]) or "9999" for e in doc.get("contests") or []), default="9999")
        y = re.search(r"\d{4}", doc["id"])
        return (d[:4] if d != "9999" else y[0] if y else "9999", d, doc["id"])

    changed: set = set()
    claims: dict[str, list] = defaultdict(list)  # problem id -> [(when, section, repo, folder, uuid)]
    in_status: dict[str, set] = defaultdict(set)  # short name -> repos whose status.yaml uses it
    for f, doc in docs.items():
        rid = (doc.get("repo") or "/").split("/")[-1]
        repo = arch / rid
        if not rid or not (repo / ".git").exists():
            continue
        status, pk = packages(repo)
        kind = {}
        for k in SECTION:
            for e in status.get(k) or []:
                kind[e.get("short_name")] = (SECTION[k], e)
                in_status[e.get("short_name")].add(rid)
        if not pk:
            continue
        fresh = not doc.get("problems") and doc.get("complete") is False and doc.get("count") == len(status.get("problems") or [])
        for sn in sorted(pk):
            if sn not in kind:
                held.append(f"{doc['id']} {sn}: a package status.yaml does not list")
                continue
            sec, e = kind[sn]
            u = str(pk[sn].get("uuid") or "").strip().lower()
            u = u if UUID.match(u) else ""
            name = pk[sn].get("name")
            titles = {norm(e.get("name"))} | {norm(t) for t in (name.values() if isinstance(name, dict) else [name]) if t}
            pool = doc.get(sec) or []
            own = lambda r: {norm(r.get("name"))} | {norm(t) for t in r.get("other_names") or []}  # noqa: E731
            m = [r for r in pool if r.get("short_name") == sn] or [r for r in pool if u and r.get("uuid") == u]
            if m and not own(m[0]) & titles:
                held.append(f"{doc['id']} {sn}: matched by name or UUID, but titled {e.get('name')!r} there and {m[0].get('name')!r} here")
            if not m:
                m = [r for r in pool if not r.get("short_name") and own(r) & titles]
            if not m:  # the row already has the name the folder is to be renamed to
                m = [r for r in pool if own(r) & titles and r.get("short_name") not in pk]
            if not m and e.get("name") and (sec != "problems" or fresh):
                nid = "p-" + hashlib.sha1((u or f"{doc['id']}||{e['name']}").encode()).hexdigest()[:8]
                m = [{"id": nid, "name": e["name"]}]
                doc[sec] = pool + m
                if sec == "problems":
                    if e.get("label"):
                        doc["contests"][0].setdefault("letters", {})[str(e["label"])] = nid
                    doc.pop("complete", None)
                changed.add(f)
                tally[f"row added to {sec}"] += 1
            if len(m) != 1:
                held.append(f"{doc['id']} {sn} ({sec}, {e.get('name')!r}): {len(m)} rows match")
                continue
            claims[m[0]["id"]].append((when(doc), sec, rid, sn, u))
            tally["packages matched"] += 1
        if fresh and "letters" in doc["contests"][0]:
            doc["contests"][0]["letters"] = dict(sorted(doc["contests"][0]["letters"].items()))
            doc["problems"].sort(key=lambda r: list(doc["contests"][0]["letters"].values()).index(r["id"]))

    rows: dict[str, list] = defaultdict(list)
    for f, doc in docs.items():
        for sec in ("problems", "unused", "practice"):
            for r in doc.get(sec) or []:
                rows[r["id"]].append((f, r))
    short = {i: next((r["short_name"] for _f, r in rs if r.get("short_name")), None) for i, rs in rows.items()}
    uuid = {i: next((r["uuid"] for _f, r in rs if r.get("uuid")), None) for i, rs in rows.items()}
    owner = {s: i for i, s in short.items() if s}
    uuid_owner = {u: i for i, u in uuid.items() if u}
    numbered = []
    for i, cl in sorted(claims.items(), key=lambda x: min(x[1])):
        cl.sort()
        if i in wait and not (short[i] and uuid[i]):
            tally["problems waiting for a ruling (same problem?)"] += 1
            continue
        if not uuid[i]:
            u = next((c[4] for c in cl if c[4]), None)
            if u and uuid_owner.setdefault(u, i) != i:
                held.append(f"{i}: package UUID {u} belongs to {uuid_owner[u]}")
            elif u:
                uuid[i] = u
                tally["problems given a UUID"] += 1
        if not short[i]:
            want = cl[0][3]
            free = lambda s: s not in owner and (s not in kattis_name or kattis_name[s] == uuid[i])  # noqa: E731
            s, n = want, 1
            while not free(s) or (n > 1 and in_status.get(s)):
                n += 1
                s = f"{want}{n}"
            short[i], owner[s] = s, i
            tally["problems given a short name"] += 1
            if s != want:
                tally["  of them numbered, the folder's name was taken"] += 1
                numbered.append((i, want, s, cl[0][2], owner.get(want) or "Kattis"))
    for i, rs in rows.items():
        if i not in claims:
            continue
        for f, r in rs:
            for key, val in (("short_name", short[i]), ("uuid", uuid[i])):
                if val and not r.get(key):
                    r[key] = val
                    changed.add(f)
                    tally[f"rows given a {key}"] += 1
    fixes = []
    for i, cl in claims.items():
        for _w, _sec, rid, sn, u in cl:
            x = {"repo": rid, "folder": sn, "problem": i}
            if short[i] and short[i] != sn:
                x["rename_to"] = short[i]
                tally["repo change: folder to rename"] += 1
            if uuid[i] and u != uuid[i]:
                x["uuid"] = uuid[i]
                x["uuid_now"] = u
                tally["repo change: UUID"] += 1
            if len(x) > 3:
                fixes.append(x)
    tally["repo change: repos"] = len({x["repo"] for x in fixes})
    tally["sets changed"] = len(changed)
    for f in changed:
        prov = docs[f].setdefault("provenance", [])
        if note not in prov:
            prov.append(note)
        if write:
            f.write_text(dump_set(docs[f]))
    for key, n in tally.items():
        print(f"{n:5d}  {key}")
    print(f"{len(held)} held")
    for h in held:
        print("  ", h)
    if "--repo-changes" in sys.argv:
        out = {"changes": sorted(fixes, key=lambda x: (x["repo"], x["folder"])), "numbered": numbered}
        Path(sys.argv[sys.argv.index("--repo-changes") + 1]).write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
