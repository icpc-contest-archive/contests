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
| CodeMarshal (Dhaka, dead) | Not done: the Wayback index did not answer. |
| Algotester (Lviv) | Not done: its problem list is not readable as a page (below). |
| ZeroJudge (Taiwan) | Not done: the list is built in the browser; the browser pane was refused. |
| Hydro (hydro.ac) | Not done: a proof-of-work bot check stands in front of every page. |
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
The sources are queued for capture in `../archive/topup-cfq-2026-12-08.json`.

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

## Not readable from here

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

The site was not rebuilt (the build runs longer than a call here allows).
