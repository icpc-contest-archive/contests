#!/usr/bin/env python3
"""Results that the problem repos hold and the catalogue did not cite (reports/package-pull-2026-12-25.md).

The third batch of web finds (2026-12-23 to 25) went straight into the repos' records/. Each results page,
team list, report and contest page among them becomes a source of its contest; an address already cited is
left alone, also on another host name of the NERC or SEERC site. The copy itself is made by
archive/tools/capture_urls.py: --queue writes the queue. A second run changes nothing.

    python3 tools/apply_repo_results_2026_12_25.py [--write] [--queue ../archive/topup-repo-results-2026-12-25.json]
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = Path(__file__).name
REPOS = Path(os.environ.get("ICPC_PROBLEM_ARCHIVE", Path.home() / "GitHub" / "icpc-problem-archive"))
FL = "http://faculty.fortlewis.edu/SZUECS_L/contest/"
VERD = "the final standings with the time and verdict of every submission; "

# contest, url, roles, as_of (None: live), file in the repo of the same name, note
ROWS = [
    ("calgary-2007", "http://psc.cpsc.ucalgary.ca/ccpc/2007/", ["web"], "20170926", "records/index.html", None),
    ("calgary-2007", "http://psc.cpsc.ucalgary.ca/ccpc/2007/results.html", ["scoreboard"], "20170926", "records/results.html", None),
    ("calgary-2014", "http://psc.cpsc.ucalgary.ca/ccpc/2014/contest/scores.php?guest=yes", ["scoreboard"], "20150126", "records/contest-scores.html", None),
    ("calgary-2016", "http://cpc.cpsc.ucalgary.ca/ccpc/2016/contest/div1/scores.php", ["scoreboard"], None, "records/div1-scores.html", "Division I"),
    ("calgary-2016", "http://cpc.cpsc.ucalgary.ca/ccpc/2016/contest/div2/scores.php", ["scoreboard"], None, "records/div2-scores.html", "Division II"),
    ("central-russia-2014", "http://rgata.ru/arch/acm_info_2014_5.pdf", ["scoreboard"], "20160325", "records/acm_info_2014_5.pdf", None),
    ("cerc-2005", "https://hsin.hr/cepc2005/rezultati.html", ["scoreboard"], None, "records/rezultati.html", "in Croatian, on the site of the Croatian informatics association: the problems each team solved, without times"),
    ("east-siberia-2007", "https://ikit.sfu-kras.ru/sites/default/files/page_files/dokument2007.pdf", ["teams"], None, "records/dokument2007.pdf", None),
    ("east-siberia-2007", "https://ikit.sfu-kras.ru/olimp/acm/2007", ["standings", "teams"], None, "records/page2007.html", None),
    ("east-siberia-2013", "https://ikit.sfu-kras.ru/sites/default/files/page_files/acm_programming_contest_east_siberia_2013.pdf", ["scoreboard"], None, "records/acm_programming_contest_east_siberia_2013.pdf", None),
    ("ecna-1998", "http://plg.uwaterloo.ca/~acm00/regional98/real_score.txt", ["scoreboard"], "20071013", "records/real_score.txt", None),
    ("fau-2003", "http://icpc.informatik.uni-erlangen.de/local_summer_2003.php", ["web", "scoreboard"], "20140301", "records/local_summer_2003.html", None),
    ("ime-usp-2003", "https://users.ime.usp.br/~cef/VIImaratona/result/resultado.html", ["scoreboard"], None, "records/resultado.html", None),
    ("ime-usp-2004", "http://www.ime.usp.br/~cef/VIIImaratona/result/score.html", ["scoreboard"], "20050108193348", "records/score.html", None),
    ("ime-usp-2005", "https://www.ime.usp.br/~cef/IXmaratona/result/score.html", ["scoreboard"], None, "records/score.html", None),
    ("ime-usp-2006", "https://www.ime.usp.br/~cef/Xmaratona/results/report/score.php.html", ["scoreboard"], None, "records/score.php.html", None),
    ("brazil-2020", "https://maratona.sbc.org.br/hist/2020/final20/resultados/reportsbr/BrasilScore.html", ["scoreboard"], None, ("latam-2020", "records/BrasilScore.html"), "the teams of the Brazilian sites"),
    ("moscow-2001", "http://acm.msu.ru/2001/stand_f.html", ["scoreboard"], "200610", "records/standings-final.html", "the final round, on site"),
    ("moscow-2001", "http://acm.msu.ru/2001/stand_if.html", ["scoreboard"], "200610", "records/standings-final-internet.html", "the Internet round held beside the final"),
    ("neerc-1996", "https://neerc.ifmo.ru/archive/1996/results.zip", ["scoreboard"], None, "records/RESENG.TXT", "the final standings in English and Russian, and the course of the contest by team and by time"),
    ("neerc-2004", "https://neerc.ifmo.ru/archive/2004/history/history.rar", ["scoreboard"], None, "records/standings.xml", VERD + "history/standing/standings.xml in the archive"),
    ("neerc-2007", "https://neerc.ifmo.ru/archive/2007/history-neerc-2007.rar", ["scoreboard"], None, "records/standings.xml", VERD + "standings.xml in the archive"),
    ("north-russia-2010", "https://neerc.ifmo.ru/archive/2010/northern/standings.xml", ["scoreboard"], None, "records/standings.xml", VERD + "as XML"),
    ("north-russia-2011", "https://neerc.ifmo.ru/archive/2011/northern/north-2011-log.rar", ["scoreboard"], None, "records/northern-2011.xml", "the contest log: every submission with its time and verdict"),
    ("rmc-1999", FL + "acm99/acm99.html", ["web"], "20001212", "records/acm99.html", None),
    ("rmc-2000", FL + "acm00/acm00.html", ["web"], "20010227", "records/acm00.html", None),
    ("rmc-2000", FL + "acm00/FinalStandings.htm", ["scoreboard"], "20030523", "records/FinalStandings.htm", None),
    ("scusa-2003", "http://acm2003.csc.lsu.edu/results/finals.html", ["standings"], None, "records/finals.html", "includes the teams of coaches"),
    ("seerc-2014", "http://acm.ro/2014/report.htm", ["report"], "20240703", "records/final_report.htm", None),
    ("seerc-2018", "http://acm.ro/2018/report.htm", ["report"], "20240701", "records/final_report.htm", None),
    ("tehran-1999", "https://icpc.sharif.edu/1999/ranking.html", ["standings"], None, "records/ranking.html", None),
    ("tehran-1999", "https://icpc.sharif.edu/1999/home78.html", ["web"], None, "records/home78.html", None),
    ("unb-spring-2004", "http://www.cs.unb.ca/programmingclub/contests/03132004/summary.html", ["scoreboard"], "20040328", "records/summary.html", None),
    ("unb-fall-2010", "http://www.cs.unb.ca/programmingclub/contests/10022010/contest_summary.html", ["report"], "20160726", "records/contest_summary.html", None),
    ("west-neerc-2005", "http://www.fpmi.bsu.by/acmicpc/2005/acmresults.htm", ["scoreboard"], "20061216", "records/acmresults.htm", None),
    ("west-siberia-2006", "http://www.olymp.nstu.ru/results/official.html", ["report"], "20070104", "records/official.html", "the jury's notes on the results"),
]


def key(u: str) -> str:
    u = re.sub(r"^https?://(www\.)?", "", u)
    u = re.sub(r"^(neerc|nerc)\.(ifmo|itmo)\.ru", "nerc.itmo.ru", u).replace("/past/", "/archive/")
    u = re.sub(r"^seerc\.(euc\.)?icpc\.global", "seerc.icpc.global", u)
    return u.rstrip("/").lower()


def main() -> int:
    series = cat.load_series()
    where = {c["id"]: (sid, c) for sid, s in series.items() for c in s["contests"]}
    reg_path = ROOT / "registry" / "non-mainline.yaml"
    raw = reg_path.read_text()
    reg = yaml.safe_load(raw)
    for c in reg["non_mainline_contests"]:
        where.setdefault(c["id"], (None, c))
    touched, added, items = set(), [], []
    for cid, url, roles, as_of, f, note in ROWS:
        repo, path = f if isinstance(f, tuple) else (cid, f)
        if not (REPOS / repo / path).is_file():
            sys.exit(f"not in the repos: {repo}/{path}")
        sid, c = where[cid]
        have = next((s for s in c.get("sources") or [] if key(s["url"]) == key(url)), None)
        ch = False
        for r in roles:
            _, x = cat.add_source(c, have["url"] if have else url, r, **({} if have else {"as_of": as_of, "note": note}))
            ch |= x
        if ch:
            added.append((cid, roles, url, "role added" if have else "new"))
            touched.add(sid)
        main_role = next((r for r in ("scoreboard", "standings", "teams", "report") if r in roles), None)
        if main_role:
            q = {"contest": cid, "kind": main_role, "roles": roles, "url": have["url"] if have else url,
                 "pivot": str(c.get("date") or "").replace("-", "").ljust(8, "0")[:8], "raw_url": have["url"] if have else url}
            items.append(q)
    for a in added:
        print(*a)
    print(f"{len(added)} sources, {len(touched)} files; queue items {len(items)}")
    if "--write" in sys.argv:
        for sid in sorted(t for t in touched if t):
            cat.dump_series(sid, series[sid], TOOL)
        if None in touched:   # the registry is edited in place: only the changed contests' source lists are written
            for cid in sorted({a[0] for a in added if where[a[0]][0] is None}):
                i = raw.index(f"\n- id: {cid}\n") + 1
                j = raw.index("\n  sources:\n", i) + 1
                k = j + len("  sources:\n")
                k += re.match(r"(?:  - .*\n|    .*\n)*", raw[k:]).end()
                if "\n- id: " in raw[i + 1 : j]:
                    sys.exit(f"{cid}: no sources list")
                y = yaml.safe_dump({"sources": where[cid][1]["sources"]}, sort_keys=False, allow_unicode=True, width=100)
                raw = raw[:j] + "".join("  " + ln + "\n" for ln in y.splitlines()) + raw[k:]
            assert yaml.safe_load(raw) == reg
            reg_path.write_text(raw)
    if "--queue" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--queue") + 1])
        out.write_text(json.dumps({"generated": "2026-12-25", "queue": items}, ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
