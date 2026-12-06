#!/usr/bin/env python3
"""central-america-1998 and central-america-2002: their one problem each was South America's (2026-12-06).

Both sets held a single row taken from Baekjoon, whose category pages that row came from are "South
America Regional Contests 1998" (Visible Squares, problem 4 of south-america-1998's statement) and
"South America Regional Contests 2002" (This Sentence is False, B). The row moves to the South America
set: its id becomes an alias of that set's row and its Baekjoon link joins it. The Mexico and Central
America sets are filled from their own statements, in Francisco Zaragoza's collection of the regional's
problem sets (academicos.azc.uam.mx/franz/acm, "problemas que se proponen en los exámenes regionales"),
already a source for the other years:
  1998: problems1998.pdf, "ACM Regional Programming Contest 1998", Problems A-F; six problems, as the
        ETHZ archive's "Central American Regionals 1998" (problem1-6.html). Added as a source and captured.
  2002: problems2002.pdf, Problems 1-5, the five the regional's page lists ("Concurso Regional de México y
        Centro América, 9 y 10 de Noviembre de 2002"). Already a source and held.
Idempotent.

  python3 tools/apply_central_america_1998_2002.py --pdf-dir ../_describe/run5/_work/ca
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_central_america_1998_2002.py"
HEAD = "# Problem set (DEFINITIONS.md, Problems): holdings, member contests with letter maps, problems.\n"
PD = ROOT / "problemsets"
FETCHED = "2026-12-06T03:00:00+00:00"
PLAN = {
    1998: dict(wrong="Visible Squares", letters="ABCDEF",
               names=["Linear Equations", "Rational Arithmetic", "Go Home", "Prime Factors", "Multiply Binaries",
                      "Spell Checker"],
               read="problem names and letters read from our copy of https://academicos.azc.uam.mx/franz/acm/problems1998.pdf "
                    "('ACM Regional Programming Contest 1998', Problems A-F; six problems, as the ETHZ archive's "
                    "'Central American Regionals 1998')",
               capture="p1998.pdf"),
    2002: dict(wrong="This Sentence is False", letters="12345",
               names=["Numbered Permutations", "Centipede Collisions", "Mobil Cyclop Robot", "Baskets", "STM"],
               read="problem names and numbers read from our copy of https://academicos.azc.uam.mx/franz/acm/problems2002.pdf "
                    "(Problems 1-5), the five that http://orion.qro.itesm.mx/acm/2002/problems.htm lists ('Concurso "
                    "Regional de México y Centro América, 9 y 10 de Noviembre de 2002')",
               capture=None),
}


def pid(setid, letter, name):
    return "p-" + hashlib.sha1(f"{setid}|{letter}|{name}".encode()).hexdigest()[:8]


def dump(f, d):
    f.write_text(HEAD + yaml.dump(d, Dumper=cat.Dumper, sort_keys=False, allow_unicode=True, width=100))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf-dir", required=True)
    args = ap.parse_args()
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    touched = set()
    for y, p in PLAN.items():
        cid, said = f"central-america-{y}", f"south-america-{y}"
        ca_f, sa_f = PD / f"{cid}.yaml", PD / f"{said}.yaml"
        ca, sa = yaml.safe_load(ca_f.read_text()), yaml.safe_load(sa_f.read_text())
        wrong = [r for r in ca["problems"] if r["name"] == p["wrong"]]
        if wrong:
            if len(ca["problems"]) != 1:
                raise SystemExit(f"{cid}: more rows than the one expected; nothing written for it")
            w = wrong[0]
            row = next(r for r in sa["problems"] if r["name"].casefold() == p["wrong"].casefold())
            row["aliases"] = sorted(set(row.get("aliases") or []) | {w["id"]} | set(w.get("aliases") or []))
            have = {(j["judge"], j["url"]) for j in row.get("judges") or []}
            for j in w.get("judges") or []:
                if (j["judge"], j["url"]) not in have:
                    row.setdefault("judges", []).append(j)
            sa.setdefault("provenance", []).append(
                f"2026-12-06: {w['id']} ({p['wrong']}, with its Baekjoon link) joins this row from {cid}, where Baekjoon's "
                f"category 'South America Regional Contests {y}' had placed it (tools/{TOOL})")
            dump(sa_f, sa)
            rows = [{"id": pid(cid, L, n), "name": n} for L, n in zip(p["letters"], p["names"])]
            ca["problems"] = rows
            entry = {"contest": cid, "letters": {L: r["id"] for L, r in zip(p["letters"], rows)}}
            ca["contests"] = [entry]
            ca["count"] = len(rows)
            ca.pop("letters", None)          # "unknown": the statement letters them
            if ca.get("complete") is False:  # the statement gives the whole list
                ca["complete"] = True
            ca["provenance"] = [x for x in ca.get("provenance") or [] if not x.startswith("Baekjoon ICPC category tree")] + [
                f"{p['read']} (2026-12-06, tools/{TOOL})",
                f"2026-12-06: the row {w['id']} ({p['wrong']}) went to {said}: Baekjoon's category for it is 'South "
                f"America Regional Contests {y}' (tools/{TOOL})"]
            dump(ca_f, ca)
        if p["capture"]:
            url = f"https://academicos.azc.uam.mx/franz/acm/problems{y}.pdf"
            body = (Path(args.pdf_dir) / p["capture"]).read_bytes()
            h8 = hashlib.sha256(("live:" + url).encode()).hexdigest()[:8]
            rel = f"central-america/{cid}/problemset/{FETCHED[:10].replace('-', '')}-live-{h8}"
            dest = ARCH / rel
            name = url.rsplit("/", 1)[1]
            if not (dest / "manifest.json").exists():
                dest.mkdir(parents=True, exist_ok=True)
                (dest / name).write_bytes(body)
                (dest / "manifest.json").write_text(json.dumps({
                    "schema_version": 1, "contest": cid, "artifact": "problemset", "url": url, "fetch_url": url,
                    "final_url": url, "source": "live", "fetched": FETCHED, "http_status": 200, "content_file": name,
                    "content_type": "application/pdf", "size": len(body), "sha256": hashlib.sha256(body).hexdigest(),
                    "tool": TOOL}, indent=1) + "\n")
            c = byid[cid]
            s, changed = cat.add_source(c, url, "problemset")
            if changed or s.get("contains") != ["statement"]:
                s["contains"] = ["statement"]
                s["url_state"], s["url_checked"] = "live", FETCHED[:10]
                cat.add_archived(s, f"{rel}/{name}")
                cat.sort_sources(c)
                touched.add(where[cid])
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], TOOL)
    print("done; series written:", sorted(touched))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
