# Judge sweep, second round — 2026-12-08

Asked: are there judges with ICPC problems beyond the vjudge.net list? Eight candidates were swept:
COJ, MatCom Online Grader, Algotester, CodeMarshal (four the catalogue already cites as contest
sources), DMOJ-UCLV, ZeroJudge, informatics.msk.ru and Hydro. Matching is by title within one judge
contest, by the rule of 2026-11-14 (at least 4 titles, covering at least 60% of the set), with the new
`tools/match_judge_groups.py`. Working files: `_hunt/judge-sweep-2026-12-08/`.

| judge | outcome |
|---|---|
| MatCom Online Grader (Havana) | **Registered** as `matcom`. 300 links in 28 sets. |
| COJ (Caribbean Online Judge, dead) | Not done yet: the Wayback fetch is too slow from here. Script ready (below). |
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

Found, not in the catalogue (a ruling is wanted):
- **The Caribbean Finals (Qualifier) of 2022, 2023, 2024, 2025 and 2026**, 13 problems each, with
  warm-up rounds. The catalogue has this contest for 2020 and 2021 (caribbean-national-2020, -2021)
  and stops there.
- The 2019 ICPC Caribbean Local Contests (11 problems), a round before the national contests.

## COJ

Its 24-hour archive pages name the author, not the source contest, and the snapshots of its contest
pages show no problem list. The Wayback index holds 769 problem pages (539 with an English version;
the others show translated titles). The fetch takes the English page where there is one and writes
`rows.json`; `match_judge_groups.py --runs` then groups by runs of neighbouring problem numbers, as
the vjudge sweep did for ZOJ. From here the Machine dropped most connections (one page in about ten
seconds), so the fetch is for the Mac.

## Not readable from here

- **Algotester** fills its archive table from a data address after the page loads; the scripted read of
  that address was refused by the permission check, and the browser pane did not load the site. A
  contest's own problem pages ask for a sign-in. It holds the Ukrainian championship stages, whose
  third stage is SEERC (2025 in Lviv); the archive filters by source ("Першість України з
  програмування 2025 - 1 етап").
- **ZeroJudge** builds its problem list in the browser; the browser pane was refused.
- **Hydro** answers every request with a proof-of-work check.

## Not done

The site was not rebuilt (the build runs longer than a call here allows).
