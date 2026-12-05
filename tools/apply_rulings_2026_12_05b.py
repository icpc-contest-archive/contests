#!/usr/bin/env python3
"""Rulings of 2026-12-05 on reports/decisions-wanted-2026-12-05.md (items 4-7, 10, 11, and settled ones).

  4  central-america-2006 leaves latam-2006 for a set of its own: six problems, read from our crawl of
     cidi.uaq.mx/acm (Problema1-6.pdf, headed '11th México and Central America ACM International
     Collegiate Programming Contest 2006'). The nine SPOJ Brasil pages filed under it ('Final
     Sul-Americana ... 2006') move to south-america-2006.
  5  swerc-2022: Baekjoon category 3100 ('SWERC 2021-2022') off; swerc-2021 already cites it.
  6  socal-2000: socalcontest.org/current/index.shtml off (no copy from 2000; socal-2007 cites it).
  7  turkey-2022: both sources are the qualification round (inzva Online Programming Contest 2022);
     date 2022-09-17 from ITU's announcement, not confirmed.
 10  south-pacific-division-2024: the series archive index (no 2024 entry) off.
 11  bolivia-national-2024: the CLIST board '2024-2025 ICPC Bolivia Pre-National Contest' off: a
     Codeforces gym contest of 2-4 September 2024 with other problems (Areas, Card Game, ...).
  -  philippines-national-2014: The Guidon's article names one university's placings: report only.
  -  standings pages inside NEERC archive crawls (ruling 2): the seven not yet cited.
Removed addresses go to data/removed-sources.json. Idempotent.
"""
import hashlib
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from content_check_pack import norm_key  # noqa: E402

TOOL = "apply_rulings_2026_12_05b.py"
WHY = "ruling of 2026-12-05"
CA_CRAWL = "central-america/central-america-2006/website/2026-09-05-wayback-714d9593"
CA_NAMES = ["Encrypting Passwords", "Football Foundation (FOFO)", "Similar Structures",
            "Medium Size Summations (R2D2)", "The Inheritance", "The Explorer"]
SPOJ = ["LOTERIA", "RAPREGUI", "JUKEBOX", "MAPABOLH", "CEBOLA", "ODDOREVE", "POWERGEN", "RELATORI", "RTURCA"]
REMOVE = [("swerc-2022", "https://www.acmicpc.net/category/detail/3100"),
          ("socal-2000", "http://socalcontest.org/current/index.shtml"),
          ("south-pacific-division-2024", "https://sppcontests.org/archive/"),
          ("bolivia-national-2024", "https://clist.by/standings/2024-2025-icpc-bolivia-pre-national-contest-53746608/")]
NEERC = [  # url, contest, crawl dir (archive-relative)
    ("http://neerc.ifmo.ru/archive/2004/ural/standings.html", "urals-2004", "armenia/armenia-2004/website/2026-09-05-wayback-88d7fcfd"),
    ("http://neerc.ifmo.ru/archive/2011/east-siberian/standings.html", "east-siberia-2011", "armenia/armenia-2010/website/2026-09-03-wayback-88d7fcfd"),
    ("http://neerc.ifmo.ru/archive/2014/far-eastern/standings.html", "far-east-russia-2014", "armenia/armenia-2013/website/2026-09-05-wayback-88d7fcfd"),
    ("http://neerc.ifmo.ru/archive/2014/kyrgyzstan/standings.html", "kyrgyzstan-2014", "armenia/armenia-2013/website/2026-09-05-wayback-88d7fcfd"),
    ("http://neerc.ifmo.ru/archive/2016/central/standings.html", "central-russia-2016", "armenia/armenia-2015/website/2026-09-05-wayback-88d7fcfd"),
    ("http://neerc.ifmo.ru/archive/2017/western/standings.html", "west-neerc-2017", "armenia/armenia-2016/website/2026-09-05-wayback-88d7fcfd"),
    ("http://neerc.ifmo.ru/archive/2025/turkmenistan/standings.html", "turkmenistan-2025", "armenia/armenia-2024/website/2026-09-05-wayback-88d7fcfd"),
    ("http://neerc.ifmo.ru/archive/2025/tajikistan/standings.html", "tajikistan-2025", "armenia/armenia-2024/website/2026-09-05-wayback-88d7fcfd"),
]


def pid(setid, letter, name):
    return "p-" + hashlib.sha1(f"{setid}|{letter}|{name}".encode()).hexdigest()[:8]


def take(c, url):
    s = cat.find_source(c, url)
    if s:
        c["sources"] = [x for x in c["sources"] if x is not s]
    return s


