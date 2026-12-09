#!/usr/bin/env python3
"""Problem lists for the rounds of the Gran Premio de México, from the organisers' Codeforces gyms and
from QOJ's copies of the rounds (read in a signed-in browser on 2026-12-09 by the console scripts in
"Claude outputs"; raw results in data/gran-premio-gyms-2026-12-09.json and data/qoj-gran-premio-2026-12-09.json).

- A round with no set gets one, named after the round (ruling of 2026-12-09: a round whose host contest
  is not catalogued has a set of its own once its problems are known): new UUIDs, short names made from the
  titles, letters as the gym or QOJ gives them, statement none.
- Titles: the gym's where there is one (LaTeX quotes made plain), else QOJ's as printed. Where gym and QOJ
  both list a round they must agree on letters and titles (punctuation aside); a QOJ title that differs is an
  other name.
- Each problem gets its Codeforces and QOJ links; each round gets QOJ's contest page as a problem set source.
- The existing sets of round 1 of 2023 and 2026 get QOJ's links.
- 2015 is left out: QOJ's four 2015 contests (UTP Open, CUCEI Open, CCPL Round 9, ESCOM-IPN) are only partly
  the catalogue's four rounds (needs a ruling).

A second run changes nothing.

    python3 tools/apply_gran_premio_lists_2026_12_09.py
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import uuid
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_gran_premio_lists_2026_12_09.py"
PS = ROOT / "problemsets"
RULING = "ruling of 2026-12-09: rounds with different problems are separate contests"
GYM = {102890: ("round-3", 2020), 102966: ("repechaje", 2020), 103274: ("round-1", 2021), 103306: ("round-2", 2021),
       103708: ("round-1", 2022), 103940: ("round-2", 2022), 104120: ("repechaje", 2022), 104412: ("round-2", 2023),
       105164: ("round-1", 2024), 105216: ("round-2", 2024), 105408: ("repechaje", 2024), 105873: ("round-1", 2025),
       105979: ("round-2", 2025), 106063: ("round-3", 2025), 106540: ("round-2", 2026), 106710: ("repechaje", 2026)}
QOJ = {4837: ("round-1", 2017), 4838: ("round-2", 2016), 4839: ("round-2", 2017), 4840: ("round-3", 2017),
       4841: ("repechaje", 2017), 4842: ("round-1", 2018), 4843: ("round-2", 2018), 4844: ("repechaje", 2018),
       4845: ("round-1", 2019), 4846: ("round-2", 2019), 4847: ("repechaje", 2019), 4830: ("round-1", 2020),
       4824: ("round-3", 2020), 4825: ("repechaje", 2020), 4831: ("round-1", 2021), 4832: ("round-2", 2021),
       4833: ("repechaje", 2021), 4834: ("round-1", 2022), 4835: ("round-2", 2022), 4836: ("repechaje", 2022),
       4811: ("round-1", 2023), 4812: ("round-2", 2023), 4806: ("round-1", 2024), 4807: ("round-2", 2024),
       4808: ("repechaje", 2024), 4793: ("round-1", 2025), 4796: ("round-2", 2025), 4794: ("round-3", 2025),
       4735: ("round-1", 2026), 4772: ("round-2", 2026), 4792: ("repechaje", 2026)}


def pid(u: str) -> str:
    return "p-" + hashlib.sha1(u.lower().encode()).hexdigest()[:8]


def plain(t: str) -> str:
    t = t.replace("``", '"').replace("''", '"').replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", t).strip()


def norm(t: str) -> str:
    return re.sub(r"[^a-z0-9]", "", plain(t).lower())


def short(t: str) -> str:
    return re.sub(r"[^a-z0-9]", "", t.lower())


def main() -> int:
    gyms = json.loads((ROOT / "data" / "gran-premio-gyms-2026-12-09.json").read_text())["gyms"]
    qoj = {int(c["id"]): c for c in json.loads((ROOT / "data" / "qoj-gran-premio-2026-12-09.json").read_text())["contests"]}
    rounds: dict[str, dict] = {}
    for g, (r, y) in GYM.items():
        d = gyms[str(g)]
        rounds.setdefault(f"gran-premio-mexico-{r}-{y}", {})["gym"] = (g, d)
    for q, (r, y) in QOJ.items():
        rounds.setdefault(f"gran-premio-mexico-{r}-{y}", {})["qoj"] = (q, qoj[q])

    series = load_series()
    contests = {c["id"]: (sid, c) for sid in series if sid.startswith("gran-premio-mexico-") for c in series[sid]["contests"]}
    touched, made, linked, problems_report = set(), [], [], []
    for cid in sorted(rounds):
        src = rounds[cid]
        sid, c = contests[cid]
        # one list per round: letter -> (gym title, qoj title, gym url, qoj id)
        rows: dict[str, dict] = {}
        if "gym" in src:
            g, d = src["gym"]
            for p in d["problems"]:
                rows.setdefault(p["letter"], {})["gym"] = (plain(p["name"]), f"https://codeforces.com/gym/{g}/problem/{p['letter']}", f"{g}/{p['letter']}")
        if "qoj" in src:
            q, d = src["qoj"]
            for p in d["problems"]:
                L = p["cells"][0]
                n = p["href"].rsplit("/", 1)[1]
                rows.setdefault(L, {})["qoj"] = (plain(p["name"]), f"https://qoj.ac/problem/{n}", n)
        if "gym" in src and "qoj" in src:
            bad = [L for L, r in rows.items() if "gym" not in r or "qoj" not in r or norm(r["gym"][0]) != norm(r["qoj"][0])]
            if bad:
                raise SystemExit(f"{cid}: gym and QOJ disagree on {bad}")
        changed = False
        # QOJ contest page as a source
        if "qoj" in src:
            q, d = src["qoj"]
            url = f"https://qoj.ac/contest/{q}"
            if not any(s["url"] == url for s in c.get("sources") or []):
                c.setdefault("sources", []).append({"url": url, "roles": ["problemset"], "contains": ["names"], "judge": "qoj",
                                                    "note": f"QOJ's contest '{d['name']}', read in a signed-in browser 2026-12-09"})
                changed = True
        setid = (c.get("problems") or {}).get("set")
        if setid:
            f = PS / f"{setid}.yaml"
            doc = yaml.safe_load(f.read_text())
            letters = doc["contests"][0]["letters"]
            byid = {p["id"]: p for p in doc["problems"]}
            added = 0
            for L, r in sorted(rows.items()):
                p = byid[letters[L]]
                if norm(p["name"]) not in {norm(x[0]) for x in r.values()}:
                    raise SystemExit(f"{setid} {L}: {p['name']} vs {r}")
                for judge in ("gym", "qoj"):
                    if judge in r:
                        j = {"judge": "codeforces" if judge == "gym" else "qoj", "url": r[judge][1], "id": r[judge][2]}
                        if not any(x["url"] == j["url"] for x in p.setdefault("judges", [])):
                            p["judges"].append(j)
                            added += 1
            if added:
                doc["provenance"].append(f"QOJ's links read off QOJ's copy of the round (contest {src['qoj'][0]}), 2026-12-09")
                f.write_text(dump_set(doc))
                linked.append(setid)
        else:
            if (PS / f"{cid}.yaml").exists():
                raise SystemExit(f"{cid}: set file exists but the contest has no set")
            plist, letmap = [], {}
            for L in sorted(rows):
                r = rows[L]
                title = (r.get("gym") or r["qoj"])[0]
                u = str(uuid.uuid4())
                p = {"id": pid(u), "uuid": u, "name": title, "short_name": short(title)}
                if "gym" in r and "qoj" in r and r["qoj"][0] != title:
                    p["other_names"] = [r["qoj"][0]]
                p["judges"] = [{"judge": "codeforces" if k == "gym" else "qoj", "url": r[k][1], "id": r[k][2]} for k in ("gym", "qoj") if k in r]
                plist.append(p)
                letmap[L] = p["id"]
            seen = {}
            for p in plist:
                if p["short_name"] in seen:
                    raise SystemExit(f"{cid}: short name {p['short_name']} twice")
                seen[p["short_name"]] = 1
            how = []
            if "gym" in src:
                how.append(f"the organisers' Codeforces gym {src['gym'][0]} ('{src['gym'][1]['title']}')")
            if "qoj" in src:
                how.append(f"QOJ's contest {src['qoj'][0]} ('{src['qoj'][1]['name']}')")
            doc = {"id": cid, "count": len(plist), "statement": "none", "data": "none", "solutions": "none", "package": "none",
                   "contests": [{"contest": cid, "letters": letmap}], "problems": plist,
                   "provenance": [f"problems, letters and titles from {' and '.join(how)}, read in a signed-in browser 2026-12-09; "
                                  f"titles as the {'gym' if 'gym' in src else 'judge'} prints them, short names made from them; new UUIDs ({RULING})"]}
            (PS / f"{cid}.yaml").write_text(dump_set(doc))
            new = {}
            for k, v in c.items():
                if k == "provenance":
                    new["problems"] = {"set": cid}
                new[k] = v
            new.setdefault("problems", {"set": cid})
            c.clear()
            c.update(new)
            c["provenance"] = [p.replace("; that contest's problems are not in the catalogue", "") for p in c.get("provenance") or []]
            c["provenance"].append(f"problem set {cid}: its problems as {' and '.join(how)} list them (2026-12-09)")
            made.append((cid, len(plist)))
            problems_report += [(cid, p["name"]) for p in plist]
            changed = True
        if changed:
            touched.add(sid)
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
    print("new sets:", len(made), sum(n for _, n in made), "problems")
    for cid, n in made:
        print("  ", cid, n)
    print("QOJ links added to:", linked)
    json.dump(problems_report, open("/tmp/gp_new_problems.json", "w"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
