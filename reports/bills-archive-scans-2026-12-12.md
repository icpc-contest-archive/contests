# The Bills Archive problem-set scans: first pass

Date: 2026-12-12. Fredrik: "Yes. please!" to filing the remaining problem-set scans of Bill Poucher's papers in the
problem archive and listing their problems in the catalogue; and, on Allegheny 1986 and Capital 1988, "we are fairly
certain that they happened, we just don't have **any** data from it". Applied by
`tools/apply_followups_2026_12_12h.py` and `tools/apply_bills_scans_2026_12_12.py`.

The scans are the history project's `sources/bills-archive/lidia-bin-scans/1505_Bin3_Container<X>`. They are not
public, so the catalogue cites them by container name in `provenance` and never as a source address.

## Allegheny 1986 and Capital 1988

Both are entered as contests that ran, with no date, host or result: `allegheny-1986` (parent `wf-1987`) on
Swarthmore's plaque, `capital-1988` (parent `wf-1989`) on the director named in ACM's call of September 1988.

## What was filed: 31 sets with no statement held before

The 67 scans that are or might be problem sets were read page by page (a fresh OCR of each page, and the page images
where the text did not settle it); the other 57 are contracts, letters and minutes by the history project's index. 28 sets went to `statement-only`, two to repos of their own because the scan also holds the judges'
data on paper, and one into an existing repo.

| Set | Problems | Scan | Note |
|---|---|---|---|
| `ncna-1976` | 4 | UU_0001 pp. 1–4 | new contest: Second Annual, Rolla, 17 April 1976 |
| `ncna-1977` | 3 of ? | VV_0001 | new contest: Third Annual, Washington University, 9 April 1977. One page, problems One, Two and Four, untitled |
| `ncna-1978` | 4 of ? | WW_0001, UU_0001 p. 4 | new contest: "5th … 1978". Problem 4 is on the lower half of a 1976 page |
| `socal-1983` | 6 | AAA_0001 pp. 9–18 | five upside-down pages turned |
| `scusa-1986` | 5 | BBB_0001 | |
| `scusa-1989` | 6 | EEE_0001 | region not printed; same layout as the South Central set of 1988 |
| `rmc-1989` | 7 | EEE_0002 | |
| `nena-1989` | 7 | GGG_0003 | "Eastern Site - WNEC", 4 November 1989 |
| `ncna-1989` | 6 | EEE_0004 | repo `ncna-1989`: statement, and the judges' input, output and tips as print-outs in `records/` |
| `ncna-1990` | 7 | FFF_0001 | new contest; repo `ncna-1990`, same shape |
| `pacnw-1990` | 6 | FFF_0003 | new contest; named only by a handwritten "1990 Pacific" |
| `ncna-1991` | 7 | GGG_0010 | new contest |
| `rmc-1991` | 8 | GGG_0001 | 38 pages; problem 3 comes with a program listing |
| `socal-1991` | 6 | GGG_0009 | |
| `seusa-1991` | 9 | GGG_0006 | unnumbered; numbered in the cover's order |
| `scusa-1991` | +1 | GGG_0002 | existing repo: the whole hand-out, with problem 2, "Español", which the web archive lacked. The set is now complete at six |
| `rmc-1992` | 7 | HHH_0003 | numbered 1 to 8; problem 6 was deleted |
| `gny-1992` | 6 | HHH_0004 | |
| `socal-1993` | 6 | III_0010 | plus a sample problem |
| `gny-1993` | 8 | III_0003 | date entered: 14 November 1993 |
| `seusa-1993` | 9 | III_0004 | |
| `nena-1993` | 7 | III_0009 | date and place entered: 6 November 1993, Western New England College |
| `mausa-1993` | 7 | III_0002 | place entered: Virginia Tech |
| `socal-1994` | 6 | JJJ_0002 | |
| `scusa-1994` | 6 | JJJ_0010 | |
| `pacnw-1994` | 8 | JJJ_0001 | no heading; identified by the University of Washington's page of the 1994 Pacific contest. The catalogue had a count of 6 and no names |
| `nena-1994` | 7 | JJJ_0007 | date entered: 20 November 1994 (was "1994-11") |
| `gny-1994` | 7 | JJJ_0008 | |
| `seusa-1994` | 10 | JJJ_0009 | unnumbered; numbered in the cover's order |
| `mausa-1994` | 8 | JJJ_0005 | |
| `seerc-1994` | 6 | JJJ_0011 | date entered: 21 October 1994, Bucharest |

