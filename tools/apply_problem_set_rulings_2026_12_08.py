#!/usr/bin/env python3
"""Fredrik's rulings of 2026-12-08 on the problem-set check (reports/problem-set-check-2026-12-08.md).

1. Documents of a preliminary round that were cited on the main contest move to the preliminary contest
   (with their copies): the BAPC preliminaries' problem sets, solutions and merged scoreboard cited on
   bapc-2016, -2023, -2024 and -2026; the first-phase set on brazil-2005; the first-phase solutions on
   brazil-2012. bapc-2005's qualifier set is already cited by bapc-prelims-2005 and only leaves bapc-2005.
   coimbatore-2005's online.pdf is left: it is headed "Coimbatore Site, 12th November 2005" and the
   catalogue has no online round for it; what it is has not been settled.
3. Six stray copies in the folder of a contest that no longer cites them, where the contest that does
   cite them holds the same bytes: deleted.
4. Solution slides cited as a problem set get the role `editorial`: nwerc-2022 problem-slides.pdf, and
   brazil-2012's first-phase solucoes.pdf (as it moves).
Idempotent.

Usage: python3 tools/apply_problem_set_rulings_2026_12_08.py
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from content_check_pack import norm_key  # noqa: E402

TOOL = "apply_problem_set_rulings_2026_12_08.py"
WHY = "(ruling of 2026-12-08: a preliminary round's document belongs to the preliminary contest)"
MOVES = [  # (from, to, address, roles to give or None)
    ("bapc-2005", "bapc-prelims-2005", "https://2005.bapc.eu/problems/prebapc/problemset_BAPC2005_qualifiers.pdf", None),
    ("bapc-2016", "bapc-prelims-2016", "https://2016.bapc.eu/media/filer_public/2016/09/30/bapc2016-preliminaries.pdf", None),
    ("bapc-2016", "bapc-prelims-2016", "https://2016.bapc.eu/media/filer_public/2016/09/30/bapc2016-preliminaries-solutions.pdf", None),
    ("bapc-2023", "bapc-prelims-2023", "https://2023.bapc.eu/static/prelims-contest-web.pdf", None),
    ("bapc-2023", "bapc-prelims-2023", "https://2023.bapc.eu/static/prelims-solutions-web.pdf", None),
    ("bapc-2024", "bapc-prelims-2024", "https://2024.bapc.eu/prelims/contest.pdf", None),
    ("bapc-2024", "bapc-prelims-2024", "https://2024.bapc.eu/prelims/merged-scoreboard/index.html", None),
    ("bapc-2026", "bapc-prelims-2026", "https://2026.bapc.eu/prelims/prelims-problem-set.pdf", None),
    ("brazil-2005", "brazil-first-phase-2005", "https://maratona.sbc.org.br/hist/2005/primeira-fase/problem_set2005.pdf", None),
    ("brazil-2012", "brazil-first-phase-2012", "https://maratona.sbc.org.br/hist/2012/primeira-fase/solucoes.pdf", ["editorial"]),
]
EDITORIAL = [("nwerc-2022", "https://2022.nwerc.eu/main/problem-slides.pdf")]
STRAYS = [("awc-2019", "awc-2022"), ("bapc-2025", "bapc-prelims-2025"), ("brazil-first-phase-2020", "brazil-2020"),
          ("moscow-2021", "nerc-2021"), ("seusa-2000", "scusa-2000"), ("south-america-2005", "brazil-first-phase-2005")]


def apply(series: dict, removed: dict) -> set:
    """The catalogue part, on any {series id: document}; returns the series it changed."""
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    touched = set()
    for frm, to, url, roles in MOVES:
        s = next((x for x in byid[frm].get("sources") or [] if x["url"] == url), None)
        if not s:
            continue
        byid[frm]["sources"] = [x for x in byid[frm]["sources"] if x is not s]
        touched.add(where[frm])
        if url not in removed.setdefault(frm, []):
            removed[frm].append(url)
        if not any(norm_key(x["url"]) == norm_key(url) for x in byid[to].get("sources") or []):
            if roles:
                s["roles"] = roles
            s["note"] = ((s.get("note") or "").rstrip() + f" Moved from {frm} {WHY}.").strip()
            byid[to].setdefault("sources", []).append(s)
            cat.sort_sources(byid[to])
            touched.add(where[to])
    for cid, url in EDITORIAL:
        for s in byid[cid].get("sources") or []:
            if s["url"] == url and s["roles"] != ["editorial"]:
                s["roles"] = ["editorial"]
                cat.sort_sources(byid[cid])
                touched.add(where[cid])
    return touched


def main() -> int:
    rp = ROOT / "data" / "removed-sources.json"
    removed = json.loads(rp.read_text())
    series = cat.load_series()
    touched = apply(series, removed)
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], TOOL)
    rp.write_text(json.dumps(removed, indent=1, ensure_ascii=False) + "\n")
    print("series written:", sorted(touched))
    # the copies
    ip = ARCH / "index.json"
    idx = json.loads(ip.read_text())
    moved = deleted = 0
    for frm, to, url, _roles in MOVES:
        tgt_series = next((Path(c["path"]).parts[0] for c in idx["captures"] if c["contest"] == to), None)
        for c in [c for c in idx["captures"] if c["contest"] == frm and norm_key(c.get("url") or "") == norm_key(url)]:
            parts = Path(c["path"]).parts
            old_dir = ARCH.joinpath(*parts[:4])
            new_dir = ARCH / (tgt_series or parts[0]) / to / parts[2] / parts[3]
            if not old_dir.exists() or new_dir.exists():
                continue
            new_dir.parent.mkdir(parents=True, exist_ok=True)
            old_dir.rename(new_dir)
            mf = new_dir / "manifest.json"
            if mf.exists():
                m = json.loads(mf.read_text())
                m["contest"] = to
                m["moved_from"] = f"{'/'.join(parts[:4])} (2026-12-08: a document of the preliminary round)"
                mf.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
            prefix = "/".join(parts[:4]) + "/"
            for x in idx["captures"]:
                if x["path"].startswith(prefix):
                    x["path"] = "/".join(new_dir.relative_to(ARCH).parts) + "/" + x["path"][len(prefix):]
                    x["contest"] = to
            moved += 1
    cited = {(c["id"], norm_key(s["url"])) for d in series.values() for c in d["contests"] for s in c.get("sources") or []}
    for frm, to in STRAYS:
        have = {c["sha256"] for c in idx["captures"] if c["contest"] == to}
        for c in list(idx["captures"]):
            if c["contest"] != frm or c["artifact"] != "problemset" or (frm, norm_key(c.get("url") or "")) in cited:
                continue
            if c["sha256"] in have and (to, norm_key(c.get("url") or "")) in cited:
                d = ARCH.joinpath(*Path(c["path"]).parts[:4])
                if d.exists():
                    shutil.rmtree(d)
                idx["captures"] = [x for x in idx["captures"] if not x["path"].startswith("/".join(Path(c["path"]).parts[:4]) + "/")]
                deleted += 1
    ip.write_text(json.dumps(idx, indent=1, ensure_ascii=False))
    print(f"{moved} copies moved to the preliminary contest; {deleted} stray duplicates deleted")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
