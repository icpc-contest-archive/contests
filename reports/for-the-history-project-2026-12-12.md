# For the ICPC history project: corrections and additions from the ICPC-contests catalogue

Prepared 2026-12-12 from the catalogue's follow-up on your `FOR-THE-CATALOGUE.md` of 2026-12-10 (items 10, 11 and the
Hong Kong and Allegheny/Capital questions). Each item gives your current value ("Yours"), ours ("Ours") and the
evidence: a path relative to your archive (`archive/`) where you hold the document, otherwise the address. Items marked
*new* are documents you do not hold yet. Items marked *open* are not settled.

Abbreviations: **R92** = ACM's list of the 1992-93 regional contest directors, dates and sites as of 6 Oct
1992, `sources/acm-org-contest/19961229235807_contest_archive_regional_info__1992_regional_directors.txt`. **CR90** = Bill Poucher's report on the 1990 contest, `sources/bills-archive/wf1991/91 Finals/ContestReport.txt`.
**G77** = ACM's 1977 chapter reference guide, `sources/papers/acm-chapters-1977-reference-guide.md`. **S88** = the 1988
Finals spectator information sheet, `sources/furon-documents/1988-finals-information.md`. **T_0001**, **EEE_0007**,
**GGG_0005**, **YY_0001**, **E_0001**, **E_0010** = the scans `sources/bills-archive/lidia-bin-scans/1505_Bin5_ContainerT_0001`,
`1505_Bin3_ContainerEEE_0007`, `1505_Bin3_ContainerGGG_0005`, `1505_Bin3_ContainerYY_0001`, `1505_Bin3_ContainerE_0001`,
`1505_Bin3_ContainerE_0010`. **DP** = The Daily Pennsylvanian, 6 March 1991, "Engineers to compete in Texas",
https://dparchives.library.upenn.edu/?a=d&d=tdp19910306-01.2.12. **CL** = Captain's Log (Christopher Newport College),
21 November 1991, p. 6, https://www.virginiachronicle.com/?a=d&d=TCL19911121.1.6. **SI** = Springfield Independent,
21 June 1984, p. 11, https://www.virginiachronicle.com/?a=d&d=SFI19840621.1.11. **CW78** = Computerworld, 20 November
1978, p. 107, https://archive.org/details/sim_computerworld_1978-11-20_12_47.

