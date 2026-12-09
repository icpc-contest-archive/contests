#!/usr/bin/env python3
"""Source descriptions whose `copy` is no longer in the archive (2026-12-10).

A description belongs to the copy it was read from (data/source-descriptions/README.md).
  - The copy moved (to the contest that cites it, 8-9 December): the archive holds the same file, byte for byte, at
    another path. `copy` is set to it.
  - The copy was a problem pack, moved to the problem archive on 3 December (../archive/reports/packs-removed-
    2026-12-02.json; ruling of 2026-12-02: problem packs stay out of the contest archive). The contest archive holds
    no copy, so the entry goes ("No copy: no entry"); the entries are kept in
    data/descriptions-of-removed-packs-2026-12-10.json.
The old file is found in the archive's history (the last commit that had it). Idempotent.

Usage: python3 tools/repoint_descriptions_2026_12_10.py [--write]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
from describe_apply import Lit, _Dumper  # noqa: E402


def k(u: str) -> str:
    u = re.sub(r"^https?://(web\.archive\.org/web/\d+[a-z_]*/)?", "", u or "", flags=re.I)
    u = re.sub(r"^https?://", "", u, flags=re.I).lower()
    h, _, r = u.partition("/")
    return re.sub(r":(80|443)$", "", h).removeprefix("www.") + "/" + r.rstrip("/")


def old_sha(path: str) -> str | None:
    git = ["git", "-C", str(ARCHIVE)]
    c = subprocess.run([*git, "log", "--format=%H", "-n", "1", "--", path], capture_output=True, text=True).stdout.split()
    for rev in ([c[0], c[0] + "^"] if c else []):
        r = subprocess.run([*git, "rev-parse", f"{rev}:{path}"], capture_output=True, text=True)
        if r.returncode == 0:
            return hashlib.sha256(subprocess.run([*git, "cat-file", "blob", r.stdout.strip()], capture_output=True).stdout).hexdigest()
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    caps = defaultdict(list)
    for c in json.loads((ARCHIVE / "index.json").read_text())["captures"]:
        caps[k(c["url"])].append(c)
    packs = {p["path"] for p in json.loads((ARCHIVE / "reports" / "packs-removed-2026-12-02.json").read_text())}
    moved, dropped, open_ = [], [], []
    for f in sorted((ROOT / "data" / "source-descriptions").glob("*/*.yaml")):
        doc = yaml.safe_load(f.read_text())
        keep, changed = [], False
        for e in doc.get("sources") or []:
            if not e.get("copy") or (ARCHIVE / e["copy"]).exists():
                keep.append(e)
                continue
            sha = old_sha(e["copy"])
            new = [c["path"] for c in caps.get(k(e["url"]), []) if sha and c.get("sha256") == sha]
            if new:
                moved.append({"contest": doc["contest"], "url": e["url"], "from": e["copy"], "to": new[0]})
                e["copy"] = new[0]
                keep.append(e)
                changed = True
            elif e["copy"] in packs:
                dropped.append({"contest": doc["contest"], **e})
                changed = True
            else:
                open_.append({"contest": doc["contest"], "url": e["url"], "copy": e["copy"]})
                keep.append(e)
        if changed and a.write:
            doc["sources"] = keep
            for e in keep:
                e["description"] = Lit(e["description"])
            f.write_text(f.read_text().split("\n", 1)[0] + "\n"
                         + yaml.dump(doc, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=10000))
    print(f"{len(moved)} repointed, {len(dropped)} dropped (problem packs), {len(open_)} left")
    for x in open_:
        print("  left:", x)
    if a.write and dropped:
        out = ROOT / "data" / "descriptions-of-removed-packs-2026-12-10.json"
        old = json.loads(out.read_text()) if out.exists() else []
        have = {(x["contest"], x["url"]) for x in old}
        out.write_text(json.dumps(old + [x for x in dropped if (x["contest"], x["url"]) not in have], indent=1,
                                  ensure_ascii=False, default=str) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
