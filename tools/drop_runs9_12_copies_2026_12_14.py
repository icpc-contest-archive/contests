#!/usr/bin/env python3
"""Catalogue side of the copies description rounds 9 to 12 (data/describe/run9..run12-2026-12-12) found not the document
(65) or another contest's (30; 3 more could not tell), dealt with in the archive on 2026-12-14 as round 8's were
(Fredrik 2026-12-06: a source that is empty or does not hold what it claims is dropped or reclassified; 2026-12-10:
copies that are not the document "should be dropped completely"; 2026-12-11: copies holding an HTML page instead of the
document are dropped; 2026-12-12: sources that are another contest's, "Update as you indicate": moved to the contest
whose document the copy is when that contest is in the catalogue, with as_of the snapshot that shows it, else dropped
and listed in data/removed-sources.json; 2026-12-12: sources that can never get a useful copy go). The rows are
../_describe/followup-runs9-12/wrong-copies.json; what was done to each copy, with the Wayback CDX behind every
decision, is ../archive/reports/runs9-12-useless-copies-2026-12-14.json.

- The 27 website copies were emptied into the host crawls (trim_host_crawls.py 1.2's emptying, `emptied` with read
  run9..run12-2026-12-12). The catalogue does not list website copies (data/website-index.json does: rebuild it with
  tools/index_websites.py).
- 58 single copies left the archive and ../archive/index.json (moved to ../_to_delete/archive/, recoverable): bot-check
  pages, script shells (Spotboard, XCPCIO, zibada, Algotester, algoleague, React), framesets without their frames, the
  Wayback toolbar, CodeChef's "problem contest relation node" pages, ICPCWiki pages saved as .zip/.pdf, LinkedIn's
  sign-up page, and three copies that are byte-identical to another contest's own copy (ncna-2000, ncna-2003,
  south-russia-2024). Each is taken out of `archived`; an `as_of` naming its snapshot goes (DROPPED).
- 10 copies moved with their source to the contest whose document they are (COPY_MOVES; manifests say moved_from):
  beijing-2002 -> beijing-2003, coimbatore-2005 -> wf-2005 (2), japan-2016 -> japan-domestic-2016 (2 copies of one
  page), kanpur-2022 -> kanpur-2023 (2), jakarta-2013 -> indonesia-national-2013 (2 copies of one page); nwerc-2009's
  2011-09-25 copy of https://nwerc.eu/ (the NWERC 2011 front page) went to nwerc-2011, whose http://www.nwerc.eu/
  source it is (nwerc-2009 keeps its source and its 2009 snapshot).
- Sources moved (MOVES): the ones above, and the website sources far-east-russia-2010 -> far-east-russia-2011,
  west-neerc-2010 -> west-neerc-2009, saudi-arabia-2023 -> saudi-arabia-2022 (2); their cited pages are queued for the
  new contest in ../archive/site-queue-snapshots-2026-12-14.json.
- Sources dropped (DROP): another contest's, where the contest whose page it is already cites the address and no
  snapshot can show this one (mausa, nena, nena-atlantic, nena-west, west-siberia, ncna, south-russia), and addresses
  that can never get a useful copy (no snapshot of the time, or a frameset whose frames the Wayback Machine never took).
- nena-east-2017's as_of 20240303220247 named the dropped copy's snapshot (the BOSPRE 2019 page) and becomes
  20180122135954, the snapshot of the copy the earlier reading confirmed; nena-east-2019's source gets as_of
  20191120214329, the snapshot holding the same bytes as that 2019 page.

Every source that leaves a contest is listed in data/removed-sources.json, so tools/enrich_from_archive.py never makes
it again (a source that came to a contest is never listed as taken off it); a moved source's filed description moves
with it (data/source-descriptions). One provenance line per contest.

Rows not acted on (listed in the report): gran-premio-mexico-2015, gran-premio-mexico-2018 and niger-2016 (cannot
tell), romania-2014 (medium: infoarena's ONIS 2014 ranking).

Dry run by default (prints the diffs); --write applies. Idempotent.
Usage: python3 tools/drop_runs9_12_copies_2026_12_14.py [--write]"""
from __future__ import annotations

import argparse
import difflib
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from apply_facts_run7_2026_12_11 import add_line  # noqa: E402
from describe_apply import Lit, _Dumper  # noqa: E402
from resources import norm_key  # noqa: E402

TOOL = "drop_runs9_12_copies_2026_12_14.py"
TAIL = "(description rounds 9 to 12, 2026-12-12; Fredrik's rulings of 2026-12-06 to 2026-12-12, applied 2026-12-14)"
DESC_HEAD = ("# Written by tools/describe_apply.py from readings of the copies we hold. "
             "See README.md in data/source-descriptions.")

