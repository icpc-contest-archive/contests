#!/usr/bin/env python3
"""Every set of `statement-only` gets its own repo (ruling of 2026-12-16).

data/statement-only-sets-2026-12-16.json holds what was read off the statements for it: problem lists of 14 sets that
had none, letters of the sets that lacked them, problems missing from a list, titles that differ from the statement,
and where the problems of the Hungarian compilations come from (same statement text). Short names are made from the titles
(Cyrillic transliterated, a description for an untitled problem); a name already used anywhere, in the catalogue, in
a problem repo or on Kattis, gets the next free number, older sets first. The names given are kept in the data file.

Run from the contests repo root. A second run changes nothing.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import load_sets  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

DATA = ROOT / "data" / "statement-only-sets-2026-12-16.json"
DAY = "2026-12-16"
SECTIONS = ("problems", "unused", "practice")
CYR = dict(zip("абвгдеёзийклмнопрстуфыэ", "a b v g d e e z i y k l m n o p r s t u f y e".split()))
CYR |= {"ж": "zh", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch", "ъ": "", "ь": "", "ю": "yu", "я": "ya"}
LAT = {"ø": "o", "ł": "l", "ß": "ss", "đ": "d", "æ": "ae", "ı": "i", "π": "pi"}


def slug(s: str) -> str:
    s = "".join(CYR.get(c, LAT.get(c, c)) for c in unicodedata.normalize("NFC", s).lower())
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s))


def new_id(*key: str) -> str:
    return "p-" + hashlib.sha1("|".join(key).encode()).hexdigest()[:8]


def prov(doc: dict, line: str) -> None:
    if line not in doc.setdefault("provenance", []):
        doc["provenance"].append(line)


def main(argv: list[str]) -> int:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    sets = load_sets()
    before = {s: dump_set(d) for s, d in sets.items()}

    for sid, m in data["rename"].items():
        for p in sets[sid]["problems"]:
            if p["name"] in m:
                if sid == "urals-2012":
                    p["other_names"] = sorted({*(p.get("other_names") or []), p["name"]})
                p["name"] = m[p["name"]]
        prov(sets[sid], f"titles corrected to the held statement ({DAY})")

    for sid, m in data["lists"].items():
        doc = sets[sid]
        if not doc.get("problems"):
            rows = {k: new_id(sid, k, v) for k, v in m.items()}
            doc["problems"] = [{"id": rows[k], "name": v} for k, v in m.items()]
            doc["count"] = len(m)
            for k in ("letters", "complete", "notes"):
                doc.pop(k, None)
            for c in doc["contests"]:
                c.pop("labels", None)
                c["letters"] = dict(rows)
            prov(doc, f"problems and letters read from the held statement ({DAY})")
    prov(sets["hkust-2020"], "the statements have no titles and were taken from ZOJ: 3911, 4011, 4014, 3516, 3499, 3323, 4096 "
                             f"(A to G, as printed) ({DAY})")

    for sid, m in data["add"].items():
        doc = sets[sid]
        for k, v in m.items():
            if k in (doc["contests"][0].get("letters") or {}):
                continue
            if isinstance(v, dict):
                row = {a: b for a, b in next(p for p in sets[v["from"]]["problems"] if p["id"] == v["id"]).items()
                       if a not in ("have", "notes", "other_names")}
            else:
                row = {"id": new_id(sid, k, v), "name": v}
            doc["problems"].append(row)
            doc["contests"][0].setdefault("letters", {})[k] = row["id"]
        prov(doc, f"problem {' and '.join(m)} added from the held statement ({DAY})")
    for sid, names in data["move_unused"].items():
        doc = sets[sid]
        gone = [p for p in doc["problems"] if p["name"] in names]
        if gone:
            doc["problems"] = [p for p in doc["problems"] if p not in gone]
            doc["unused"] = (doc.get("unused") or []) + gone
            prov(doc, f"{', '.join(names)}: Kattis gives this contest as its source, but it is not in the problem set ({DAY})")

    for sid, m in data["labels"].items():
        doc = sets[sid]
        ids = {p["name"]: p["id"] for p in doc["problems"]}
        ren = data["rename"].get(sid, {})
        for c in doc["contests"]:
            have = dict(c.get("letters") or {})
            for k, v in m.items():
                have[k] = ids[ren.get(v, v)]
            c.pop("labels", None)
            c["letters"] = dict(sorted(have.items(), key=lambda x: (len(x[0]), x[0])))
        doc.pop("letters", None)
        prov(doc, f"letters: the held statement does not letter the problems; these follow their order in it ({DAY})"
             if sid in data["order_only"] else f"letters read from the held statement ({DAY})")

    where: dict[str, list] = {}
    for sid, d in sets.items():
        for sec in SECTIONS:
            for p in d.get(sec) or []:
                where.setdefault(p["id"], []).append((sid, p))
    for sid, m in data["reuse"].items():
        doc = sets[sid]
        for k, p in enumerate(doc["problems"]):
            r = m.get(p["name"])
            if not r or p.get("reused_from"):
                continue
            if r.get("judge"):
                p["reused_from"] = {"judge": r["judge"], "id": r["jid"]}
                js = p.setdefault("judges", [])
                if not any(j["judge"] == r["judge"] for j in js):
                    js.append({"judge": r["judge"], "url": r["url"], "id": r["jid"], "statement_url": r["statement_url"]})
                continue
            rows = where[r["id"]]
            src = next(q for s, q in rows if s == r["set"])
            al = sorted({a for _s, q in rows for a in q.get("aliases") or []} | {p["id"], *(p.get("aliases") or [])})
            names = {q["name"] for _s, q in rows} | {p["name"]}
            old = p["id"]
            row = {a: b for a, b in src.items() if a not in ("have", "notes", "other_names", "reused_from", "status")}
            row |= {"name": p["name"], "reused_from": {"set": r["set"]}}
            doc["problems"][k] = row
            for _s, q in [*rows, (sid, row)]:
                q["aliases"] = al
                if len(names) > 1:
                    q["other_names"] = sorted(({*(q.get("other_names") or [])} | names) - {q["name"]})
            for c in doc["contests"]:
                for lm in [c.get("letters") or {}, *(c.get("divisions") or {}).values()]:
                    for a, b in lm.items():
                        if b == old:
                            lm[a] = r["id"]
        prov(doc, f"origins found by comparing the statements' text ({DAY})")
    doc = sets["hungary-2008"]
    doc["reused"] = True
    prov(doc, "the contest had no problem set of its own: all nine problems are other contests' "
              f"(neerc-1998, swerc-1998, cerc-1995, cerc-1996, nwerc-2007) ({DAY})")

    for sid in data["sets"]:
        sets[sid]["repo"] = f"icpc-problem-archive/{sid}"

    # short names
    given = data.setdefault("short_names", {})
    rows: dict[str, list] = {}
    for sid, d in sets.items():
        for sec in SECTIONS:
            for p in d.get(sec) or []:
                rows.setdefault(p["id"], []).append((sid, p))
    if not given:
        import yaml
        used = {p["short_name"] for r in rows.values() for _s, p in r if p.get("short_name")}
        used |= {json.loads(x)["problem_name"] for x in open(argv[0], encoding="utf-8")}
        owned = set(used)  # names that belong to a problem of the catalogue or Kattis; the rest are only in a repo
        status: dict[str, dict] = {}
        for f in glob.glob(os.path.join(argv[1], "*", "status.yaml")):
            d = yaml.safe_load(open(f, encoding="utf-8")) or {}
            for sec in ("problems", "practice-problems", "unused-problems"):
                for p in d.get(sec) or []:
                    used.add(p["short_name"])
                    status.setdefault(f.split(os.sep)[-2], {})[slug(str(p["name"]))] = p["short_name"]
        desc = {(a, b): c for a, b, c in data["descriptive"]}
        year = lambda s: (int(re.search(r"(\d{4})$", s)[1]) if re.search(r"(\d{4})$", s) else 9999, s)  # noqa: E731
        for sid in sorted(data["sets"], key=year):
            for p in sets[sid]["problems"]:
                if p["id"] in given or any(q.get("short_name") for _s, q in rows[p["id"]]):
                    continue
                there = {status[s][slug(q["name"])] for s, q in rows[p["id"]] if slug(q["name"]) in status.get(s, {})}
                if len(there) == 1 and not there & owned:
                    given[p["id"]] = there.pop()
                    owned.add(given[p["id"]])
                    continue
                if there:
                    print(f"{p['name']!r}: was {sorted(there)} in {[s for s, _q in rows[p['id']] if s != sid]}")
                base = name = desc.get((sid, p["name"])) or slug(p["name"])
                if not base:
                    sys.exit(f"{sid}: no short name for {p['name']!r}")
                k = 1
                while name in used:
                    k += 1
                    name = f"{base}{k}"
                used.add(name)
                owned.add(name)
                given[p["id"]] = name
        DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    for pid, rs in rows.items():
        name = given.get(pid) or next((q["short_name"] for _s, q in rs if q.get("short_name")), None)
        for _s, q in rs:
            if name and pid in given:
                q["short_name"] = name

    n = 0
    for sid, d in sets.items():
        t = dump_set(d)
        if t != before[sid]:
            (ROOT / "problemsets" / f"{sid}.yaml").write_text(t, encoding="utf-8")
            n += 1
    print(f"{n} sets changed; {len(given)} short names given")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
