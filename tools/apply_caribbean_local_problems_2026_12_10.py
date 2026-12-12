#!/usr/bin/env python3
"""Problem lists of the Caribbean Local Contests 2012, 2014 and 2016-2019 (Fredrik, 2026-12-10: "do 1-3").

Sources (data/coj-caribbean-local-2026-12-10.json):
- 2012, 2014, 2016, 2017, 2018: the column headers of the standings pages of the contests on the Caribbean
  Online Judge (COJ, closed), read from the Wayback Machine's copies. Each header cell carries the letter, the
  title and the COJ problem id. The problem list pages themselves were filled in by a script the Wayback
  Machine never ran, so they hold no list.
- 2012 ran as one COJ contest per site; four sites' standings are archived (PUCMM, UO-SAM, ISPJAE, UH). They
  have the same nine problems, each site in its own letter order, so the set has `letters: unknown` and the site orders in its provenance,
  and the problems are listed in COJ's order (problem ids 2012-2020).
- 2015's set exists (QOJ 4803 and the HAlexV blog); COJ's standings confirm its letters and English titles.
- 2019: MatCom Online Grader contest 6245 (live), its problem set PDF (English and Spanish, live) and its
  editorial PDF (live), which become sources.
- COJ problem pages with a Wayback copy become the problems' COJ judge links (2014 and 2015 all, 2016 one).
- 2016: Gran Premio de Mexico round 4 (1 October 2016) was this contest (on COJ): it uses the set
  (ruling of 2026-12-09: a round that is another contest's set joins that set).

Not found: 2011 and 2013 (no COJ contest of either is in the Wayback Machine's index under the addresses tried).
Same titles elsewhere, left as different problems: Cat and Mouse and World Cup (2014; COJ names the authors,
Jorge Enrique Moreira Broche and Yonny Mondelo Hernandez, added June 2014), Area of a Polygon (2016; no
statement held), Set, Sigma, Elevator, Polygon (2019; Polygon is not caribbean-qualifier-2020's: the statements
differ).

Idempotent: a second run changes nothing.

    python3 tools/apply_caribbean_local_problems_2026_12_10.py
"""
from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_gran_premio_lists_2026_12_09 import pid, short  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_caribbean_local_problems_2026_12_10.py"
PS = ROOT / "problemsets"
DATA = json.loads((ROOT / "data" / "coj-caribbean-local-2026-12-10.json").read_text())
WB = "https://web.archive.org/web/{ts}/{u}"
GP_RULING = "ruling of 2026-12-09: a round that is another contest's set joins that set"
MOG_PDF = "https://matcomgrader.com/media/contests/6245/secured/9XYTPKJ9CVRfAG8BH4trZTNUcygMN3Wn/problems-{lang}.pdf"
MOG_ED = "https://matcomgrader.com/media/contests/6245/editorial_clc2019.pdf"


def coj_judge(p: dict) -> list[dict]:
    if "page" not in p:
        return []
    return [{"judge": "coj", "url": p["page"]["url"], "id": p["pid"], "as_of": p["page"]["as_of"]}]


def new_row(title: str, judges: list[dict]) -> dict:
    u = str(uuid.uuid4())
    row = {"id": pid(u), "uuid": u, "name": title, "short_name": short(title)}
    if judges:
        row["judges"] = judges
    return row


def write_set(cid: str, rows: list[dict], contests: list[dict], why: list[str], **extra) -> None:
    assert len({r["short_name"] for r in rows}) == len(rows), cid
    (PS / f"{cid}.yaml").write_text(dump_set({
        "id": cid, "count": len(rows), "statement": "none", "data": "none", "solutions": "none", "package": "none",
        **extra, "contests": contests, "problems": rows, "provenance": why}))
    print("set", cid, len(rows))


