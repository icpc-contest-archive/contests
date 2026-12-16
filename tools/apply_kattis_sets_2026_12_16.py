#!/usr/bin/env python3
"""The Kattis sets and five statement-only sets get repos (rulings of 2026-12-16).

data/kattis-sets-2026-12-16.json holds the repos, the letters read off the KTH Challenge problem sets
(challenge.csc.kth.se) and Bergen Open 2021's Kattis page, the problems the catalogue lacked, and short names
for the five sets. kth-2012, kth-2013 and kth-2015 are whole on Kattis: Spam Filter and Forest Highway are listed
there under the Czech-Polish-Slovak Programming Camps they were first used in, Three Digits under "KTH Challenge".

Run from the contests repo root. A second run changes nothing.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import load_sets  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

PROV = {
    "kth-2012": "Spam Filter and Three Digits added from the problem set https://challenge.csc.kth.se/2012/problems.pdf (Wayback 20171025022148); "
                "both are on Kattis with the same statement (spam, threedigits), so all 8 are held there (2026-12-16)",
    "kth-2013": "Forest Highway added from the problem set https://challenge.csc.kth.se/2013/problems.pdf; the organisers' "
                "package (challenge-2013.tar.bz2) and Kattis (forest) give the Czech-Polish-Slovak Programming Camp 2009 "
                "as its source, so all 9 are held (2026-12-16)",
    "kth-2015": "all 9 problems are on Kattis and in the organisers' packages (2026-12-16)",
    "bergen-2021": "problems and letters from https://bergen-open21.kattis.com/contests/bergen-open21/problems (2026-12-16)",
}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).lower()
    return re.sub(r"[^\w]", "", "".join(c for c in s if not unicodedata.combining(c)))


def main() -> int:
    data = json.loads((ROOT / "data" / "kattis-sets-2026-12-16.json").read_text(encoding="utf-8"))
    sets, n = load_sets(), 0
    for sid in data["repos"]:
        doc = sets[sid]
        before = dump_set(doc)
        doc["repo"] = f"icpc-problem-archive/{sid}"
        for p in data["problems"].get(sid, []):
            rows = doc.setdefault("problems", [])
            pid = "p-" + hashlib.sha1(p["uuid"].encode()).hexdigest()[:8]
            if not any(r["id"] == pid for r in rows):
                rows.append({"id": pid, **p})
        for p in doc.get("problems") or []:
            if p["id"] in data["short_names"]:
                p["short_name"] = data["short_names"][p["id"]]
            if p.get("uuid") and p.get("short_name") and data["kattis_sets"].count(sid):
                js = p.setdefault("judges", [])
                if not any(j["judge"] == "kattis" for j in js):
                    js.insert(0, {"judge": "kattis", "url": f"https://open.kattis.com/problems/{p['short_name']}", "id": p["short_name"]})
        letters = data["letters"].get(sid)
        if letters:
            ids = {norm(p["name"]): p["id"] for p in doc["problems"]}
            doc.pop("letters", None)
            doc["contests"][0]["letters"] = {k: ids[norm(v.replace("ﬁ", "fi").replace("ﬂ", "fl"))] for k, v in letters.items()}
            assert len(doc["contests"]) == 1 and len(letters) == doc["count"] == len(doc["problems"]), sid
            if sid.startswith("kth-"):
                line = f"letters read from the problem set on https://challenge.csc.kth.se/{sid[4:]}/ (2026-12-16)"
                if line not in doc["provenance"]:
                    doc["provenance"].append(line)
        divisions = data["divisions"].get(sid)
        if divisions:
            ids = {p["short_name"]: p["id"] for p in doc["problems"]}
            doc.pop("letters", None)
            doc["contests"][0]["divisions"] = {d: {k: ids[v] for k, v in m.items()} for d, m in divisions.items()}
            y = sid[-2:]
            line = (f"letters read from https://acpc{y}d1.kattis.com/contests/acpc{y}d1/problems and "
                    f"https://acpc{y}d2.kattis.com/contests/acpc{y}d2/problems (2026-12-16)")
            if line not in doc["provenance"]:
                doc["provenance"].append(line)
        if sid in PROV:
            for k in ("complete", "counts", "notes"):
                doc.pop(k, None)
            for k in ("statement", "data", "solutions", "package"):
                doc[k] = "full"
            if PROV[sid] not in doc["provenance"]:
                doc["provenance"].append(PROV[sid])
        if dump_set(doc) != before:
            (ROOT / "problemsets" / f"{sid}.yaml").write_text(dump_set(doc), encoding="utf-8")
            n += 1
    print(f"{n} sets changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