DROPPED = {  # copy dropped from the archive -> (contest it was filed under, address, snapshot or None for a live copy)
    'amritapuri/amritapuri-2019/judge-codechef/20200808-wayback-09f2b4ca': ('amritapuri-2019', 'https://www.codechef.com/problems/MOBCNT', '20200808030804'),
    'bapc-prelims/bapc-prelims-2020/scoreboard/20211011-wayback-a9eff14c': ('bapc-prelims-2020', 'https://2020.bapc.eu/scoreboard-preliminaries', '20211011125502'),
    'cerc/cerc-2002/scoreboard/2026-04-16-archive': ('cerc-2002', 'http://cepc.mimuw.edu.pl/', '20030327162528'),
    'cerc/cerc-2003/scoreboard/2026-04-16-archive': ('cerc-2003', 'http://cepc.mimuw.edu.pl/', '20040402131539'),
    'dhaka/dhaka-2014/problemset/20240810-wayback-49c351b6': ('dhaka-2014', 'https://icpc.bubt.edu.bd/2014/ACM-ICPC%202014%20Document/Final_problem_set.pdf', '20240810183044'),
    'dhaka/dhaka-2014/standings/20221206-wayback-b81beb39': ('dhaka-2014', 'http://www.icpc.bubt.edu.bd/2014/?icpcpg=onSitStndng', '20221206180848'),
    'ecna/ecna-2014/scoreboard/20240714-wayback-b76216d4': ('ecna-2014', 'https://icpc-ecna.ysu.edu/PastResults/2014/scoreboard.html', '20240714044559'),
    'ecna/ecna-2020/standings/20210417-wayback-82d50d9b': ('ecna-2020', 'http://icpc-ecna.ysu.edu/scoreboard.html', '20210417135743'),
    'far-east-russia/far-east-russia-2013/scoreboard/20230330-wayback-63bdea8c': ('far-east-russia-2013', 'https://imcs.dvfu.ru/cats/rank_table_content?cache=1;cid=904847;clist=904847;hide_ooc=1;hide_virtual=1;sid=', '20230330030725'),
    'kanpur/kanpur-2019/judge-codechef/20200808-wayback-4aa449ab': ('kanpur-2019', 'https://www.codechef.com/problems/KPRB', '20200808021628'),
    'kanpur/kanpur-2019/judge-codechef/20200808-wayback-af311e4e': ('kanpur-2019', 'https://www.codechef.com/problems/BEAUAR', '20200808023328'),
    'kanpur/kanpur-2019/judge-codechef/20200808-wayback-b2e748a3': ('kanpur-2019', 'https://www.codechef.com/problems/LNDNCK', '20200808041923'),
    'kanpur/kanpur-2019/judge-codechef/20200808-wayback-e378d019': ('kanpur-2019', 'https://www.codechef.com/problems/MINDIST', '20200808023847'),
    'kanpur/kanpur-2019/judge-codechef/20200814-wayback-09eb2d0a': ('kanpur-2019', 'https://www.codechef.com/problems/WALK4', '20200814174931'),
    'kanpur/kanpur-2019/judge-codechef/20200814-wayback-5f884d38': ('kanpur-2019', 'https://www.codechef.com/problems/GVAWAY', '20200814183544'),
    'kanpur/kanpur-2019/judge-codechef/20200814-wayback-7be93669': ('kanpur-2019', 'https://www.codechef.com/problems/FCIPL', '20200814183806'),
    'kanpur/kanpur-2019/judge-codechef/20200814-wayback-8b790776': ('kanpur-2019', 'https://www.codechef.com/problems/ARRQRY', '20200814164017'),
    'kanpur/kanpur-2019/judge-codechef/20210121-wayback-f4aa6f58': ('kanpur-2019', 'https://www.codechef.com/problems/WGTNKLC', '20210121013935'),
    'kanpur/kanpur-2019/judge-codechef/20210228-wayback-b503440d': ('kanpur-2019', 'https://www.codechef.com/problems/PRMPRT', '20210228073122'),
    'korea/korea-2000/web/20000930-wayback-067f5604': ('korea-2000', 'http://cs.kaist.ac.kr/~acmicpc/', '20000930044741'),
    'korea/korea-2002/problemset/20121203-wayback-ea0dac72': ('korea-2002', 'http://icpc.baylor.edu/past/icpc2003/regionals/Reports/cs.kaist.ac.kr/_acmicpc/Problems/2002Problems.zip', '20121203074247'),
    'korea/korea-2016/scoreboard/20241103-wayback-1c182977': ('korea-2016', 'https://icpckorea.org/2016/REGIONAL/scoreboard.html', '20241103113049'),
    'korea/korea-2017/standings/20220808-wayback-6839f8c6': ('korea-2017', 'http://icpckorea.org/2017/regional/scoreboard', '20220808232939'),
    'korea/korea-2018/standings/20221005-wayback-631a9773': ('korea-2018', 'http://icpckorea.org/2018/regional/scoreboard/', '20221005085106'),
    'korea/korea-2019/standings/20231005-wayback-034af141': ('korea-2019', 'http://icpckorea.org/2019/regional/scoreboard/', '20231005002402'),
    'korea/korea-2020/scoreboard/20201114-wayback-29d5a669': ('korea-2020', 'http://static.icpckorea.net/2020/scoreboard_terpin/', '20201114030147'),
    'korea/korea-2021/scoreboard/20211114-wayback-2d0850b6': ('korea-2021', 'http://static.icpckorea.net/2021/scoreboard_regional/', '20211114024855'),
    'korea/korea-2022/scoreboard/20221129-wayback-2a7b71ed': ('korea-2022', 'http://static.icpckorea.net/20221119/scoreboard/', '20221129011858'),
    'korea/korea-2023/scoreboard/20240305-wayback-4fc2ba93': ('korea-2023', 'http://static.icpckorea.net/2023/regional/scoreboard/', '20240305080611'),
    'korea/korea-2024/scoreboard/20241123-wayback-404d5d79': ('korea-2024', 'http://static.icpckorea.net/2024/regional/scoreboard/', '20241123040445'),
    'korea/korea-2025/scoreboard/20260121-wayback-4d16322f': ('korea-2025', 'http://static.icpckorea.net/2025/regional/scoreboard/', '20260121215406'),
    'kuala-lumpur/kuala-lumpur-2008/scoreboard/20081218-wayback-6dfe1294': ('kuala-lumpur-2008', 'http://iiu.edu.my/acmicpc/upload/html/index.html', '20081218063929'),
    'kuala-lumpur/kuala-lumpur-2010/standings/20121120-wayback-f4b31819': ('kuala-lumpur-2010', 'http://www.iium.edu.my/acmicpc/upload/html/', '20121120145323'),
    'kuala-lumpur/kuala-lumpur-2011/standings/20121130-wayback-fa20ebdb': ('kuala-lumpur-2011', 'http://www.iium.edu.my/acmicpc/html/', '20121130101939'),
    'nanjing/nanjing-2026/scoreboard/20261113-wayback-bb0d7647': ('nanjing-2026', 'https://board.xcpcio.com/icpc/51st/nanjing', '20261113155341'),
    'ncna/ncna-2000/scoreboard/2026-09-01-wayback-85baeffa': ('ncna-2000', 'http://cs.unomaha.edu/~acmregn/rankorder.html', '20091105132533'),
    'ncna/ncna-2003/scoreboard/2026-09-01-wayback-f83665de': ('ncna-2003', 'http://cs.unomaha.edu/~acmregn/rankorder.html', '20041208164033'),
    'nena-atlantic/nena-atlantic-2005/problemset/20231113-wayback-88fc548b': ('nena-atlantic-2005', 'https://scienceatlantic.ca/wp/site/wp-content/uploads/2014/07/Problems05.pdf', '20231113062137'),
    'nena-east/nena-east-2017/external-standings/2026-04-15-external': ('nena-east-2017', 'http://hc3.seas.harvard.edu/hc3/bospre', '20240303220247'),
    'nwerc/nwerc-2004/scoreboard/20180128-wayback-ff983158': ('nwerc-2004', 'https://fileadmin.cs.lth.se/contest/nwerc/', '20180128043741'),
    'oman/oman-2023/report/20261116-live-c7e057d3': ('oman-2023', 'https://www.linkedin.com/posts/mahmood-al-dhahli-9873a8278_icpc-icpc2023-ocpc2023-activity-7128764918572474369-B3E7', None),
    'pakistan/pakistan-2016/standings/20201009-wayback-bdd3a79b': ('pakistan-2016', 'https://sites.google.com/site/icpclahore/', '20201009195158'),
    'poland/poland-2017/scoreboard/20220425-wayback-0394e858': ('poland-2017', 'http://amppz.ii.uni.wroc.pl/2017/', '20220425081427'),
    'seusa/seusa-2002/problem/20121203-wayback-398d08be': ('seusa-2002', 'http://icpc.baylor.edu/past/icpc2003/Regionals/Reports/faculty.erau.edu/collinsj/abba.pdf', '20121203072129'),
    'seusa/seusa-2002/problem/20121203-wayback-674fa063': ('seusa-2002', 'http://icpc.baylor.edu/past/icpc2003/Regionals/Reports/faculty.erau.edu/collinsj/Bridge.pdf', '20121203072130'),
    'seusa/seusa-2002/problem/20121203-wayback-c2dc7537': ('seusa-2002', 'http://icpc.baylor.edu/past/icpc2003/Regionals/Reports/faculty.erau.edu/collinsj/Champion.pdf', '20121203072145'),
    'singapore/singapore-2000/web/20001109-wayback-63e7a373': ('singapore-2000', 'http://www.ntu.edu.sg/acm/', '20001109193600'),
    'south-russia/south-russia-2024/scoreboard/20260121-wayback-78dc64bb': ('south-russia-2024', 'https://contest.sgu.ru/monitor/1', '20260121222301'),
    'turkey/turkey-2020/scoreboard/20201212-wayback-dcd9ae09': ('turkey-2020', 'https://algotester.com/en/Contest/ViewScoreboard/60345', '20201212092127'),
    'turkey/turkey-2020/scoreboard/20201226-wayback-61e46e33': ('turkey-2020', 'https://algotester.com/en/Contest/ViewScoreboard/60350', '20201226094620'),
    'turkey/turkey-2023/scoreboard/20240503-wayback-dfd566a9': ('turkey-2023', 'https://www.algoleague.com/contest/online-programming-contest-2023/leaderboard', '20240503024352'),
    'ukraine/ukraine-2025/standings/20260124-wayback-03377d25': ('ukraine-2025', 'https://icpc2025.algotester.com/uk/Contest/ViewScoreboard/30022', '20260124080330'),
    'ukraine/ukraine-2025/standings/20260124-wayback-0ddb9c0b': ('ukraine-2025', 'https://icpc2025.algotester.com/uk/Contest/ViewScoreboard/10014?showUnofficial=False', '20260124085856'),
    'ukraine/ukraine-2025/standings/20260613-wayback-1c9ce71d': ('ukraine-2025', 'https://icpc2025.algotester.com/uk/Contest/ViewScoreboard/20019?showUnofficial=False', '20260613153104'),
    'wf/wf-2010/scoreboard/20230325-wayback-04aa18ee': ('wf-2010', 'https://zibada.guru/finals/2010/', '20230325011238'),
    'wf/wf-2011/scoreboard/20230325-wayback-1d3c8cbd': ('wf-2011', 'https://zibada.guru/finals/2011/', '20230325011238'),
    'wf/wf-2012/scoreboard/20230325-wayback-7ee29f7b': ('wf-2012', 'https://zibada.guru/finals/2012/', '20230325011238'),
    'wf/wf-2017/scoreboard/20230325-wayback-a19724d2': ('wf-2017', 'https://zibada.guru/finals/2017/', '20230325011238'),
}

