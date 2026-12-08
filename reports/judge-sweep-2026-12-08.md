# Judge sweep, second round — 2026-12-08

Asked: are there judges with ICPC problems beyond the vjudge.net list? Eight candidates were swept:
COJ, MatCom Online Grader, Algotester, CodeMarshal (four the catalogue already cites as contest
sources), DMOJ-UCLV, ZeroJudge, informatics.msk.ru and Hydro. Matching is by title within one judge
contest, by the rule of 2026-11-14 (at least 4 titles, covering at least 60% of the set), with the new
`tools/match_judge_groups.py`. Working files: `_hunt/judge-sweep-2026-12-08/`.

| judge | outcome |
|---|---|
| MatCom Online Grader (Havana) | **Registered** as `matcom`. 300 links in 28 sets. |
| COJ (Caribbean Online Judge, dead) | **Registered** as closed judge `coj`. 41 links in 5 sets, from Wayback snapshots. |
| CodeMarshal (Dhaka, dead) | **Registered** as closed judge `codemarshal` (2026-12-09). 180 links: 8 Dhaka regionals, 10 new problem lists. |
| Algotester (Lviv) | **Registered** as `algotester`. 49 links in 4 sets (SEERC 2024 and 2025, Ukraine 2024 and 2025). |
| ZeroJudge (Taiwan) | **Registered** as `zerojudge`. 13 links in 4 sets. |
| Hydro (hydro.ac) | Not registered: copies of other judges' problems (re-host, decision 47). |
| DMOJ-UCLV (Cuba) | Nothing ICPC. 1,604 problems and 255 contests, all olympiad or training (Cuban OI, USACO, COCI, Copa Regional). |
| informatics.msk.ru | Nothing ICPC. Problem pages name no source; the course catalogue holds school olympiads and team olympiads, no ICPC or NEERC course. |

## MatCom Online Grader

The judge of MatCom (Faculty of Mathematics and Computer Science), University of Havana. Its problem
list (35 pages, 996 problems in 125 contests) names each problem's contest. Matched:

- Latin American regional: south-america-2002, -2003, latam-2004 to latam-2019 (18 sets, every
  problem of each). The Caribbean Finals 2009-2019 share these sets, so they get the links too.
- Caribbean National Contests 2019 and the Caribbean Finals (Qualifier) 2020 and 2021
  (caribbean-national-2019, -2020, -2021; every problem).
- Training contests that reuse other regionals' sets ("MOG Training #1-#7"): kth-2014, kth-2016,
  kth-2017, north-russia-2015, north-russia-2016, swerc-2017, naipc-2018.

A problem's address needs its name after the number (`/problem/9832/breaking-bad/`; without it the
site answers 404), so the links carry it. 8 links opened at random: all answer, titles equal.
Logo: the site's favicon (MOG). List: `data/judge-links-2026-12-08/matcom.txt`.

**The Caribbean Finals (Qualifier) of 2022 to 2026 are now in the catalogue** (Fredrik, 2026-12-08:
"Yes, add the five Caribbean qualifiers 2022–2026 to the catalogue"; each qualifies to the season's
Caribbean Finals, which qualifies to the World Finals). They had been in the triage registry as
`non-mainline` since the rulings of 2026-09-07 (CMS 5535, 7556, 8950, 9402, 9828), with no reason
recorded beyond "registry from 2022". `tools/apply_cfq_2022_2026.py` made caribbean-national-2022 to
-2026 under caribbean-2022 to -2026: name, date and standings address from the CMS record, MatCom's
scoreboard and problem list of the "Real Contest", and a set of its 13 problems with MatCom links.
The sources were captured on 2026-12-09 (`../archive/topup-cfq-2026-12-08.json`: 10 live copies, 6 from the
Wayback Machine; the CMS standings addresses are left to the CMS standings fetch), the states applied,
and the scoreboards baked for the replay site.

Not added: the 2019 ICPC Caribbean Local Contests (11 problems), a round before the national contests.

## COJ

