# The ICPC history project's corrections, 2026-12-10

Their list `FOR-THE-CATALOGUE.md` (36 items, from their conflicts pass over our scan of 2026-12-09/10), checked and applied
by `tools/apply_history_corrections_2026_12_10.py`; what changed per contest is in `data/history-corrections-2026-12-10.json`.

**Checked.** Every cited file exists in `~/Claude/icpc-history/archive`, and the quoted words are in it: the three ACM
rosters (R92, R93, R94), Poucher's 1990 report (the twelve regionals add up to 459 teams, as they say), the CACM programme
("is to be held Tuesday", "5:00 PM Scholastic Programming Contest"), *Felix* 728 ("the team which came eleventh in last
year's world final", read from the PDF), the *Daily Nebraskan* (24 teams), Verhoeff's 1989 call ("7th", "Saturday December
2nd, 1989"), the 1993 Swansea call, the 1996-97 ACM regionals page (Kaohsiung, NSYSU), Radev's "PLEASE VERIFY THIS", the 1994
annual report, the GIKI report (Dhaka, Gwalior-Pune, Topi), sppcontests.org 2024 (UNSW Sydney), the Furon and Verhoeff
emails. Page 12 of our copy of the 1982 booklet does carry the hand-written "not used" on problem 8. Every "Theirs" matched
the catalogue, except where noted below.

**How it was recorded.** Dates and sites from a roster are the planned ones, so each says the contest day (or place) is not
confirmed. Documents with an address became `report` sources; the Bills Archive report and the two emails have no address
and are named in provenance only (provenance is not published). Regional contest directors and team counts have no field,
so they went into `notes`. 31 location nodes added (cities with GeoNames ids where the gazetteer has them).

## Applied

| Item | Change |
|---|---|
| 1 | wf-1985 date 1985-03-13 → **1985-03-12**; CACM programme added as a source |
| 2 | wf-1985: *Felix* 728 added as a source (Imperial College London 11th) |
| 3 | wf-1982 set: problem 8 moved to `unused`, count 8 → 6, letter 8 dropped |
| 4 | wf-1983: "24 teams" in notes; *Daily Nebraskan* and *Daily Bruin* added as sources (venue was already Melbourne, FL) |
| 6 | wf-1990: note on the Baylor page headed "1991" that lists the 1990 order |
| 8 | wf-1995: HQ's 1995 Final Report added as a source (the catalogue never used Radev's 39/760) |
| 9 | DEFINITIONS.md: wf-2022 in Luxor on 2024-04-18 (the series file was right) |
| 10 | new contests **nena-1989, gny-1989, ncna-1989, pacnw-1989** (season 1990, parent wf-1990, chains rewired); ecna-1989, seusa-1989, scusa-1989, rmc-1989, socal-1989 (UNLV, was "San Diego State"), erc-1989 filled from CR90 |
| 11 | R92 dates, sites and directors for ecna, gny, mausa, mcpc, rmc (Metro State dropped as a site), ncna, nena, pacnw, scusa, seusa, socal 1992 |
| 12 | R93: ecna-1993 day confirmed; scusa-1993 → Texas Tech, 1993-11-13 (TAMU dropped); seusa, socal (Cal Poly SLO), mcpc, rmc (Utah State + Calgary), ncna, gny, mausa 1993 |
| 13 | R94: directors for all regions; seusa-1994 second source; nena-1994 adds Westfield State/WNEC; pacnw-1994 adds University of Washington |
| 14 | nac-2020 date 2020-02-23 → **2020-02-22** |
| 15 | socal-1979 → CSUN; also socal-1980 → CSUN, 1980-11-16 (same *Sundial* page, not confirmed) |
| 16 | socal-1984…1987: Furon's recollection in provenance only; no host set, since he does not say which years were where |
| 17 | seusa-1995 → University of South Alabama, Mobile (vanb list; Mercer had no source) |
| 19-22 | seerc-1992 (Varna, 1992-10-07 by the span rule), werc-1992 (Ghent University, director), werc-1993, nwerc/swerc/seerc-1994 directors |
| 23-24 | erc-1983…1987: Verhoeff's recollection in provenance; erc-1986 → London; erc-1983 proof of being the 1st |
| 25 | erc-1988: "24 teams" in notes |
| 26 | erc-1989 date 1989-11-10 → **1989-12-02**, site TU/e |
| 27 | nkp-1991: the selection-role evidence in provenance |
| 28 | taiwan-1996 → National Sun Yat-Sen University, Kaohsiung |
| 29 | taiwan-1994: HKUST, not HKU, in provenance |
| 30 | Far East directors (C. J. Hwang) on taiwan-1992…1994 |
| 31 | awc-2021 → Dhaka, Gwalior, Pune, Topi (GIKI); the stale Kolkata site moved to GIKI |
| 32-34 | south-pacific-1992, 1993 dates and sites; 1994 three more sites; 2024 location → UNSW Sydney |
| 35 | CMS 924, 1470, 1834 (Campeche): `camp` → `minor` |
| 36 | CMS 5861, 7535 (Algo Queen 2023, 2024): `challenge` → `special`, family girls-special |

## Not applied

- **5, 7** — full Finals standings and season sizes: the catalogue has no field for them. The Furon scoreboards and CR90
  belong in the standings data when that exists.
- **10, Allegheny and Capital** — separate regionals in fall 1989 (Monmouth College, Nov 11, 20 teams; Old Dominion, Nov 4,
  13 teams), combined in 1991-92, replaced by Mid-Atlantic in 1992. Adding them needs a ruling on series (two new series,
  or contests in `mausa` under another name).
- **11, nena-1992 preliminaries** (17 Oct 1992 at Providence College, SUNY Albany, SUNY Oswego): by "rounds are contests"
  these are contests of their own; noted on nena-1992 but not created.
- **18** — the 158 contests from the inventory already say "from icpc-history master_contests (family ruling 2026-09-04)"
  in `notes`. None of the listed inventory errors are in the catalogue (WF dates 2002-2023, nwerc-2005, neerc-2001,
  south-america-south-2021, kanpur-2022, south-america-north-2011, taiwan-2008 all differ from the inventory's wrong values).
- **22, data/research-round9-findings.json** still says "1995 was the first NWERC": a record of past research, left as is.
- **30, structure** — HQ's 1994 report counts Taiwan and Hong Kong as separate regionals in 1993-94. Whether that means a
  Hong Kong regional is missing is a ruling.
- **31, awc-2022 and awc-2023** — they say they did not check these, so neither did we.
- **3, the problem repo** — `icpc-problem-archive/wf-1982`'s status.yaml still needs problem 8 under `unused-problems`.
- **socal-1989** — the CMS's one site ("The California State University", at country level) is still on record beside UNLV.

Sharing: the Bills Archive report is cited by path in provenance only; they ask that its wider sharing be cleared with
Fredrik.