COPY_MOVES = {  # copy moved in the archive: old directory -> new directory
    "beijing/beijing-2002/report/20040423-wayback-32325ba8": "beijing/beijing-2003/report/20040423-wayback-32325ba8",
    "coimbatore/coimbatore-2005/report/20060125-wayback-e7aa6447": "wf/wf-2005/report/20060125-wayback-e7aa6447",
    "coimbatore/coimbatore-2005/report/20060125-wayback-553efcff": "wf/wf-2005/report/20060125-wayback-553efcff",
    "japan/japan-2016/rankings/20250803-wayback-401624dc":
        "japan-domestic/japan-domestic-2016/rankings/20250803-wayback-401624dc",
    "japan/japan-2016/rankings/20261115-live-c214112a": "japan-domestic/japan-domestic-2016/rankings/20261115-live-c214112a",
    "kanpur/kanpur-2022/report/20231209-wayback-0c95642b": "kanpur/kanpur-2023/report/20231209-wayback-0c95642b",
    "kanpur/kanpur-2022/report/20231209-wayback-8eb26320": "kanpur/kanpur-2023/report/20231209-wayback-8eb26320",
    "jakarta/jakarta-2013/rankings/20240303-wayback-4cdc9571":
        "indonesia-national/indonesia-national-2013/rankings/20240303-wayback-4cdc9571",
    "jakarta/jakarta-2013/rankings/20261115-live-061dda97":
        "indonesia-national/indonesia-national-2013/rankings/20261115-live-061dda97",
    "nwerc/nwerc-2009/standings/20110925-wayback-0321c0fc": "nwerc/nwerc-2011/standings/20110925-wayback-0321c0fc",
}
COPY_FILE = {  # the document file of each moved copy
    "beijing/beijing-2003/report/20040423-wayback-32325ba8": "report.doc",
    "wf/wf-2005/report/20060125-wayback-e7aa6447": "IBMPressRelease.pdf",
    "wf/wf-2005/report/20060125-wayback-553efcff": "FactSheet.pdf",
    "kanpur/kanpur-2023/report/20231209-wayback-0c95642b": "HowtoReach_Kanpur.pdf",
    "kanpur/kanpur-2023/report/20231209-wayback-8eb26320": "ProgramSchedule_Kanpur.pdf",
    "nwerc/nwerc-2011/standings/20110925-wayback-0321c0fc": "page.html",
}