def main() -> int:
    series = load_series()
    loc = {c["id"]: c for c in series["caribbean-local"]["contests"]}
    gp4 = {c["id"]: c for c in series["gran-premio-mexico-round-4"]["contests"]}
    coj = {c["contest"]: c for c in DATA["coj"]}
    done = []

    # 2014, 2016, 2017, 2018: one COJ contest each, letters from its standings
    for cid in ("caribbean-local-2014", "caribbean-local-2016", "caribbean-local-2017", "caribbean-local-2018"):
        if (PS / f"{cid}.yaml").exists():
            continue
        c = coj[cid]
        rows, letters = [], {}
        for p in c["problems"]:
            r = new_row(p["title"], coj_judge(p))
            rows.append(r)
            letters[p["letter"]] = r["id"]
        contests = [{"contest": cid, "letters": letters}]
        why = [f"problems, letters and titles from the column headers of COJ's standings of contest {c['cid']} "
               f"({WB.format(ts=c['snapshot'], u=c['url'])}), read 2026-12-10; COJ judge links where the Wayback Machine "
               f"holds the problem's page; short names made from the titles; new UUIDs ({TOOL})"]
        if cid == "caribbean-local-2016":
            contests.append({"contest": "gran-premio-mexico-round-4-2016", "letters": dict(letters)})
            why.append(f"used by gran-premio-mexico-round-4-2016: the Gran Premio's round 4 of 1 October 2016 was this "
                       f"contest, on COJ ({GP_RULING})")
        write_set(cid, rows, contests, why)
        done.append(cid)

    # 2012: four site contests, one problem set, each site in its own letter order
    cid = "caribbean-local-2012"
    if not (PS / f"{cid}.yaml").exists():
        sites = DATA["coj_2012_sites"]
        pids = sites[0]["pids"]
        assert all(s["pids"] == pids for s in sites), "the 2012 sites do not share their problems"
        rows = [new_row(t, []) for t, _ in sorted(pids.items(), key=lambda x: int(x[1]))]
        orders = "; ".join(f"{s['site']} (COJ contest {s['cid']}): " + " ".join(f"{L} {t}" for L, t in s["letters"].items())
                           for s in sites)
        write_set(cid, rows, [{"contest": cid, "note": "each site lettered the problems in its own order (provenance); no one map is the contest's"}], [
            "problems and titles from the column headers of COJ's standings of four of the contest's sites, which have the "
            "same nine problems: " + ", ".join(f"{WB.format(ts=s['snapshot'], u=s['url'])} ({s['site']})" for s in sites)
            + f"; read 2026-12-10; listed in COJ's order (problem ids 2012-2020); short names made from the titles; new UUIDs ({TOOL})",
            "letters by site: " + orders], letters="unknown")
        done.append(cid)

    # 2019: MatCom Online Grader
    cid = "caribbean-local-2019"
    if not (PS / f"{cid}.yaml").exists():
        rows, letters = [], {}
        for p in DATA["mog"]["problems"]:
            r = new_row(p["title"], [{"judge": "matcom", "url": p["url"], "id": p["id"]}])
            rows.append(r)
            letters[p["letter"]] = r["id"]
        write_set(cid, rows, [{"contest": cid, "letters": letters}], [
            "problems, letters and titles from MatCom Online Grader's contest 6245, https://matcomgrader.com/contest/problems/6245 "
            f"(live, read 2026-12-10), which the problem set PDF ({MOG_PDF.format(lang='en')}) confirms; short names made from "
            f"the titles; new UUIDs ({TOOL})"])
        done.append(cid)

    # 2015: COJ judge links and the COJ standings as a second witness
    f = PS / "caribbean-local-2015.yaml"
    doc = yaml.safe_load(f.read_text())
    c = coj["caribbean-local-2015"]
    letters = doc["contests"][0]["letters"]
    byid = {p["id"]: p for p in doc["problems"]}
    changed = False
    for p in c["problems"]:
        row = byid[letters[p["letter"]]]
        assert row["name"] == p["title"], (row["name"], p["title"])
        for j in coj_judge(p):
            if not any(x.get("judge") == "coj" for x in row.get("judges") or []):
                row.setdefault("judges", []).append(j)
                changed = True
    line = (f"COJ's standings of contest 1405 ({WB.format(ts=c['snapshot'], u=c['url'])}), read 2026-12-10, have the same "
            f"letters and English titles; COJ judge links from the Wayback Machine's copies of the problem pages ({TOOL})")
    if line not in doc["provenance"]:
        doc["provenance"].append(line)
        changed = True
    if changed:
        f.write_text(dump_set(doc))
        done.append("caribbean-local-2015")

    # series: problems.set and sources
    def add_source(entry: dict, src: dict) -> bool:
        if any(s["url"] == src["url"] and str(s.get("as_of") or "") == str(src.get("as_of") or "") for s in entry.get("sources") or []):
            return False
        entry.setdefault("sources", []).append(src)
        return True

    ch_loc = ch_gp = False
    for cid in ("caribbean-local-2012", "caribbean-local-2014", "caribbean-local-2016", "caribbean-local-2017",
                "caribbean-local-2018", "caribbean-local-2019"):
        e = loc[cid]
        if (e.get("problems") or {}).get("set") != cid:
            e["problems"] = {"set": cid}
            ch_loc = True
    e = loc["caribbean-local-2012"]
    for s in DATA["coj_2012_sites"]:
        ch_loc |= add_source(e, {"url": s["url"], "roles": ["scoreboard"], "as_of": s["snapshot"],
                                  "note": f"COJ's standings of the contest's {s['site']} site (COJ contest {s['cid']}), "
                                          f"Wayback Machine copy; read 2026-12-10"})
    e = loc["caribbean-local-2019"]
    for s in e["sources"]:
        if s["url"] == "http://matcomgrader.com/contest/problems/6245" and s.get("judge") != "matcom":
            s["judge"] = "matcom"
            ch_loc = True
    for lang, word in (("en", "English"), ("es", "Spanish")):
        ch_loc |= add_source(e, {"url": MOG_PDF.format(lang=lang), "roles": ["problemset"], "contains": ["statement"],
                                  "as_of": "20191115150835" if lang == "en" else "20191115162237",
                                  "url_state": "live", "url_checked": "2026-12-10",
                                  "note": f"the problem set in {word} (cover: 'Real Contest Problem Set', 21 September 2019)"})
    ch_loc |= add_source(e, {"url": MOG_ED, "roles": ["editorial"], "url_state": "live", "url_checked": "2026-12-10",
                              "note": "the judges' editorial, 'Real Contest Editorial' (22 September 2019)"})
    prov = f"problem list added 2026-12-10 ({TOOL})"
    for cid in ("caribbean-local-2012", "caribbean-local-2014", "caribbean-local-2016", "caribbean-local-2017",
                "caribbean-local-2018", "caribbean-local-2019"):
        if prov not in loc[cid]["provenance"]:
            loc[cid]["provenance"].append(prov)
            ch_loc = True
    g = gp4["gran-premio-mexico-round-4-2016"]
    if (g.get("problems") or {}).get("set") != "caribbean-local-2016":
        g["problems"] = {"set": "caribbean-local-2016"}
        g["provenance"] = [x.replace("; its problems are not known\n    yet", "").replace(
            "; its problems are not known yet", "") for x in g["provenance"]]
        g["provenance"].append(f"uses the set caribbean-local-2016 ({GP_RULING}; {TOOL})")
        ch_gp = True
    if ch_loc:
        dump_series("caribbean-local", series["caribbean-local"], TOOL)
        done.append("series/caribbean-local")
    if ch_gp:
        dump_series("gran-premio-mexico-round-4", series["gran-premio-mexico-round-4"], TOOL)
        done.append("series/gran-premio-mexico-round-4")
    print("changed:", ", ".join(done) or "nothing")
    return 0


if __name__ == "__main__":
    sys.exit(main())
