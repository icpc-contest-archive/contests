# Follow-ups to the Allegheny, Capital and Hong Kong rulings

Date: 2026-12-12, later the same day as the rulings (`reports/allegheny-capital-hong-kong-nena-2026-12-10.md`, last
section). Fredrik: "What do you mean hong-kong-chapter-1995 is 'parked'? Shouldn't we add it to the catalogue?" and
"Continue with the remaining open questions." Applied by `tools/apply_followups_2026_12_12b.py`.

## hong-kong-chapter-1995

"Parked" meant: the repo `hong-kong-chapter-1995` exists in the problem archive and no catalogue contest points at
it, as with the Ulm and ETH local contests. It was left out because option A, as written, kept the chapter's other
editions out as a local contest.

That was the wrong call by the catalogue's own rule. The chapter's contest is Hong Kong's contest of its
universities, and DEFINITIONS.md (Asia's national contests) puts such a contest in the catalogue: it advances to the
regionals its schools entered. So:

- `hong-kong-chapter-1995` is entered: champion City University of Hong Kong, problem set held (six questions),
  parent `taiwan-1995`, inferred: the standings of the Taipei regional of 5 November 1995 list HKUST, CityU, CUHK and
  HKU.
- The series `hong-kong-chapter` is now subregional. 1993 and 1994 keep the Finals as parent: their winners went
  straight there.
- **Not entered: the other editions** (1991, 1992, 1996 to 2019, 2022, 2023 on the chapter's winners list). Each has
  a champion on that list and nothing else held. By the same rule they belong in the catalogue; each needs a parent,
  which means reading that season's regional standings for Hong Kong's universities (or the Hong Kong regional in
  the years Hong Kong hosted one: 2000, 2016 to 2019, 2022). That is a job of its own.

## Four regionals of fall 1980

The scan `1505_Bin3_ContainerYY_0001` in the Bills Archive is a collection of regional problems. Its headings give
four regionals the catalogue did not have:

| Contest | Date | Place | Heading |
|---|---|---|---|
| `nena-1980` | 1980-11-15 | U.S. Coast Guard Academy, New London | "ACM NE Regional Programming Contest, U.S.C.G. Academy, 15 November 1980" |
| `pacnw-1980` | 1980-12-20 | CSU Sacramento | "4th Annual ACM Pacific Regional Programming Contest" |
| `rmc-1980` | — | — | "1980-81 ACM Mountain Region Programming Contest" |
| `ncna-1980` | — | — | "1980-81 ACM North Central Regional Programming Contest, East Section" |

Contests only. **The problems on those pages are not listed and not filed**: one problem each for the Northeast and
Pacific contests, two each for the Mountain and North Central ones, and the Southern California regional's sample
problem and problems 1 to 4 (for `socal-1980`, which has no problem set). Fredrik cleared four named Bills Archive
sets for the problem archive; these are others, and the step that would have copied them was stopped. They wait for
his word. `capital-1980.pdf`, filed earlier the same day, is in the same position.

Not entered: the page's North Central problem of 1974-75. There was no Finals to advance to before 1977.

## The ACM Digital Library

Open now, and it answers Fredrik's browser. Its search does not reach the news and biography pages of
*Communications of the ACM*, so the two snippets (Allegheny's "tenth annual" contest; the coordinator of 1978, 1979
and 1981) are still unread: "tenth annual programming contest" has no hit, and the region names with "programming
contest" hit two documents, neither of them the snippets.

One of the two is useful. "General information" in the proceedings of CSC '84 (https://doi.org/10.1145/800014.808135)
has the Finals on Wednesday 15 February 1984 at the Franklin Plaza Hotel (the catalogue's `wf-1984` date agrees) and
the contest staff: Contest Head Lionel Deimel, Chief Judge Gary Ford, **ACM Representative Robert Cupper, Allegheny
College**, and seven judges. The history project has Cupper as director of the Allegheny *region's* regional for
1978-1988. This shows him as a national contest official from Allegheny College, which is in Meadville, outside ACM's
Allegheny region. Whether he ran that region's regional is still not shown.

## Dead ends

- **The Daily Aztec leads for `socal-1990`** (12 and 16 November 1990). San Diego State moved its digital collections;
  the two item addresses now land on the new site's front page, the new site's search finds nothing for "programming
  contest", and the old host answers scripts with a bot check. Unread.
- **`awc-2022`.** No document naming its sites was found. The location text is still the CMS's.
- **The copy of `capital-1990`'s source** is still in `../archive/mausa/mausa-1990/`: the archive's `index.json` was
  still uncommitted in another session.
- **The Daily Pennsylvanian's two regional problems** that are not in the held Allegheny 1990 pages: nothing new.

## Awaiting Fredrik

1. May the other problem pages of `1505_Bin3_ContainerYY_0001` go into the problem archive (and their problems into
   the catalogue)? And is `capital-1980.pdf` all right where it is?
2. The Hong Kong chapter's other editions: enter them all, with the parents read from each season's standings?

## Fredrik's answers, and what followed (later 2026-12-12)

"1. Yes to both. 2. Agreed, mainline it." Applied by `tools/apply_followups_2026_12_12c.py`.

**1. The 1980 problem pages.** Filed in `statement-only`: `socal-1980.pdf`, `ncna-1980.pdf`, `rmc-1980.pdf`,
`nena-1980.pdf`, `pacnw-1980.pdf`. In the catalogue: `socal-1980` has its problem set (four problems; problem 1, the
contest's own scorer, reads times for problems 1 to 4), and the four new 1980 regionals have part sets of one or two
problems. `capital-1980.pdf` stays. The answer covers these five sets; it is not taken as a standing rule for the
other problem-set scans of the Bills Archive.

**2. Hong Kong chapter, mainline.** Step one is in: the editions of 2000, 2016, 2017, 2018, 2019 and 2022, each under
that season's Hong Kong regional. The series now has nine editions.

Step two is the other 22 editions. Their parents, proposed and **not yet written**: the regionals of the season whose
held results name a Hong Kong university. Found by a text search of the copies we hold (every Asian regional of these
seasons has a readable results copy except one each in 2008 and 2023); the lists have not been read by eye one by one.

| Edition | Proposed parent |
|---|---|
| 1991, 1992 | none (`parent: null`): no Hong Kong university in the season's one or two Asian regionals |
| 1996 | taiwan-1996 |
| 1997 | shanghai-1997, taiwan-1997 |
| 1998 | japan-1998, shanghai-1998, taiwan-1998 |
| 1999 | dhaka-1999, japan-1999, shanghai-1999 |
| 2001 | japan-2001, shanghai-2001, singapore-2001, taiwan-2001 |
| 2002 | japan-2002, korea-2002, manila-2002, taiwan-2002, xian-2002 |
| 2003 | beijing-2003, guangzhou-2003, japan-2003, korea-2003, manila-2003, taiwan-2003 |
| 2004 | korea-2004, manila-2004, shanghai-2004, taiwan-2004 |
| 2005 | hangzhou-2005, japan-2005, korea-2005, manila-2005, taiwan-2005 |
| 2006 | beijing-2006, japan-2006, korea-2006, manila-2006, taiwan-2006, vietnam-2006 |
| 2007 | chengdu-2007, japan-2007, korea-2007, singapore-2007, taiwan-2007, vietnam-2007 |
| 2008 | jakarta-2008, japan-2008 |
| 2009 | harbin-2009, jakarta-2009, japan-2009, korea-2009, manila-2009, ningbo-2009, taiwan-2009, thailand-2009, wuhan-2009 |
| 2010 | jakarta-2010, kuala-lumpur-2010, taiwan-2010, vietnam-2010 |
| 2011 | fuzhou-2011, japan-2011, kuala-lumpur-2011, manila-2011, taiwan-2011, thailand-2011 |
| 2012 | chengdu-2012, hangzhou-2012, jakarta-2012, japan-2012, korea-2012, taiwan-2012, thailand-2012, vietnam-2012 |
| 2013 | changsha-2013, hangzhou-2013, jakarta-2013, taiwan-2013, thailand-2013, vietnam-2013 |
| 2014 | beijing-2014, guangzhou-2014, korea-2014, kuala-lumpur-2014, shanghai-2014, taiwan-2014, thailand-2014, xian-2014 |
| 2015 | beijing-2015, hefei-2015, japan-2015, korea-2015, shanghai-2015, shenyang-2015, singapore-2015, taiwan-2015, thailand-2015 |
| 2023 | hangzhou-2023, hefei-2023, jinan-2023, macau-2023, nanjing-2023, shenyang-2023, xian-2023 |

Left off the lists: tianjin-2010 (the match was a menu line about the 2016 Hong Kong site), dhaka-2023 and
taiwan-2023 (a match that could not be traced to a university name). The mainland campuses (the Chinese University of
Hong Kong, Shenzhen; HKUST Guangzhou) are not counted as Hong Kong.

Known beyond the champion: 1998 ran on 27 June 1998 at Hong Kong Baptist University with 13 teams; 2009 was hosted by
HKUST (its news page is live). The chapter's own pages for 2017-2019, 2022 and 2023 did not answer on 2026-12-12.

**Step two applied** (Fredrik: "Yes"), by `tools/apply_followups_2026_12_12d.py`: the 22 editions are in with the
parents of the table above, 1991 and 1992 with `parent: null`. 1998 has its day and host (27 June 1998, Hong Kong
Baptist University), 2009 its host (HKUST). The series `hong-kong-chapter` now has all 31 editions on the chapter's
list of winners. Still to do for it: the chapter's 1998 page as a source once the Wayback Machine answers; the
chapter's own pages for 2017-2019, 2022 and 2023; a read by eye of the parent lists.