TSINGHUA = "http://www.acm.tsinghua.edu.cn/report.doc"
IBM = "http://www.amrita.edu/icpc/downloads/IBMPressRelease.pdf"
FACT = "http://www.amrita.edu/icpc/downloads/FactSheet.pdf"
JPDOM = "https://icpc.jp/2016/domestic/results/"
KREACH = "https://kanpur.indiaicpc.in/HowtoReach_Kanpur.pdf"
KSCHED = "https://kanpur.indiaicpc.in/ProgramSchedule_Kanpur.pdf"
INC50 = "https://competition.binus.ac.id/icpc2013/index/top50inc"
DVGU = "http://imcs.dvgu.ru/acm/"
FPMI = "http://www.fpmi.bsu.by/ru/?guid=12244"
SPA = "https://www.spa.gov.sa/2384689"
MCIT = "https://mcit.gov.sa/en/news/stages-%E2%80%9Csaudi-cpc%E2%80%9D-launched"
RIT, RIT_ = "http://www.cs.rit.edu/~icpc", "http://www.cs.rit.edu/~icpc/"
OSWEGO = "http://www.cs.oswego.edu/~mohammad/contest/"
UNO = "http://cs.unomaha.edu/~acmregn/rankorder.html"
BOSPRE = "http://hc3.seas.harvard.edu/hc3/bospre"

W_SPA = ("the Saudi Press Agency item of 17 September 2022 (21 Safar 1444) on the launch of the first Saudi CPC, 51 teams "
         "of 153 students competing the next day: the 2022 edition")