New contests: `ncna-1976`, `ncna-1977`, `ncna-1978`, `ncna-1990`, `ncna-1991`, `pacnw-1990`. The two spring contests
of 1976 and 1977 have no parent yet (two new "parent unknown" warnings): it is not researched which Finals, if any,
their winners went to.

## Not filed yet, and why

**Sets we already hold (23 scans).** The scan is the paper original of a set whose statement is held from another
source. Not filed in this pass: World Finals 1991, 1992, 1993, 1995, 1996 (LL, MM, NN, PP, QQ); `scusa-1988` (DDD_0001,
and FFF_0006, a 1990 reprint with the errata sheet); `scusa-1993` (III_0001); `socal-1989` (EEE_0003); `ncna-1993`
(III_0006); `ecna-1991` (GGG_0007); `ecna-1994` (JJJ_0003); South Pacific 1991 to 1994 (GGG_0008, HHH_0002,
III_0005, JJJ_0006); `erc-1990` twice (FFF_0002, FFF_0004); `erc-1991` (GGG_0004); the Southwestern European set
of 1994 (JJJ_0012); `mcpc-1992` (HHH_0005, problems 3 to 7 with judges' data and sample solutions) and `mcpc-1994`
(JJJ_0004); `texas-1974` (TT_0001).

**Second copies of scans already used.** E_0017 is a second copy of the `ncna-1989` scan. FFF_0007 is the original
of `capital-1990`: its first page is the handwritten "1990 Capital Regionals" sheet, so the copy filed earlier from
the 1991 mailing is a photocopy of this one.

**One conflict: `erc-1989`.** EEE_0006 is headed "1989-90 ACM Scholastic Programming Contest, European Regional
Finals, December 2, 1989", the catalogue's date, and has nine problems, A to I: Cube painting, Game, Correct Move,
Quirksome Squares, Palinwords, Mirror Maze, Software Allocation, Il Gioco dell' X, The Window Property. The
catalogue's `erc-1989` set has four other problems, from Delft's file, which is headed "November 10, 1989". Nothing
was changed.

**Not placed: two Northeast preliminaries of 1993.** III_0008 is headed "The Northeast Regional Competition …
Westfield State College, October 16, 1993" (seven problems), the day of the Oswego preliminary. III_0007 has six
problems and only a handwritten "Northeast Preliminary". Which preliminary series each belongs to is not clear.

**Not identified (2).** OO_0001: "1994 ACM International Scholastic Programming Contest", nine numbered problems
(State Transition Machine … Lexicographic Tuples); not the 1994 Finals. EEE_0005: nine untitled-contest problems of
1989 (Matrix Madness … Phoney Connections), with Florida cities in the samples.

**A collection (1).** XX_0001 is like YY_0001: single problems of 1979-80 from the Pacific, North Central (East and
West), Southeast (North Section) and Southern California regionals, and a Texas practice problem.

**Local contests (5).** CSUN's contest of 1983 (AAA_0001 pp. 1–8), Rolla's team selection of 1976 (UU_0001 p. 5),
UCLA's team selection of 1981 (ZZ_0001), the Baylor contest of 29 September 1990 (FFF_0005), ETH's internal contest
of 5 November 1994 (JJJ_0013; the same six problems as `seerc-1994`).

**Three problems of 1992 (HHH_0001)** footed "1992 ACM East Central Regional": Bit Twiddler, Tempus Fugit and
Stellar Speller, which are problems of `ncna-1989`. `ecna-1992` holds a 16-page statement already; not compared.

**Not a problem set.** SS_0001 is the practice-session script of the 1998 Finals.

## For Fredrik

1. The 23 scans of sets already held: add each to its repo as a second copy of the statement (the paper original)?
2. `erc-1989`: make the nine problems of the dated hand-out the set, and move Delft's four elsewhere?
3. The two Northeast preliminaries of 1993: which series?
4. The five local contests and the 1979-80 collection: file them as the 1980 collection was (part sets), and park
   the local ones?
