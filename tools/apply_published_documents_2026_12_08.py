#!/usr/bin/env python3
"""Documents the organisers published that no contest cited (ruling of 2026-12-08, first family).

Reads data/published-documents-2026-12-08.json (`added`): files on contest.felk.cvut.cz, the site of
CTU Open and of the CERC editions held in Prague, found by the link census of 2026-12-04.
A statement file is a `problem` source of its problem (or a `problemset` source when it is the whole
set or its introduction); an archive of test data or solutions is recorded with `held_in`, the
problem-archive repo that holds its content, and is never captured into the contest archive.
Idempotent. Usage: python3 tools/apply_published_documents_2026_12_08.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402


def main() -> int:
    rows, letters, homes = [], [], []
    for f in sorted((ROOT / "data").glob("published-documents-2026-12-08*.json")):
        doc = json.loads(f.read_text())
        rows += doc["added"]; letters += doc.get("letters", []); homes += doc.get("team_homes", [])
    series = cat.load_series()
    # letters the problem repos give for problems the set had none for (second pass)
    import merge_problemsets as mp
    sets, n_let = cat.load_sets(), 0
    for r in letters:
        d = sets[r["set"]]
        ent = next(e for e in d["contests"] if e["contest"] == r["contest"])
        if r["letter"] not in ent.setdefault("letters", {}) and r["problem"] not in ent["letters"].values():
            ent["letters"][r["letter"]] = r["problem"]; n_let += 1
            d.setdefault("provenance", []).append(f"letter {r['letter']} of {r['name']!r} for {r['contest']} read from the problem repo's status.yaml (2026-12-08)")
            (ROOT / "problemsets" / f"{r['set']}.yaml").write_text(mp.dump_set(d))
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    # sources a later ruling or round took off a contest (data/removed-sources.json) are not brought back
    rp = ROOT / "data" / "removed-sources.json"
    removed = {cid: {u.rstrip("/") for u in urls} for cid, urls in (json.loads(rp.read_text()) if rp.exists() else {}).items()
               if not cid.startswith("_")}
    touched, n = set(), 0
    for r in rows:
        c = byid[r["contest"]]
        if cat.find_source(c, r["url"]) or r["url"].rstrip("/") in removed.get(r["contest"], ()):
            continue
        held = r.get("held_in")
        note = (r.get("note") or f"published on the contest's site, linked from {r['from']} (added 2026-12-08)") + ("" if held else "; not read yet")
        cat.add_source(c, r["url"], r["role"], problem=r.get("problem"), scope=r.get("scope"),
                       contains=r.get("contains"), held_in=held, note=note)
        touched.add(where[c["id"]]); n += 1
    # the teams' home directories: one source per edition, the page that lists them (ruling 2026-12-08)
    n_home = 0
    for h in homes:
        c = byid[h["contest"]]
        what = (f"lists the teams' home directories with their submissions: {h['archives']} archives under "
                f"{h['folder']} (one per team); the archives are not captured")
        if h.get("page"):
            if not cat.find_source(c, h["page"]):
                cat.add_source(c, h["page"], "web", note=what + " (added 2026-12-08)")
                touched.add(where[c["id"]]); n_home += 1
        else:
            s = next((x for x in cat.sources(c) if x["url"].rstrip("/").endswith("/rank.html")), None)
            if s is not None and "home directories" not in (s.get("note") or ""):
                s["note"] = ((s.get("note") + "; ") if s.get("note") else "") + "the page also " + what
                touched.add(where[c["id"]]); n_home += 1
    print(n_let, "letters;", n_home, "editions got the page of the teams' home directories")
    for sid in sorted(touched):
        for c in series[sid]["contests"]:
            cat.normalise_contest(c)
        cat.dump_series(sid, series[sid], "apply_published_documents_2026_12_08.py")
    print(n, "sources added in", len(touched), "series files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