# (from, to, url, as_of to set or None, why)
MOVES = [
    ("beijing-2002", "beijing-2003", TSINGHUA, None,
     "the Word file 'Result Report' reports the 28th Annual ACM ICPC Asia-Beijing Regional Contest of October 26, 2003 "
     "at Tsinghua University (48 teams from 39 universities); the address has no snapshot before 2004-04-23"),
    ("coimbatore-2005", "wf-2005", IBM, None,
     "IBM's press release of 16 September 2004 announcing the 2004-2005 ICPC season and its World Finals (Shanghai, "
     "April 2005); nothing of the Coimbatore regional (every snapshot, 2006-01 to 2006-06, is the same file)"),
    ("coimbatore-2005", "wf-2005", FACT, None,
     "the ICPC fact sheet of 3 January 2005 ('World Finals Third Edition') on the season and the 2005 World Finals in "
     "Shanghai; nothing of the Coimbatore regional (every snapshot, 2006-01 to 2006-06, is the same file)"),
    ("japan-2016", "japan-domestic-2016", JPDOM, None,
     "the page '順位と結果' (rankings and results) gives the results of the domestic preliminary of 24 June 2016 (346 "
     "ranked teams) and marks the 38 teams selected for the Tsukuba regional"),
    ("kanpur-2022", "kanpur-2023", KREACH, None,
     "a guide headed '2023 Kanpur Site' to CSJM University, warning of the cold in December: the December 2023 "
     "edition's (the 2022 contest ran in April 2023; the address's only snapshot is of 2023-12-09)"),
    ("kanpur-2022", "kanpur-2023", KSCHED, None,
     "the 'Program Schedule (Kanpur)' headed '2023 Kanpur Site' for 22-23 December 2023, the main contest on 23 "
     "December 2023 (the address's only snapshot is of 2023-12-09)"),
    ("jakarta-2013", "indonesia-national-2013", INC50, None,
     "the page 'TOP 50 Indonesia National Contest' ranks the 50 Indonesian teams placed first in the national contest, "
     "who advance to the regional: the national contest's ranking"),
    ("far-east-russia-2010", "far-east-russia-2011", DVGU, "20111124014210",
     "the address (a meta refresh to about.html) as of 2011-11-24 is the subregion's page headed 'Дальневосточный "
     "подрегион, 2011' (Far Eastern subregion, 2011), announcing the quarter-final of 27-30 October 2011; about.html "
     "has no snapshot between 2009-01-30 and 2011-11-24, so none shows 2010"),
    ("west-neerc-2010", "west-neerc-2009", FPMI, "20091111100512",
     "the address's only Wayback snapshot (2009-11-11) is the BSU faculty's page of 'October 13–15, 2009 The XII-th "
     "Western Regional Programming Contest', with its results, problems and photos"),
    ("saudi-arabia-2023", "saudi-arabia-2022", SPA, None, W_SPA),
    ("saudi-arabia-2023", "saudi-arabia-2022", MCIT, None,
     "the ministry's news item 'Stages of “Saudi CPC” launched' is the announcement the Saudi Press Agency carried on "
     f"17 September 2022 ({SPA}): {W_SPA}"),
]


def _nena(year, shows, who):
    return (f"another contest's: the address is a frameset whose contests frame (contests.html) the Wayback Machine took "
            f"on 2006-09-22, 2012-05-03 and 2015-09-10 only; our copy shows {shows} ({who} cites the address) and no "
            f"snapshot shows {year}")


