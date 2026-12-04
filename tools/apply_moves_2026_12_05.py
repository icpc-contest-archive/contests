#!/usr/bin/env python3
"""Ruling of 2026-12-05 (run4 follow-up, item 3): sources that are about another edition move there.

  mausa-1993  ciiwiki 'History - ICPC 1994' (the World Finals page; never names the Mid-Atlantic) -> wf-1994
  turkey-2010 the ICPCNews Facebook post of 2019-08-08 (the 2019 contest)                       -> turkey-2019
  saudi-arabia-2023 Codeforces 'Saudi CPC Qualifications 2022' (a qualification round that is not
              in the catalogue) -> taken off, kept in data/problem-lists-of-other-contests-2026-11-26.json
  nena-1993   MIT News 1994-12-07 reports the November 1994 regional at Oswego -> new contest nena-1994
              (report, winners: MIT first and second); it stays on nena-1993 as a report of MIT's place
              ("last year, finishing second"), as one team's placing is a report (ruling of 2026-12-05)
Idempotent.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_moves_2026_12_05.py"
WHY = "(ruling of 2026-12-05)"


def take(c, url):
    s = cat.find_source(c, url)
    if s:
        c["sources"] = [x for x in c["sources"] if x is not s]
    return s


def main() -> int:
    series = cat.load_series()
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    touched = set()

    # mausa-1993 -> wf-1994
    u = "https://ciiwiki.ecs.baylor.edu/index.php/History_-_ICPC_1994"
    s = take(byid["mausa-1993"], u)
    if s:
        byid["mausa-1993"].setdefault("provenance", []).append(
            f"source moved to wf-1994: {u} is the World Finals history page and never names the Mid-Atlantic region {WHY}")
        s2, _ = cat.add_source(byid["wf-1994"], u, "report", as_of=s.get("as_of"),
                               note="moved from mausa-1993 (ruling of 2026-12-05)")
        for k in ("url_state", "url_checked", "archived"):
            if s.get(k) and k not in s2:
                s2[k] = s[k]
        touched |= {"mausa", "wf"}

    # turkey-2010 -> turkey-2019
    c = byid["turkey-2010"]
    s = next((x for x in cat.sources(c) if "facebook.com/ICPCNews/posts/we-glad-to-announce" in x["url"]), None)
    if s:
        take(c, s["url"])
        c.setdefault("provenance", []).append(
            f"source moved to turkey-2019: {s['url']} is dated 2019-08-08 and announces the 2019 contest {WHY}")
        s2, _ = cat.add_source(byid["turkey-2019"], s["url"], "report", note="moved from turkey-2010 (ruling of 2026-12-05)")
        for k in ("url_state", "url_checked", "archived"):
            if s.get(k) and k not in s2:
                s2[k] = s[k]
        touched.add("turkey")

    # saudi-arabia-2023: the 2022 qualification's dashboard, contest not in the catalogue
    u = "https://codeforces.com/group/hTqC3XzK2z/contest/400007"
    c = byid["saudi-arabia-2023"]
    s = take(c, u)
    if s:
        c.setdefault("provenance", []).append(
            f"source removed: {u} is the Codeforces dashboard of 'Saudi CPC Qualifications 2022', a round not in the "
            f"catalogue; kept in data/problem-lists-of-other-contests-2026-11-26.json {WHY}")
        p = ROOT / "data" / "problem-lists-of-other-contests-2026-11-26.json"
        d = json.loads(p.read_text())
        d["lists"]["saudi-arabia-qualification-2022"] = {
            "was_on": "saudi-arabia-2023", "source": s,
            "why": "Codeforces group dashboard headed 'Saudi CPC Qualifications 2022', 16 problems A to P, no standings "
                   "(description round run4, 2026-12-05)"}
        p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
        touched.add("saudi-arabia")

    # nena-1993 / new nena-1994
    u = "https://news.mit.edu/1994/programming-1207"
    old = byid["nena-1993"]
    s = cat.find_source(old, u)
    if s and s["roles"] != ["report"]:
        s["roles"] = ["report"]
        s["scope"] = "MIT's place only (second)"
        touched.add("nena")
    if "nena-1994" not in byid and s:
        docs = series["nena"]["contests"]
        i = next(k for k, x in enumerate(docs) if x["id"] == "nena-1993")
        new = {"id": "nena-1994", "season": 1995, "date": "1994-11", "location": "Oswego, NY", "cms_ids": [],
               "parent": "wf-1995", "next": old.get("next"),
               "sources": [{"url": u, "roles": ["report", "winners"], "scope": "top 2",
                            "note": "MIT News 1994-12-07: MIT teams first and second at the northeast regional "
                                    "'last month' in Oswego, NY (45 teams, 7 problems, 5 hours) (ruling of 2026-12-05)",
                            "as_of": s.get("as_of"), "url_state": s.get("url_state"), "url_checked": s.get("url_checked"),
                            "archived": list(s.get("archived") or [])}],
               "provenance": [
                   "ran: MIT News 1994-12-07, 'MIT programming team headed to world finals': \"took first and second place in "
                   "the Association for Computing Machinery's northeast regional contest last month\"; \"The regional "
                   "competition in Oswego, NY, featured 45 teams\" — " + u + " " + WHY,
                   "date 1994-11 read from " + u + " (\"last month\" in the issue of 1994-12-07) " + WHY,
                   "location Oswego, NY read from " + u + " " + WHY],
               "notes": "added 2026-12-05 from the MIT News article that was filed under nena-1993 (description round run4)"}
        new["sources"][0] = {k: v for k, v in new["sources"][0].items() if v not in (None, [], "")}
        docs.insert(i + 1, new)
        old["next"] = "nena-1994"
        touched.add("nena")

    for sid in sorted(touched):
        for c in series[sid]["contests"]:
            cat.normalise_contest(c)
        cat.dump_series(sid, series[sid], TOOL)
    print("series written:", sorted(touched))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