def main() -> int:
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    touched = set()
    removed = json.loads((ROOT / "data" / "removed-sources.json").read_text())

    def gone(cid, url):
        lst = removed.setdefault(cid, [])
        if url not in lst:
            lst.append(url)

    # 4 ---------------------------------------------------------------------------------------
    ca, sa = byid["central-america-2006"], byid["south-america-2006"]
    for code in SPOJ:
        url = f"https://br.spoj.com/problems/{code}/"
        s = take(ca, url)
        if s:
            touched.add(where[ca["id"]])
            gone(ca["id"], url)
            if not cat.find_source(sa, url):
                s.pop("note", None)
                s["note"] = f"moved from central-america-2006, whose own set is another ({WHY})"
                sa.setdefault("sources", []).append(s)
                cat.sort_sources(sa)
                touched.add(where[sa["id"]])
    big_f = ROOT / "problemsets" / "latam-2006.yaml"
    big = yaml.safe_load(big_f.read_text())
    if any(e["contest"] == "central-america-2006" for e in big["contests"]):
        big["contests"] = [e for e in big["contests"] if e["contest"] != "central-america-2006"]
        big["aliases"] = [a for a in big.get("aliases") or [] if a != "central-america-2006"]
        big["provenance"].append(
            f"2026-12-05: central-america-2006 leaves: its own statements (cidi.uaq.mx/acm, Problema1-6.pdf) are six "
            f"other problems ({WHY}, tools/{TOOL})")
        big_f.write_text("# Problem set (DEFINITIONS.md, Problems): holdings, member contests with letter maps, problems.\n"
                         + yaml.dump(big, sort_keys=False, allow_unicode=True, width=110))
    own_f = ROOT / "problemsets" / "central-america-2006.yaml"
    if not own_f.exists():
        rows = [{"id": pid("central-america-2006", str(i), n), "name": n} for i, n in enumerate(CA_NAMES, 1)]
        own = {"id": "central-america-2006", "count": 6,
               "contests": [{"contest": "central-america-2006", "letters": {str(i): r["id"] for i, r in enumerate(rows, 1)}}],
               "problems": rows,
               "provenance": [
                   f"problem names and numbers read from our crawl {CA_CRAWL} (http://cidi.uaq.mx/acm/Problema1.pdf to "
                   "Problema6.pdf, Wayback 2007-02-21), headed '11th México and Central America ACM International Collegiate "
                   f"Programming Contest 2006' (2026-12-05, tools/{TOOL})",
                   f"split from latam-2006, where the merge of 2026-11-12 had placed the contest ({WHY})"]}
        own_f.write_text("# Problem set (DEFINITIONS.md, Problems): holdings, member contests with letter maps, problems.\n"
                         + yaml.dump(own, sort_keys=False, allow_unicode=True, width=110))
    if (ca.get("problems") or {}).get("set") != "central-america-2006":
        ca.setdefault("problems", {})["set"] = "central-america-2006"
        touched.add(where[ca["id"]])

    # 5, 6, 10, 11 ------------------------------------------------------------------------------
    for cid, url in REMOVE:
        if take(byid[cid], url):
            touched.add(where[cid])
        gone(cid, url)

    # 7 ----------------------------------------------------------------------------------------
    t = byid["turkey-2022"]
    for s in t.get("sources") or []:
        if "online-programming-contest" in s["url"] and s.get("scope") != "qualification round (inzva Online Programming Contest 2022)":
            s["scope"] = "qualification round (inzva Online Programming Contest 2022)"
            touched.add(where[t["id"]])
    if not t.get("date"):
        t["date"] = "2022-09-17"
        t.setdefault("provenance", []).append(
            "date 2022-09-17 from ITU's announcements of inzva's Turkey Programming Contest 2022 (two rounds, 17-18 "
            "September, Beykoz Kundura; qualification round: algoleague 'online-programming-contest-2022'), an "
            f"announcement, not confirmed ({WHY})")
        touched.add(where[t["id"]])

    # philippines-national-2014 ---------------------------------------------------------------
    p = byid["philippines-national-2014"]
    s = cat.find_source(p, "https://theguidon.com/2014/11/progvar-teams-nab-top-spots-national-competition/")
    if s and s["roles"] != ["report"]:
        s["roles"] = ["report"]
        s["scope"] = s.get("scope") or "one university's placings"
        touched.add(where[p["id"]])

    # NEERC standings pages -----------------------------------------------------------------------
    for url, cid, crawl in NEERC:
        c = byid.get(cid)
        if not c or cat.find_source(c, url):
            continue
        m = json.loads((ARCH / crawl / "site-manifest.json").read_text())["pages"]
        pg = m.get(url) or next(v for k, v in m.items() if norm_key(k) == norm_key(url))
        ts = pg.get("wayback_timestamp")
        body = (ARCH / crawl / "files" / pg["file"]).read_bytes()
        fetch = f"https://web.archive.org/web/{ts}id_/{url}"
        h8 = hashlib.sha256(("wayback:" + fetch).encode()).hexdigest()[:8]
        rel = f"{cid.rsplit('-', 1)[0]}/{cid}/scoreboard/{ts[:8]}-wayback-{h8}"
        dest = ARCH / rel
        if not (dest / "manifest.json").exists():
            dest.mkdir(parents=True, exist_ok=True)
            (dest / "standings.html").write_bytes(body)
            (dest / "manifest.json").write_text(json.dumps({
                "schema_version": 1, "contest": cid, "artifact": "scoreboard", "url": url, "fetch_url": fetch,
                "final_url": fetch, "source": "wayback", "fetched": "2026-12-05T00:00:00+00:00", "http_status": 200,
                "content_file": "standings.html", "content_type": "text/html", "size": len(body),
                "sha256": hashlib.sha256(body).hexdigest(), "tool": TOOL, "content_caveat": None,
                "wayback_url": f"https://web.archive.org/web/{ts}/{url}", "wayback_timestamp": ts,
                "copied_from": f"{crawl}/files/{pg['file']}", "assets": []}, indent=1) + "\n")
        s, _ = cat.add_source(c, url, "scoreboard",
                              note=f"standings page inside the NEERC archive crawl; not read yet ({WHY})")
        s["as_of"] = ts
        cat.add_archived(s, rel + "/standings.html")
        touched.add(where[cid])

    (ROOT / "data" / "removed-sources.json").write_text(json.dumps(removed, indent=1, ensure_ascii=False) + "\n")
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], TOOL)
    print("series written:", sorted(touched))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