NEVER = "no copy of it as it stood for {} can be had"
DROP = {  # contest -> [(url, why)]
    "amritapuri-2011": [("http://www.amrita.edu/icpc",
                         "every 200 snapshot of the address from 2010-10 to 2011-11 is the same meta refresh to the "
                         "2010 site (icpc.amrita.ac.in/2010), and there is none after it before the next edition; "
                         + NEVER.format(2011))],
    "caribbean-national-2011": [("http://coj.uci.cu/", "the Wayback Machine holds one 200 snapshot of the address, "
                                 "2018-08-24 ('Sitio fuera de servicio temporalmente'); " + NEVER.format(2011))],
    "caribbean-national-2012": [("http://coj.uci.cu/", "the Wayback Machine holds one 200 snapshot of the address, "
                                 "2018-08-24 ('Sitio fuera de servicio temporalmente'); " + NEVER.format(2012))],
    "mausa-2009": [("http://www.radford.edu/~acm/midatl/",
                    "another contest's: the address's snapshots end in January 2009 and show the 2008 contest "
                    "('2008 Contest Date October 25, 2008'; mausa-2008 cites the address); none shows 2009")],
    "mausa-2019": [("http://www.radford.edu/acm/midatl",
                    "another contest's: the address's only Wayback snapshot (2016-10-11) is the 2016 contest's page "
                    "(mausa-2016 cites it)")],
    "nena-2005": [(RIT, "the address's first Wayback snapshot is of 2006-09-22, and its contests frame (contests.html) "
                   "has none before that; " + NEVER.format(2005))],
    "nena-2007": [(RIT, _nena(2007, "the 2006 contests", "nena-2006"))],
    "nena-2008": [(RIT, _nena(2008, "the 2006 contests", "nena-2006"))],
    "nena-2010": [(RIT, _nena(2010, "the 2011 contests", "nena-2011"))],
    "nena-2012": [(RIT, _nena(2012, "the 2011 contests, still listed in May 2012", "nena-2011"))],
    "nena-2013": [(RIT_, _nena(2013, "the 2015 contests", "nena-2015"))],
    "nena-atlantic-2010": [(RIT_, _nena(2010, "the 2011 Northeast contests", "nena-2011"))],
    "nena-west-2010": [(RIT_, "a frameset whose contests frame (contests.html) the Wayback Machine took on 2006-09-22, "
                        "2012-05-03 and 2015-09-10 only; " + NEVER.format(2010))],
    "nena-west-2013": [(OSWEGO, "another contest's: the address's snapshots jump from 2013-05-19 (Fall 2012; "
                        "nena-west-2012 cites the address with that snapshot) to 2015-01-14 (Fall 2014); none shows "
                        "2013")],
    **{f"romania-{y}": [("http://acm.ro/Romania/", "a frameset whose content frames (acm.htm, header.htm, news.htm) "
                         "the Wayback Machine never took; " + NEVER.format(y))] for y in (2010, 2012, 2016)},
    "west-siberia-2002": [("https://neerc.ifmo.ru/subregions/west-siberian.html",
                           "another contest's: the address's first Wayback snapshot (2003-05-11) announces the contest "
                           "of 2003 (west-siberia-2003 cites it with that snapshot); none shows 2002")],
    "mcpc-2021": [("https://na.icpc.global/home/regionals/mid-central/",
                   "the Wayback Machine holds no 200 snapshot of the address (our copy held only the ICPC North "
                   "America umbrella pages of 2021-22); " + NEVER.format("2021-22"))],
    "ncna-2000": [(UNO, "another contest's: the address's 200 snapshots start on 2004-12-08; our copy (2009-11-05) is "
                   "byte-identical to ncna-2009's copy of it; " + NEVER.format(2000))],
    "ncna-2003": [(UNO, "another contest's: the address's 200 snapshots start on 2004-12-08 with the 2004 results "
                   "(appeals by 'Tuesday, November 16th'; byte-identical to ncna-2004's copy); none shows 2003")],
    "south-russia-2024": [("https://contest.sgu.ru/monitor/1",
                           "another contest's: our copy (2026-01-21) is the 2025-2026 monitor, south-russia-2025's, "
                           "which cites the address with that snapshot; the address has no 200 snapshot between the "
                           "2024 contest (2024-11-12) and 2026-01-21")],
    "werc-1993": [("http://www.acm.inf.ethz.ch/SWERCHome.html",
                   "the address's first Wayback snapshot is of 1999-02-24 (our copy held only another page of the "
                   "host, the 1993 East-Central regionals); " + NEVER.format(1993))],
}
AS_OF_SET = [  # (contest, url, old as_of or None, new as_of, provenance line)
    ("nena-east-2017", BOSPRE, "20240303220247", "20180122135954",
     f"{BOSPRE}: as_of 20240303220247 -> 20180122135954: the 2024 snapshot is the BOSPRE 2019 page (our copy of it "
     "was dropped); the 2018-01-22 copy is the BOSPRE 2017 page"),
    ("nena-east-2019", BOSPRE, None, "20191120214329",
     f"{BOSPRE} as of 20191120214329: the BOSPRE 2019 page ('BOSPRE 2019 is over'; the same bytes as nena-east-2017's "
     "dropped copy of the 2024 snapshot); its capture is queued in ../archive/site-queue-snapshots-2026-12-14.json"),
]


def render(sid: str, doc: dict) -> str:
    return cat.HEADER.format(tool=TOOL) + yaml.dump(doc, Dumper=cat.Dumper, sort_keys=False, allow_unicode=True,
                                                    width=100)


def show_diff(name: str, old: str, new: str) -> None:
    for ln in difflib.unified_diff(old.splitlines(), new.splitlines(), name, name, n=0, lineterm=""):
        print("   ", ln)


def under(p: str, dirs) -> str | None:
    return next((d for d in dirs if p == d or p.startswith(d + "/")), None)