Its 24-hour archive pages name the author, not the source contest, and the snapshots of its contest
pages show no problem list. The Wayback index holds 769 problem pages; 94 of them exist only in a
Spanish or Portuguese version, whose translated titles cannot match. Fredrik ran the fetch on his Mac
(`_hunt/judge-sweep-2026-12-08/coj/fetch_coj_problems.py`). `match_judge_groups.py --runs` grouped by
runs of neighbouring problem numbers (a set's titles within a stretch twice its size). Matched:
caribbean-national-2014 (6 of 10), caribbean-national-2015 (7 of 10), latam-2014 (10 of 11),
nordic-2014 (9 of 11), ctuo-2015 (9 of 10). The match lists were read problem by problem for the two
Caribbean sets. Near misses, short of 60% because the Machine holds only some of each run: cerc-2012
(6 of 11), cerc-2013 (4 of 12) and 18 with 2 or 3. COJ is a closed judge (`tools/add_coj_2026_12_08.py`,
list in `data/judge-links-2026-12-08/coj.json`); each link names its snapshot. No logo survives.

## CodeMarshal (2026-12-09)

The Bangladeshi judge of the Dhaka regional, its online preliminary and the national collegiate contests,
2014-2022. The site does not answer and codemarshal.org now serves unrelated pages. The Wayback Machine
holds the overview page of 399 of its contests (and hardly any problem page); the overview lists each
problem's letter and title. 57 overview pages with ICPC-like names were fetched
(`_hunt/judge-sweep-2026-12-08/codemarshal/`) and matched. `tools/apply_codemarshal_2026_12_09.py`:

- **Regionals**: dhaka-2014 (9 of 10 titles), -2015 (9 of 10), -2017 to -2022 (every problem). Each
  problem gets a CodeMarshal link, and the contest the overview page as a problem-list source. dhaka-2016's
  page was archived empty. A mock contest of 2020 that reuses dhaka-2019's set was not taken.
- **New problem lists** (letters and titles from the overview page): dhaka-preliminary-2014, -2016 to
  -2020, bangladesh-national-2016 (NCPC 2016 at UAP, 12) and -2018 (IUBAT NCPC 2018, 10).
- **dhaka-preliminary-2021 and -2022** (CMS 4833, 5643) left the triage registry for the catalogue by the
  rule that a round enters the catalogue when we hold something of it, each with its problem list.

A problem's link is its contest's overview page as the Machine holds it, with the snapshot, and the
id `contest/letter`. The 18 overview pages are held from the Wayback Machine; the address is dead.
Not taken: Bangladeshi contests outside the catalogue (Daffodil NCPC 2014, NCPC 2017 at CUET, MIST NCPC
2020, the girls' and high-school contests, mocks). Seen: CodeMarshal names its 2019 preliminary
"hosted by Southeast University", archived 19 October 2019, while the catalogue dates
dhaka-preliminary-2019 2019-07-16 from the CMS.

## Read through console scripts in Fredrik's Chrome (2026-12-09)

Algotester, ZeroJudge and Hydro could not be read from here (the archive table is filled in by a script;
the browser pane was refused; a proof-of-work bot check). Fredrik ran one console script per site in his
own Chrome (`_hunt/judge-sweep-2026-12-08/console/`), each saving the problem list as JSON.

- **Algotester**: 1,559 problems in 228 contests. Matched in full: seerc-2024 (13), seerc-2025 (12),
  ukraine-2024 (12, "Ukrainian National Programming Contest 2024 - Stage 2"), ukraine-2025 (12,
  "Першість України з програмування 2025 - 2 етап", the championship's second stage). Near misses are
  training contests ("Old Selection", "LNU Penguins") with 2 or 3 titles: not taken. The links use
  `/en/ArchiveProblem/DisplayWithFile/<id>`, where `/Display/<id>` redirects.
- **ZeroJudge**: the searches ICPC, ACM, NCPC, Regional and 區域賽 (qūyù sài, "regional contest") gave
  64 problems, mostly UVa copies. Each names its reference; taken where the reference names the contest
  and the title is in that set (the rule of the closed judges, decision 47): taiwan-2019 (4 of 13),
  korea-2020 (2), taiwan-ncpc-2012 (6; titles carry an "NCPC PG" prefix), wf-2010 (Sharing Chocolate).
  Three problems of NCPC 2011 (Taiwan) are there too, but taiwan-ncpc-2011 has no problem list.
- **Hydro**: 44,694 problems in its main domain; all but 143 are copies of Luogu, BZOJ, LibreOJ,
  Codeforces, AtCoder and UOJ (`luogu-P1001` and the like). The 143 of its own are templates and
  olympiad tasks; none matched. Not registered.

Logos: Algotester's and ZeroJudge's favicons.

## Not readable from here (2026-12-08)

- **Algotester** fills its archive table from a data address after the page loads; the scripted read of
  that address was refused by the permission check, and the browser pane did not load the site. A
  contest's own problem pages ask for a sign-in. It holds the Ukrainian championship stages, whose
  third stage is SEERC (2025 in Lviv); the archive filters by source ("Першість України з
  програмування 2025 - 1 етап").
- **ZeroJudge** builds its problem list in the browser; the browser pane was refused.
- **Hydro** answers every request with a proof-of-work check.

Console scripts for Fredrik's Chrome, one per site, are in `_hunt/judge-sweep-2026-12-08/console/`;
each downloads the site's problem list as JSON (algotester-archive.json, zerojudge-search.json,
hydro-problems.json) for matching.

## Not done

- The site is rebuilt by Fredrik (the build runs longer than a call here allows).