The two newspaper archives (DP's and Virginia Chronicle) sit behind a bot check; the four articles cited from them
(DP, CL, SI and item 18) were read in Fredrik's browser on 2026-12-12 and are not captured anywhere yet.

## Corrections

1. **Allegheny region: geography.** Yours (`contest-inventory/master_contests.csv`, all fourteen `allegheny-*` rows):
   location "Allegheny Region (W. PA / Pittsburgh)", area "Western Pennsylvania / Pittsburgh"; and `allegheny-1991`
   continues into `ecna-1992` as well as `mausa-1992`. Ours: **eastern Pennsylvania, southern New Jersey and
   Delaware**. G77 defines the region as New Jersey south of and including Mercer and Monmouth counties, Delaware, and
   Pennsylvania *east* of McKean, Elk, Clearfield, Cambria and Somerset counties. Western Pennsylvania was East
   Central already in 1977, and S88 lists Carnegie Mellon as an East Central finalist. Every Allegheny host and
   finalist we know fits: Monmouth College (New Jersey) 1989, University of Delaware 1990; Pennsylvania, Drexel,
   Bucknell, Swarthmore. Nothing moved to East Central in 1992; drop the `ecna-1992` continuation.
2. **Allegheny region: "Bob Cupper (Allegheny College)", 1978–1988.** *Open.* Your rows carry him as director for
   eleven editions, from the CACM bio "Coord. Allegheny Reg. Cptr. Programming Contest 1978, 79, 81"
   (`notes/ia-fulltext-cacm-survey-2026-05-26.md`; the snippet is not among your kept snippet files, and CACM is no
   longer in the Internet Archive's full-text index, so we could not re-read it). Allegheny College is in Meadville, in
   north-western Pennsylvania, which by G77 lies outside ACM's Allegheny region. The bio may name a contest of or at
   Allegheny College and not the ACM region's regional. Worth reading the full bio (CACM, May 1984) in the ACM Digital
   Library before the name stays on the region.
3. **Allegheny 1989: the day.** CR90: "Site: Monmouth College, Nov. 11". `sources/bills-archive/fp3-conversions/1990/89-90 Reg. Directors (clean).csv`:
   4 November. The catalogue took CR90 (written after the contest) and marks the day not confirmed.
4. **Fall 1991: one contest, not two.** Yours: `allegheny-1991` (Paul Wolfgang) and `capital-1991` (Sallie Henry) as
   separate editions. Ours: the Contest Group combined the regions on 5 April 1991 (E_0001: "Combine Capital and
   Allegheny Regions - two slots in finals for combined region"), and there was **one contest on Saturday 2 November
   1991 at the University of Maryland, College Park**. Its problem set's cover reads "First Annual Allegheny/Capitol
   Regional Programming Contest, University of Maryland, November 2, 1991" (GGG_0005); the mailing of 8 October 1991
   names Olafur Gudmundsson contest director and Paul Wolfgang head judge (T_0001). In the catalogue it is
   `mausa-1991`, the first edition of Mid-Atlantic.
5. **Fall 1990: `mausa-1990` was the Capital regional.** The catalogue's `mausa-1990` (Roanoke Times, 22 March 1991:
   Virginia lost to Virginia Tech "in the regional qualifying match held in the fall") is now `capital-1990`: E_0010
   has the Capital contest at Virginia Tech under Sallie Henry. Your `capital-1991` director belongs to 1990.
6. **Inferred editions.** Your 27 rows (`allegheny-1978` to `-1991`, `capital-1979` to `-1991`) are each "edition
   inferred (annual)". The catalogue enters only editions with a document of their own (Fredrik's ruling of
   2026-12-12): Allegheny 1987, 1989, 1990; Capital 1978, 1980, 1983, 1987, 1989, 1990. You have no `capital-1978`,
   which is the best documented early one (item 9).
7. **Hong Kong 1993, 1994, 1995: not regionals.** Yours: three rows "ACM Asia Regional — Hong Kong 1993/1994/1995"
   in the series "ICPC Asia Hong Kong Regional Contest". Ours: there was no Hong Kong regional. The Far East was one
   region (ACM's lists of 1993-94 and 1994-95; C. J. Hwang's call of 9 Sep 1993, `sources/usenet/1993-09-09_fwd-far-east-regionals…`),
   with one Finals place for Taiwan and one for Hong Kong, and Hong Kong's team was the winner of the **ACM Hong Kong
   Chapter's own contest** (items 14–16). From fall 1995 Hong Kong's teams went through the Asia regionals (HKUST:
   "ACM-ICPC Regional Contest: 3rd", Taipei, November 1995). The catalogue has `hong-kong-chapter-1993` and
   `hong-kong-chapter-1994` in a series of their own, parent the Finals, and `hong-kong-chapter-1995` as Hong Kong's
   own contest feeding the Taipei regional of 5 November 1995 (its standings list HKUST, CityU, CUHK and HKU).
8. **`socal-1989`: "The California State University".** For the record of where the CMS's site came from: E_0010 has
   "Marc Furon, Director, ACM Southern California Region, Office of the Chancellor, Computing & Comm. Resources, The
   California State University, P.O. Box 3842, Seal Beach". The CMS backfill took the director's address for the site.
   The contest was at UNLV (CR90). The catalogue now marks that CMS site administrative.

## Additions

9. **Capital 1978.** *New.* CW78, on ACM's annual conference in Washington on 4–6 December 1978: "students will
   participate in the Capital Region Scholastic Programming Contest". With your CACM snippets of Sep and Nov 1978
   ("held in conjunction with acm 78") this dates and places the first Capital contest. Catalogue: `capital-1978`,
   dated 6 December 1978 (last day of the conference; the contest day is not confirmed).
10. **Capital 1980.** YY_0001, page 17, top half: one problem, "Clipping", headed "1980 ACM CAPITOL REGION PROGRAMMING
    CONTEST". See item 19 on what YY_0001 is.
11. **Capital 1983.** *New.* SI has three northern Virginia students on a four-member Virginia Tech team "that won the
    capital region scholastic programming contest"; it names Lee Wheat of Fairfax. The item does not date the contest. Washington and Lee's yearbook (Calyx 1984)
    pictures a "Delegation to the 1983 ACM Capitol Region Scholastic Programming Contest".
12. **Fall 1990, Allegheny.** *New.* DP: Pennsylvania's "team finished second in the regional competition", which took it to
    the Finals; the paper adds that Pennsylvania was third three years earlier (the 1988 Finals); team
    advisor Insup Lee; team member David Elliston, who describes two regional problems: hidden words in blocks of
    letters, and scheduling a program on a supercomputer, sequentially or several problems at a time. *Open:* neither
    is among the six problems headed "Allegheny Region 1990" in T_0001 (bowling scores, set intersection, convex
    polygon areas, airline routes, long division, king in check); the second reads like problem 2, "Parallel Task
    Scheduling", of the set hand-labelled "1990 Capital Regionals" in the same scan.
13. **Fall 1991, the combined regional: results.** *New.* CL: held on 2 November at the University of Maryland, College
    Park; 36 colleges and universities; first to third Virginia Tech, Drexel University, University of
    Maryland; five hours, eight problems, at most six solved; Christopher Newport College eighth with four solved (its
    first time; team Bob McKitrick, Weldon Godfrey, Jon Bentley, alternate Mike Finn), ahead of Pennsylvania, Delaware
    and Georgetown.
14. **Hong Kong: the chapter's contest.** *New.* The chapter's winners list (https://acmhk.comp.polyu.edu.hk/contest/past.html,
    live): 1991 HKU, 1992 HKUST, **1993 CUHK, 1994 HKUST**, 1995 CityU. The Hong Kong team at the Finals was that winner
    both years (CUHK 32nd in March 1994; HKUST in March 1995). HKUST's own record (https://cse.hkust.edu.hk/acm/) has
    for that team "ACM HK Chapter Local Contest: Champion" then "ACM-ICPC World Finals", with no regional between.
15. **Hong Kong: the chapter's 1997 pages and two problem sets.** *New.* Wayback, `http://www.cs.hku.hk/~kao/spc/`
    (snapshots of 21–25 May 1997): the Contestant Guide ("Since 1991, the ACM Hong Kong Chapter has been organizing a
    local contest in Hong Kong"); `spc94.ps` (19970522204821) and `spc95.ps` (19970522204853), "ACM Hong Kong Scholastic
    Programming Contest 1994" and "1995", six questions and four hours each. 1994: Frequency Table of Bigram Analysis;
    Triangulation; Resource Allocation; Cyclic Redundancy Code; Transportation of Chemicals; Stern-Brocot Number
    System. 1995: Crossword Puzzles; Permutations and Inversions; Common Stored-Value Ticket; Numeric Puzzle; Path
    Checking in Graphs; List Processing. The chapter's 1998 page has "the Seventh Scholastic Programming Contest ...
    June 27, 1998 at the Hong Kong Baptist University", 13 teams from seven universities in Hong Kong and Macao: a
    June contest, and a count that starts in 1992, a year after the winners list does.
16. **Hong Kong: the link in a contestant's words.** *New, first-hand, self-described.* A member of CUHK's 1993 team
    lists on his public profile the championship of the "ACM Hong Kong Chapter Scholastic Programming Contest 1993"
    and then "1994 - Hong Kong Representative of the Eighteenth Annual International Collegiate Programming Contest,
    USA". No document of the organisers states the link. Witnesses worth asking: Michael Stiber (HKUST's coach then)
    and Kam-Fai Wong (CUHK; the chapter's chairman 1994–1996).
17. **Northeast preliminaries, 1992 and 1993.** R92 names three preliminaries on 17 October 1992: Providence College
    (Eastern), SUNY Albany (Central), SUNY Oswego (Western). In the catalogue: `nena-central-1992`, `nena-rpi-1992`,
    `nena-west-1992`. For 1993, Paul Tymann's post (`sources/usenet/1993-10-03_acm-programming-contest_…oswego…`) says
    "Saturday, October 17th"; 17 October 1993 was a Sunday (it was a Saturday in 1992). The catalogue entered Saturday
    16 October 1993, not confirmed. Tymann could settle it.
18. **A lead for fall 1982.** *New, open.* The Yellow Jacket (Randolph-Macon College), 29 October 1982, p. 4,
    https://www.virginiachronicle.com/?a=d&d=TYJ19821029.1.4: the college's ACM chapter "is competing in a statewide
    programming contest at Virginia Commonwealth University on October 30", three problems, four students to a team.
    "Statewide", so probably not the Capital regional; not entered anywhere.

## About your scans

19. **YY_0001 is a collection, not one problem set.** Your README titles it "1980-81 ACM North Central Regional
    Programming Contest — East Section, 'Ways to Win'". Its 18 pages hold sample problems from seven contests: North
    Central 1980-81, East Section (page 1); the "4th Annual ACM Pacific Regional Programming Contest, December 20,
    1980, CSU, Sacramento" and the "ACM NE Regional Programming Contest, U.S.C.G. Academy, 15 November 1980" (page
    2); the "1980 ACM Southern California Regional Computer Programming Contest", a sample problem and problems 1 to
    4 with the scoring rules (pages 3–16; the OCR reads the slashed zero as "1988" in places); the Capitol region
    1980 and North Central 1974-75 (page 17); the "1980-81 ACM Mountain Region Programming Contest" (page 18). That
    gives a date and host for the Northeast regional of 1980 and the Pacific regional of 1980.
20. **T_0001: two problem sets and a stray document.** Your README says the packet includes "the 1990 problem-set".
    It holds two: six problems headed "Allegheny Region 1990" (pages 5–10) and six behind a sheet hand-labelled "1990
    Capital Regionals" (pages 11–18: All-Star Team, Parallel Task Scheduling, Strings, Trolley Follies, Intervals,
    Cocktail Party). Pages 19–27 are not part of the mailing: minutes of an ACM Chapters Committee meeting at CSC '91
    in San Antonio and an address list.
21. **EEE_0007** is pages 2 to 14 of the Capital 1989 set (six problems: The Towers of Shanghai, Congruences, 2B or
    not 2B, Distinguish Uniquely and Quickly, Odd Precedences, Computer Virus); the cover is missing.
22. **Kept snippets.** The two CACM claims in `notes/ia-fulltext-cacm-survey-2026-05-26.md` ("The tenth annual
    programming contest for the Allegheny Region was held last November", CACM 1988; the coordinator bio of May 1984)
    have no snippet file. They cannot be re-fetched from the Internet Archive any more; the issues are in the ACM
    Digital Library.

## Added later on 2026-12-12

23. **Robert Cupper, and the 1984 contest staff.** *New.* "General information" in the proceedings of CSC '84
    (pp. 3–10, https://doi.org/10.1145/800014.808135; open in the ACM Digital Library, read in Fredrik's browser
    2026-12-12) has the Eighth contest on Wednesday 15 February 1984 at the Franklin Plaza Hotel, Philadelphia, on
    Hewlett-Packard equipment, and its staff, names and affiliations in the order the page gives them: Contest Head
    Lionel Deimel (North Carolina State), Chief Judge Gary Ford (Colorado), **ACM Representative Robert Cupper
    (Allegheny College)**; judges James Comer (Texas Christian), John Metzner (Missouri-Rolla), Charles Pfleeger
    (Tennessee), Richard Rinewalt (Texas-Arlington), Patrick Ryan (U.S. Coast Guard Academy), Judith Schlesinger,
    David Straight (Tennessee). It expects the European region at the Finals "for the first time". So Cupper was a
    national contest official from Allegheny College; nothing here makes him the Allegheny region's director (item 2
    stays open). The Digital Library's search does not reach CACM's news and biography pages, so the two snippets of
    item 22 are still unread.
24. **Four regionals of fall 1980, from YY_0001** (item 19). Entered in the catalogue: `nena-1980` (15 November 1980,
    U.S. Coast Guard Academy), `pacnw-1980` ("4th Annual ACM Pacific Regional", 20 December 1980, CSU Sacramento),
    `rmc-1980` ("1980-81 ACM Mountain Region") and `ncna-1980` ("1980-81 ACM North Central Regional", East Section),
    the last two without a date.
25. **The Hong Kong regional of 2000: 28 October, not 29.** *Correction, if you carry the 29th.* The organisers' site
    (`http://www.cintec.cuhk.edu.hk/icpc2000/`, Wayback Machine) has "October 28, 2000 Date of Contest" and the
    excursion on the 29th in its call, a press release dated 28 October saying the contest was held that day at the
    Hong Kong Convention and Exhibition Centre, and a PC^2 standings page last updated on Saturday 28 October 2000 at
    18:18 (Tsinghua first with four problems, Zhongshan second, the University of Hong Kong third). The ACM Hong Kong
    Chapter's page of 2001 gives 37 teams from over 20 universities. The chapter held no contest of its own in 2000:
    its lists of winners carry "2000 Regional, University of Hong Kong". The catalogue's `hong-kong-chapter-2000`,
    entered earlier on 2026-12-12, is removed again.
26. **The Hong Kong chapter's contest, days and hosts.** *New.* From the chapter's pages on its earlier hosts (Wayback
    Machine) and its live site: 27 June 1998 (Baptist University), 19 June 1999 (City University), 2 June 2001
    (Polytechnic University, inside IT Contest 2001), 8 June 2002 (CUHK), 24 June 2003 (HKU), 12 June 2004 (Baptist
    University), 14 July 2005 (HKU), 29 July 2006 (Polytechnic University), 7 July 2007 (CUHK), 20 June 2009 (HKUST),
    16 July 2011 (Caritas Institute of Higher Education), 26 June 2022 and 10 June 2023 (CUHK), 8 June 2024 and 7 June
    2025 (Polytechnic University), 14 June 2026 (HKU). The contest was the Scholastic Programming Contest to 1999 and
    in 2002, the Collegiate Programming Contest in 2001 and 2003 to 2009, and is the ACM-HK Programming Contest from
    2012. Details: `reports/hong-kong-chapter-2-2026-12-12.md` in the contests repo.
27. **Item 2, Cupper's biography.** The contents of CACM May 1984 in the ACM Digital Library (twelve items) have no
    election or candidate pages, so the biography cannot be read there. It needs a paper or microfilm copy.

## What the catalogue now has

| Catalogue id | Date | Place | Rests on |
|---|---|---|---|
| `capital-1978` | 1978-12-06 (not confirmed) | Washington, DC | CACM 1978; CW78 |
| `capital-1980` | — | — | YY_0001 p. 17 |
| `capital-1983` | — | — | Calyx 1984; SI |
| `allegheny-1987` | — | — | S88: Pennsylvania, Drexel |
| `capital-1987` | — | — | S88: Maryland, Johns Hopkins |
| `allegheny-1989` | 1989-11-11 (not confirmed) | Monmouth College, New Jersey | CR90 |
| `capital-1989` | 1989-11-04 | Old Dominion University | CR90; EEE_0007 |
| `allegheny-1990` | 1990-11-17 (planned) | University of Delaware | E_0010; DP |
| `capital-1990` | — | Virginia Tech (planned) | E_0010; Roanoke Times |
| `mausa-1991` | 1991-11-02 | University of Maryland, College Park | GGG_0005; T_0001; CL |
| `nena-central-1992`, `nena-rpi-1992`, `nena-west-1992` | 1992-10-17 (planned) | Providence College; SUNY Albany; SUNY Oswego | R92 |
| `nena-west-1993` | 1993-10-16 (not confirmed) | SUNY Oswego | Tymann's post |
| `hong-kong-chapter-1993` | — | Hong Kong | winners list; item 16 |
| `hong-kong-chapter-1994` | — | Hong Kong | winners list; `spc94.ps`; HKUST |

The problem sets of Capital 1980 (one problem), 1989 and 1990, Allegheny 1990, the combined 1991 contest and Hong Kong
1994 and 1995 are now in the ICPC problem archive (Fredrik cleared the Bills Archive scans for that on 2026-12-12).

## Still wanted

- Any document of an Allegheny or Capital regional of 1979–1986 or 1988: host, date, finalists. Known only by a name:
  Capital 1988 (director Annette Drummond, UMBC, in the CACM call of Sep 1988); a "1986 ACM Regional Programming
  Contest" plaque at Swarthmore, which does not name the region.
- The full CACM call of September 1988 (all twelve directors and sites of fall 1988).
- The day and host of the Hong Kong chapter's contests of 1993 and 1994, and anything on the Far East regional of
  fall 1994 in Taiwan (ACM's list of October 1994 has date and site "To Be Announced").
- Student papers not searched: The Triangle (Drexel), The Phoenix (Swarthmore), The Bucknellian, The Diamondback
  (Maryland), the Johns Hopkins News-Letter, Collegiate Times (Virginia Tech), Mace & Crown (Old Dominion), The
  Outlook (Monmouth). The Daily Pennsylvanian has one article in 1977–1993 (DP); Virginia Chronicle has the three
  cited here.