def catalogue(where: dict, log: list) -> tuple[set, dict]:
    touched, removed = set(), {}
    lines: dict[str, list[str]] = {}

    def touch(cid):
        touched.add(where[cid][0])

    # 1. copies that left the archive: out of `archived`; an as_of naming the snapshot of one goes, in the source that
    #    listed it or in the contest it was filed under (not elsewhere: south-russia-2025's as_of is its own snapshot)
    for cid, (_sid, c) in where.items():
        for s in cat.sources(c):
            a = cat.archived(s)
            mine = {d for d in (under(p, DROPPED) for p in a) if d} | {
                d for d, (fc, u, _t) in DROPPED.items() if fc == cid and norm_key(u) == norm_key(s["url"])}
            gone_ts = {DROPPED[d][2] for d in mine if DROPPED[d][2] and norm_key(DROPPED[d][1]) == norm_key(s["url"])}
            b = [p for p in a if not under(p, DROPPED)]
            if b != a:
                log.append(f"{cid}: {s['url']}: archived -{len(a) - len(b)} {[p for p in a if p not in b]}")
                if b:
                    s["archived"] = b
                else:
                    s.pop("archived", None)
                touch(cid)
            if s.get("as_of") and str(s["as_of"]) in gone_ts:
                log.append(f"{cid}: {s['url']}: as_of {s['as_of']} goes (our copy of that snapshot is not the document)")
                s.pop("as_of")
                touch(cid)
    # 2. sources that move, with their copies
    for frm, to, url, as_of, why in MOVES:
        _sf, cf = where[frm]
        _st, ct = where[to]
        old = [s for s in cat.sources(cf) if s["url"] == url]
        if old:
            cf["sources"] = [s for s in cf["sources"] if s["url"] != url]
            if not cf["sources"]:
                del cf["sources"]
            removed.setdefault(frm, []).append(url)
            lines.setdefault(frm, []).append(f"{url} moved to {to}: {why}")
            log.append(f"{frm}: drop {url} (moved to {to})")
            touch(frm)
        if cat.find_source(ct, url) is None:
            assert old, f"{url} is in neither {frm} nor {to}"
            s = dict(old[0])
            if as_of:
                s["as_of"] = as_of
            arch = [COPY_MOVES.get(p.rsplit("/", 1)[0], p.rsplit("/", 1)[0]) + "/" + p.rsplit("/", 1)[1]
                    for p in cat.archived(s)]
            for o, n in COPY_MOVES.items():   # a moved copy the source did not list yet
                if n.split("/")[1] == to and o.split("/")[1] == frm and n in COPY_FILE and \
                        not any(p.startswith(n + "/") for p in arch) and _copy_url(n) == url:
                    arch.append(f"{n}/{COPY_FILE[n]}")
            if arch:
                s["archived"] = arch
            s = cat.normalise_source(s)
            lst = ct.setdefault("sources", [])   # where sort_sources() would put it, the others left in place
            rank = cat.RANK[cat.primary_role(s)]
            lst.insert(max([i + 1 for i, x in enumerate(lst) if cat.RANK[cat.primary_role(x)] <= rank] or [0]), s)
            moved_copies = [p for p in arch if under(p, COPY_MOVES.values())]
            add_line(ct, f"{url} is a source here ({', '.join(s['roles'])}), moved from {frm}"
                         + (f" with its {'copy' if len(moved_copies) == 1 else 'copies'}" if moved_copies else "")
                         + f": {why} {TAIL}")
            log.append(f"{to}: add {url} {s['roles']} as_of {s.get('as_of')} archived {arch}")
            touch(to)
    # 3. a moved copy of a source that stays: nwerc-2009's 2011 copy -> nwerc-2011's source
    for o, n in COPY_MOVES.items():
        fo, fn = o.split("/")[1], n.split("/")[1]
        if any(m[0] == fo and m[1] == fn for m in MOVES):
            continue
        for s in cat.sources(where[fo][1]):
            a = cat.archived(s)
            if any(under(p, [o]) for p in a):
                s["archived"] = [p for p in a if not under(p, [o])] or None
                if not s["archived"]:
                    s.pop("archived")
                log.append(f"{fo}: {s['url']}: archived -{o}")
                touch(fo)
        t = cat.find_source(where[fn][1], _copy_url(n))
        assert t is not None, f"{fn} does not cite {_copy_url(n)}"
        if cat.add_archived(t, f"{n}/{COPY_FILE[n]}"):
            add_line(where[fn][1], f"{t['url']}: our copy of the snapshot of 2011-09-25 (the NWERC 2011 front page) "
                                   f"moved here from nwerc-2009, which keeps its own 2009 snapshot {TAIL}")
            log.append(f"{fn}: {t['url']}: archived +{n}/{COPY_FILE[n]}")
            touch(fn)
    # 4. sources that go
    for cid, items in DROP.items():
        _sid, c = where[cid]
        for url, why in items:
            if not [s for s in cat.sources(c) if s["url"] == url]:
                continue
            c["sources"] = [s for s in c["sources"] if s["url"] != url]
            if not c["sources"]:
                del c["sources"]
            removed.setdefault(cid, []).append(url)
            lines.setdefault(cid, []).append(f"{url} is no longer a source: {why}")
            log.append(f"{cid}: drop {url}")
            touch(cid)
    # 5. as_of set
    for cid, url, old, new, line in AS_OF_SET:
        s = cat.find_source(where[cid][1], url)
        assert s is not None, (cid, url)
        if str(s.get("as_of") or "") == new:
            continue
        assert str(s.get("as_of") or "") in (old or "", ""), (cid, s.get("as_of"))   # step 1 may have taken it off
        s["as_of"] = new
        s2 = cat.normalise_source(s)
        s.clear()
        s.update(s2)
        add_line(where[cid][1], f"{line} {TAIL}")
        log.append(f"{cid}: {url}: as_of {old} -> {new}")
        touch(cid)
    for cid, ls in lines.items():
        add_line(where[cid][1], "; ".join(ls) + f" {TAIL}")
    return touched, removed


_URLS = None


def _copy_url(newdir: str) -> str:
    """The address a moved copy was taken of (its manifest in the archive)."""
    global _URLS
    if _URLS is None:
        _URLS = {}
    if newdir not in _URLS:
        mf = ARCH / newdir / "manifest.json"
        if not mf.exists():
            mf = ARCH / next(o for o, n in COPY_MOVES.items() if n == newdir) / "manifest.json"
        _URLS[newdir] = json.loads(mf.read_text())["url"]
    return _URLS[newdir]


