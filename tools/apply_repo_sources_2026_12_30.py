#!/usr/bin/env python3
"""Sources behind the material Joshua Andersson added to the problem repos on 2026-12-29 (reports/package-pull-2026-12-30.md).

Results, contest pages and reports from the repos' records/, and the organisers' problem sets, test data, solutions and
editorials the packages were made from. An address already cited is left alone. Packs of problem material get `held_in`
(their content is in the problem repo) and are never captured; the queue holds the results and pages, whose copies
archive/tools/capture_urls.py makes. A second run changes nothing.

    python3 tools/apply_repo_sources_2026_12_30.py [--write] [--queue ../archive/topup-repo-results-2026-12-30.json]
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
UNB = "http://www.cs.unb.ca/programmingclub/contests/09022004/"
ACPC = "https://github.com/acpc-global/acpc-archive/releases/download/"
ENS = "the organisers' archive, https://acpc.global/archive/"

# contest, url, roles, as_of (None: live), file in the repo of the same name or (repo, file), note, scope
ROWS = [
    ("alberta-2010", "https://www.andrew.cmu.edu/course/15-295-archive/f10/101016Bboard.html", ["scoreboard"], None, "records/scoreboard.html", "a copy of the final scoreboard on a course page of Carnegie Mellon University", None),
    ("alberta-2010", "http://ugweb.cs.ualberta.ca/~acpc/2010", ["web"], "20111018174823", "records/home.html", None, None),
    ("azerbaijan-qualification-2025", "https://nerc.itmo.ru/archive/2025/azerbaijan/azq-2025.html", ["scoreboard"], None, ("north-russia-qualification-2025", "records/standings-azerbaijan.html"), None, None),
    ("bapc-prelims-2009", "https://chipcie.wisv.ch/archive/2009/dkp/scoreboard.png", ["scoreboard"], None, "records/scoreboard.png", "a picture", "Delft"),
    ("calgary-2009", "http://psc.cpsc.ucalgary.ca/ccpc/2009/", ["web"], "20210101", "records/index.html", None, None),
    ("calgary-2009", "http://psc.cpsc.ucalgary.ca/ccpc/2009/contest/scores.php", ["scoreboard"], "20170926", "records/contest-scores.html", None, None),
    ("cerc-2006", "https://hsin.hr/cepc2006/", ["report"], None, "records/hsin-cepc2006.html", "the Croatian delegation's report, in Croatian: the size of the contest and the results of the Zagreb teams", None),
    ("dkp-2002", "http://www.nkp2002.nl/voorronden/", ["web", "standings"], "20021016025802", ("nkp-preliminary-2002", "records/voorronden.html"), "the page of the preliminary round of 5 October 2002, with the places, problems solved and scores of its five teams", None),
    ("fau-winter-2012", "http://icpc.informatik.uni-erlangen.de/local_winter_2012.php", ["web", "scoreboard"], "20120708203759", "records/local_winter_2012.html", "two tables: all universities, and Erlangen alone", None),
    ("ime-usp-1998", "http://www.ime.usp.br/~cef/IImaratona/", ["web"], None, "records/maratona.html", None, None),
    ("ime-usp-1998", "http://www.ime.usp.br/~cef/IImaratona/m-senior.html", ["standings", "winners"], None, "records/m-senior.html", "the winners by name, the teams by number", "Sênior"),
    ("ime-usp-1998", "http://www.ime.usp.br/~cef/IImaratona/m-junior.html", ["standings", "winners"], None, "records/m-junior.html", "the winners by name, the teams by number", "Júnior"),
    ("ime-usp-1999", "http://www.ime.usp.br/~cef/IIImaratona/m-stand.html", ["standings"], "20080609082125", "records/m-stand.html", None, None),
    ("nerc-online-2020", "https://nerc.itmo.ru/archive/2020/standings-online.html", ["scoreboard"], None, "records/standings.html", None, None),
    ("nkp-2003", "http://ovide.student.utwente.nl/~nkp/index.php", ["web"], "2003", "records/index.html", None, None),
    ("nkp-2003", "http://ovide.student.utwente.nl/~nkp/?subject=uitslag", ["scoreboard"], "2004", "records/uitslag.html", None, None),
    ("north-russia-qualification-2022", "https://nerc.itmo.ru/archive/2022/northern/nwq-2022.html", ["scoreboard"], None, "records/standings.html", None, None),
    ("north-russia-qualification-2025", "https://nerc.itmo.ru/archive/2025/northern/nwq-2025.html", ["scoreboard"], None, "records/standings.html", None, None),
    ("swerc-2004", "http://www.acm.polytechnique.fr/2004/results/index.html", ["frozen_scoreboard"], "20041208222735", "records/results.html", "headed 'Listing freezed at 2004/11/21 15:00'", None),
    ("syria-2018", "https://codeforces.com/blog/entry/63335", ["report"], "201912", "records/codeforces-blog-63335.html", "the organisers' announcement of the gym version: names the setters and testers", None),
    ("tap-2026", "https://codeforces.com/blog/entry/156374", ["report"], None, "records/codeforces-blog-156374.html", "announcement by one of the judges; a comment names the author of each problem", None),
    ("unb-fall-2004", UNB + "summary_div1.html", ["scoreboard"], "200411", "records/scoreboard-division-1.html", None, "Division 1"),
    ("unb-fall-2004", UNB + "summary_div2.html", ["scoreboard"], "200411", "records/scoreboard-division-2.html", None, "Division 2"),
    ("unb-fall-2004", UNB + "contest_div1.html", ["winners", "editorial"], "200411", "editorials/unb-fall-2004-division-1.html", "the winners and the judges' comments on every problem", "Division 1"),
    ("unb-fall-2004", UNB + "contest_div2.html", ["winners", "editorial"], "200411", "editorials/unb-fall-2004-division-2.html", "the winners and the judges' comments on every problem", "Division 2"),
    ("nanjing-2023", "https://sua.ac/wiki/2023-icpc-nanjing/", ["editorial"], None, "editorials/nanjing-2023.pdf", "the problem setters' wiki (SUA Programming Contest Problem Setter Team), in Chinese", None),
    ("qingdao-2018", "https://sua.ac/wiki/2018-icpc-qingdao/", ["editorial"], None, "editorials", "the problem setters' wiki (SUA Programming Contest Problem Setter Team), in Chinese", None),
    ("poland-2024", "https://assets.ucup.ac/tutorials/tutorials-3-24-pl.pdf", ["editorial"], None, "editorials/poland-2024.pdf", "the organisers' solution slides, in Polish, on the Universal Cup's site", None),
    ("south-pacific-central-2019", "https://sppcontests.org/wp-content/uploads/2024/07/2019_archive/2019D_Editorial.pdf", ["editorial"], None, ("south-pacific-divisions-2019", "editorials/south-pacific-divisions-2019.pdf"), None, None),
    ("south-pacific-east-2019", "https://sppcontests.org/wp-content/uploads/2024/07/2019_archive/2019D_Editorial.pdf", ["editorial"], None, ("south-pacific-divisions-2019", "editorials/south-pacific-divisions-2019.pdf"), None, None),
    ("south-pacific-west-2019", "https://sppcontests.org/wp-content/uploads/2024/07/2019_archive/2019D_Editorial.pdf", ["editorial"], None, ("south-pacific-divisions-2019", "editorials/south-pacific-divisions-2019.pdf"), None, None),
    ("pyongyang-2016", "http://www.ryongnamsan.edu.kp/univ/down/inter_21_problems_en.pdf", ["problemset"], "20190108233607", "statements/pyongyang-2016-revised.pdf", "a later edition, made in January 2019: the same twelve problems, lightly reworded", None),
    ("far-east-russia-2002", "https://imcs.dvfu.ru/cats/static/problem_text-cid-524042.html", ["problemset"], None, "statements/far-east-russia-2002.html", "the set as a training contest of 2005 on the organisers' judge", None),
]
# contest, url, contains, note, scope: packs whose content is in the repo of the same name
PACKS = [
    *[(f"acpc-{y}", ACPC + f"io/acpc-{y}-io.zip", ["data"], f"the official tests, answers and checkers; {ENS}{y}", None) for y in (2015, 2016, 2017, 2018, 2020)],
    ("nena-atlantic-2012", "https://scienceatlantic.ca/wp/site/wp-content/uploads/2014/07/data12.zip", ["data"], "the official test data", None),
    ("korea-2021", "https://static.icpckorea.net/2021/data/regional.zip", ["data"], "the official test data and the checker of J", None),
    ("germany-2026", "https://wcm.cpulm.org/contest/gcpc-2026/materials/10/view", ["package"], "the jury's packages with the problem set and the solution slides, linked from https://2026.gcpc.nwerc.eu/materials", None),
    ("rmc-2016", "https://org.coloradomesa.edu/~wmacevoy/rmrc/2016/RMRC2016.zip", ["package"], "the organisers' packages with the problem set and the solution slides", None),
    ("chennai-2024", "https://drive.google.com/drive/folders/130Hq7r3yEWXkpl2UicBzxfz9hGFz49RP", ["solutions"], "the organisers' folder: the editorial and one jury solution per problem; linked from https://codeforces.com/blog/entry/138076", None),
    ("swerc-2025", "https://sdrive.cnrs.fr/s/KF3GqpgrnAHK4yD", ["statement", "data"], "the 'problem instances' linked from https://swerc.eu/2025/", None),
    ("ime-usp-1998", "http://www.ime.usp.br/~cef/IImaratona/prova-junior/prog-testes/", ["data", "solutions"], "the judges' solutions and tests", "Júnior"),
    ("ctu-fee-local-2004", "https://contest.felk.cvut.cz/04fee/solved/", ["statement", "data"], "the page of the problems, with the official inputs and answers", None),
]
STATEMENTS = [(f"acpc-{y}", ACPC + f"problems/acpc-{y}-problems.pdf", ["problemset"], None, f"statements/{f}", f"{n}{ENS}{y}", None)
              for y, f, n in ((2015, "acpc-2015-archive-revision.pdf", "a revised edition; "), (2016, "acpc-2016.pdf", ""), (2017, "acpc-2017.pdf", ""),
                              (2018, "acpc-2018-archive.pdf", ""), (2020, "acpc-2020-archive-revision.pdf", "a revised edition; "))]
ROWS += STATEMENTS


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
    for cid, url, contains, note, scope in PACKS:
        sid, c = where[cid]
        if next((s for s in c.get("sources") or [] if key(s["url"]) == key(url)), None):
            continue
        cat.add_source(c, url, "problemset", contains=contains, note=note, scope=scope, held_in=f"icpc-problem-archive/{cid}")
        added.append((cid, ["problemset"], url, "new pack"))
        touched.add(sid)
    for cid, url, roles, as_of, f, note, scope in ROWS:
        repo, path = f if isinstance(f, tuple) else (cid, f)
        if not (REPOS / repo / path).exists():
            sys.exit(f"not in the repos: {repo}/{path}")
        sid, c = where[cid]
        have = next((s for s in c.get("sources") or [] if key(s["url"]) == key(url)), None)
        ch = False
        for r in roles:
            _, x = cat.add_source(c, have["url"] if have else url, r, **({} if have else {"as_of": as_of, "note": note, "scope": scope, "contains": ["statement"] if r == "problemset" else None}))
            ch |= x
        if ch:
            added.append((cid, roles, url, "role added" if have else "new"))
            touched.add(sid)
        main_role = next((r for r in ("scoreboard", "frozen_scoreboard", "standings", "winners", "report", "web") if r in roles), None)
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
        out.write_text(json.dumps({"generated": "2026-12-30", "queue": items}, ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
