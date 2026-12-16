#!/usr/bin/env python3
"""The catalogue catches up with the packages in the problem repos, 2026-12-14 (after the pull that brought
1,465 new Kattis packages into 137 repos).

For every set whose repo is icpc-problem-archive/<set id>, each package problems/<short_name>/ (problem.yaml
plus data/) listed under `problems:` or `unused-problems:` in the repo's status.yaml is matched to a catalogue
row of the set: by short name, else by UUID, else by title (the status.yaml or problem.yaml name against the row's name or other_names, compared
case- and punctuation-blind; it must pick out exactly one row). Never by letter alone. A matched row gets the
package's short name and UUID where it has none. A row whose UUID we made up (it is not in the Kattis export of 2026-11-01) takes the package's UUID (ruling of
2026-12-14); for Kattis UUIDs the packages were fixed instead. A row whose short name or a Kattis UUID differs
from the package's is left alone and listed for a ruling, and so is a UUID that the same problem (a reused one, same id) carries
differently in another set; so is a package no row matches. Practice problems are not catalogued.
An unused problem no row matches is added to the set's `unused:` list.
The repo is read at its newest commit (origin/master when the local branch is behind it), not the working tree.
A second run changes nothing.

    python3 tools/apply_repo_packages_2026_12_14.py <problem-archive dir> [--dry-run] [--report out.json]
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402

LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
NOTE = "short names and UUIDs read off the repo's packages (repo package scan 2026-12-14)"


def norm(s) -> str:
    s = unicodedata.normalize("NFKD", str(s or "")).casefold()
    return "".join(ch for ch in s if ch.isalnum())


def git(repo: Path, *a) -> str | None:
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def newest(repo: Path) -> str | None:
    head = (git(repo, "rev-parse", "HEAD") or "").strip()
    up = (git(repo, "rev-parse", "origin/master") or "").strip()
    if up and head and subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", up, head]).returncode != 0:
        return up
    return head or None


def main() -> int:
    arch = Path(sys.argv[1]).expanduser()
    dry = "--dry-run" in sys.argv
    rep = sys.argv[sys.argv.index("--report") + 1] if "--report" in sys.argv else None
    tally: Counter = Counter()
    kattis = (ROOT / "data" / "import" / "problem-uuids-2026-11-01.json").read_text()
    held: list[dict] = []
    seen: dict[str, set] = {}   # problem id -> UUIDs it carries in any set (a reused problem shares its id)
    for f in (ROOT / "problemsets").glob("*.yaml"):
        for r in (yaml.load(f.read_text(), Loader=LOADER).get("problems") or []):
            if r.get("uuid"):
                seen.setdefault(r["id"], set()).add(r["uuid"])
    for f in sorted((ROOT / "problemsets").glob("*.yaml")):
        doc = yaml.load(f.read_text(), Loader=LOADER)
        sid = doc["id"]
        repo = arch / sid
        if doc.get("repo") != f"icpc-problem-archive/{sid}" or not (repo / ".git").exists():
            continue
        rev = newest(repo)
        ls = git(repo, "ls-tree", "-r", "--name-only", rev, "problems/") if rev else None
        if not ls:
            continue
        parts: dict[str, set] = {}
        for p in ls.splitlines():
            x = p.split("/")
            if len(x) >= 3:
                parts.setdefault(x[1], set()).add(x[2])
        pk = {k for k, v in parts.items() if "problem.yaml" in v and "data" in v}
        if not pk:
            continue
        st = yaml.safe_load(git(repo, "show", f"{rev}:status.yaml") or "") or {}
        kind = {e.get("short_name"): (k, e) for k in ("problems", "practice-problems", "unused-problems") for e in st.get(k) or []}
        rows = doc.get("problems") or []
        unused = doc.get("unused") or []
        changed = False
        for sn in sorted(pk):
            k, e = kind.get(sn, (None, {}))
            if k == "practice-problems":
                tally["practice problem, not catalogued"] += 1
                continue
            py = yaml.load(git(repo, "show", f"{rev}:problems/{sn}/problem.yaml") or "", Loader=LOADER) or {}
            u = str(py.get("uuid") or "").strip().lower()
            u = u if UUID.match(u) else ""
            titles = {norm(t) for t in (e.get("name"), py.get("name")) if t and not isinstance(t, dict)}
            if isinstance(py.get("name"), dict):
                titles |= {norm(t) for t in py["name"].values()}
            pool = unused if k == "unused-problems" else rows
            m = [r for r in pool if r.get("short_name") == sn] or ([r for r in pool if u and r.get("uuid") == u])
            if not m:
                m = [r for r in pool if not r.get("short_name")
                     and ({norm(r.get("name"))} | {norm(t) for t in r.get("other_names") or []}) & titles]
            info = dict(set=sid, repo_kind=k or "not in status.yaml", short_name=sn, uuid=u, label=e.get("label"), name=e.get("name") or py.get("name"))
            if len(m) != 1:
                if k == "unused-problems" and not m and info["name"]:
                    nid = "p-" + hashlib.sha1((u or f"{sid}||{info['name']}").encode()).hexdigest()[:8]
                    row = {"id": nid, **({"uuid": u} if u else {}), "name": info["name"], "short_name": sn}
                    unused.append(row); doc["unused"] = unused; changed = True
                    tally["unused problem added"] += 1
                    continue
                held.append({**info, "why": "no catalogue row matches" if not m else f"{len(m)} rows match"})
                tally["held: no single match"] += 1
                continue
            r = m[0]
            if r.get("short_name") and r["short_name"] != sn:
                held.append({**info, "why": f"short name differs: catalogue {r['short_name']}", "row": r["id"]}); tally["held: short name differs"] += 1
                continue
            if u and r.get("uuid") and r["uuid"] != u and r["uuid"] not in kattis:
                # a UUID we made up (not in the Kattis export) gives way to the package's (ruling 2026-12-14)
                r["uuid"] = u; changed = True; tally["made-up UUID replaced"] += 1
                if not r.get("short_name"):
                    r["short_name"] = sn
                seen[r["id"]] = {u}
                continue
            if u and r.get("uuid") and r["uuid"] != u:
                held.append({**info, "why": f"UUID differs: catalogue {r['uuid']}", "row": r["id"], "catalogue_name": r.get("name")}); tally["held: UUID differs"] += 1
                if not r.get("short_name"):
                    r["short_name"] = sn; changed = True; tally["short name added"] += 1
                continue
            if not r.get("short_name"):
                r["short_name"] = sn; changed = True; tally["short name added"] += 1
            if u and not r.get("uuid"):
                if seen.get(r["id"], {u}) != {u}:
                    held.append({**info, "why": f"UUID differs from the one the same problem carries in another set: {sorted(seen[r['id']])}", "row": r["id"]})
                    tally["held: UUID differs in another set"] += 1
                else:
                    r["uuid"] = u; changed = True; tally["UUID added"] += 1
                    seen[r["id"]] = {u}   # a second package of the same problem later in this run must match it
        if changed:
            tally["sets changed"] += 1
            prov = doc.setdefault("provenance", [])
            if NOTE not in prov:
                prov.append(NOTE)
            if not dry:
                f.write_text(dump_set(doc))
    for key in sorted(tally):
        print(f"{tally[key]:5d}  {key}")
    if rep:
        Path(rep).write_text(json.dumps(held, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