def removed_sources(removed: dict) -> tuple[str, str]:
    rp = ROOT / "data" / "removed-sources.json"
    old = rp.read_text()
    rem = json.loads(old)
    assert json.dumps(rem, indent=1, ensure_ascii=False) + "\n" == old, "removed-sources.json is not in its usual form"
    for cid, urls in removed.items():
        lst = rem.setdefault(cid, [])
        for u in urls:
            if u not in lst:
                lst.append(u)
    for _f, to, url, *_ in MOVES:   # a source that came to a contest is never listed as taken off it
        if to in rem and any(norm_key(u) == norm_key(url) for u in rem[to]):
            rem[to] = [u for u in rem[to] if norm_key(u) != norm_key(url)]
    return old, json.dumps(rem, indent=1, ensure_ascii=False) + "\n"


def descriptions(series_of: dict, contests: dict, log: list) -> dict[Path, str]:
    """A moved source's description moves with it (its copy path rewritten); a dropped source's goes."""
    out: dict[Path, str] = {}
    docs: dict[Path, dict] = {}

    def load(cid):
        f = ROOT / "data" / "source-descriptions" / series_of[cid] / f"{cid}.yaml"
        if f not in docs:
            docs[f] = yaml.safe_load(f.read_text()) if f.exists() else {"contest": cid, "sources": []}
        return f, docs[f]

    moving = {(frm, norm_key(url)): to for frm, to, url, *_ in MOVES}
    gone = {(cid, norm_key(u)) for cid, items in DROP.items() for u, _w in items}
    for cid in sorted({m[0] for m in MOVES} | set(DROP)):
        f = ROOT / "data" / "source-descriptions" / series_of[cid] / f"{cid}.yaml"
        if not f.exists():
            continue
        _f, doc = load(cid)
        cited = {norm_key(s["url"]) for s in contests[cid].get("sources") or []}
        keep = []
        for e in doc.get("sources") or []:
            k = norm_key(e["url"])
            to = moving.get((cid, k))
            if (to or (cid, k) in gone) and k not in cited:
                if to:
                    _ft, dt = load(to)
                    e2 = dict(e)
                    d = under(e.get("copy") or "", COPY_MOVES)
                    if d:
                        e2["copy"] = COPY_MOVES[d] + e["copy"][len(d):]
                    if not any(norm_key(x["url"]) == k for x in dt.get("sources") or []):
                        dt.setdefault("sources", []).append(e2)
                        log.append(f"description {cid} -> {to}: {e['url']}")
                else:
                    log.append(f"description dropped {cid}: {e['url']}")
                continue
            keep.append(e)
        if len(keep) != len(doc.get("sources") or []):
            doc["sources"] = keep
    for f, doc in docs.items():
        old = f.read_text() if f.exists() else ""
        for e in doc.get("sources") or []:
            e["description"] = Lit(e["description"])
        head = old.split("\n", 1)[0] if old else DESC_HEAD
        new = head + "\n" + yaml.dump(doc, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=10000)
        if new != old:
            out[f] = new
    return out


def check_archive() -> None:
    """The archive side was done on 2026-12-14; say so if it is undone."""
    idx = json.loads((ARCH / "index.json").read_text()) if (ARCH / "index.json").exists() else {"captures": []}
    paths = [x["path"] for x in idx["captures"]]
    for d in DROPPED:
        if (ARCH / d).exists() or any(p.startswith(d + "/") for p in paths):
            print(f"warning: {d} is still in the archive or archive/index.json")
    for o, n in COPY_MOVES.items():
        if (ARCH / o).exists() or not (ARCH / n).exists():
            print(f"warning: {o} has not moved to {n}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    check_archive()
    series = cat.load_series()
    before = {sid: (ROOT / "series" / f"{sid}.yaml").read_text() for sid in series}
    where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    log: list[str] = []
    touched, removed = catalogue(where, log)
    rem_old, rem_new = removed_sources(removed)
    contests = {cid: c for cid, (_s, c) in where.items()}
    desc = descriptions({cid: s for cid, (s, _c) in where.items()}, contests, log)
    for x in log:
        print(" ", x)
    files = [f"series/{sid}.yaml" for sid in sorted(touched)]
    if rem_new != rem_old:
        files.append("data/removed-sources.json")
    files += [str(f.relative_to(ROOT)) for f in desc]
    if not a.write:
        for sid in sorted(touched):
            show_diff(f"series/{sid}.yaml", before[sid], render(sid, series[sid]))
        show_diff("data/removed-sources.json", rem_old, rem_new)
        for f, new in desc.items():
            show_diff(str(f.relative_to(ROOT)), f.read_text() if f.exists() else "", new)
        print("files:", ", ".join(files) or "none", "(dry run; --write applies)")
        return 0
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], TOOL)
    if rem_new != rem_old:
        (ROOT / "data" / "removed-sources.json").write_text(rem_new)
    for f, new in desc.items():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(new)
    print("written:", ", ".join(files) or "nothing in the contests repo")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
