# Places from the catalogue's own location text (2026-12-11)

`tools/place_from_text_2026_12_11.py` went through the 143 contests that ran, have a free-text `location` and had no placed site. **50 contests placed, 98 sites** (8 of them unplaced entries already on record that got their location, the rest appended); **93 not placed**. 19 nodes added to `locations.yaml` (7 cities with their GeoNames id, 12 institutions), 13 aliases added to existing nodes. The free-text `location` is unchanged everywhere; each placed contest has one provenance line.

## Placed

| contest | location text | sites | note |
|---|---|---|---|
| croatia-2026 | Zagreb and Rijeka (at the universities of Zagreb and Rijeka) | University of Zagreb (`hr-zagreb-university`); University of Rijeka (`hr-rijeka-university`) |  |
| ecna-1992 | Shawnee State University, Portsmouth, OH | Shawnee State University (`us-portsmouth-shawnee-state`) |  |
| erc-1986 | London | London (`gb-london`) | the city only; no venue named |
| gny-1992 | Manhattan College, Riverdale, NY | Manhattan College (`us-the-bronx-manhattan`) | Riverdale is in the Bronx |
| gny-1993 | Manhattan College, Riverdale, NY | Manhattan College (`us-the-bronx-manhattan`) | Riverdale is in the Bronx |
| gny-2008 | St. Joseph's College | St. Joseph's College (`us-patchogue-st-josephs`) | the campus from the contest's own site, http://acmgnyr.org/year2008/: 'St. Joseph's College, Patchogue, NY' |
| hungary-2026 | ELTE Faculty of Informatics (Lágymányos campus, room Lovarda), Budapest | Eötvös Loránd University (`hu-budapest-elte`) |  |
| korea-2000 | KAIST-Seoul-Taejon | KAIST (`kr-daejeon-kaist`) | the contest's call for participation (http://cs.kaist.ac.kr/~acmicpc/, our website copy): '5-6 November 2000, Korea Advanced Institute of Science and Technology, Taejon, South Korea'; 'Seoul-Taejon' is the CMS's name of the site |
| mausa-1992 | seven sites: Gettysburg College; Messiah College; Old Dominion University; Rutgers University at Camden; University of Delaware; University of Maryland, College Park; Virginia Tech | Gettysburg College (`us-gettysburg-college`); Messiah College (`us-grantham-messiah`); Old Dominion University (`us-norfolk-odu`); Rutgers University–Camden (`us-camden-rutgers`); University of Delaware (`us-newark-de-delaware`); University of Maryland, College Park (`us-college-park-umd`); Virginia Tech (`us-blacksburg-virginia-tech`) |  |
| mausa-1994 | four sites: Old Dominion University, Virginia Tech, Villanova, Shippensburg State | Old Dominion University (`us-norfolk-odu`); Virginia Tech (`us-blacksburg-virginia-tech`); Villanova University (`us-villanova-university`); Shippensburg University (`us-shippensburg-university`) |  |
| mcpc-1992 | six sites: University of Illinois at Urbana-Champaign; University of Illinois at Chicago; University of Missouri - Kansas City; Middle Tennessee State University; Harding University; Southwest Missouri State University | University of Illinois Urbana-Champaign (`us-urbana-uiuc`); University of Illinois Chicago (`us-chicago-uic`); University of Missouri - Kansas City (`us-kansas-city-missouri`); Middle Tennessee State University (`us-murfreesboro-middle-tennessee`); Harding University (`us-searcy-harding`); Missouri State University (`us-springfield-smsu`) |  |
| mcpc-1994 | eight sites: School of the Ozarks, Northwest Missouri State, University of Illinois, Olivet Nazarene, Harding, Murray State, Southern Illinois, University of Missouri - Kansas City | College of the Ozarks (`us-point-lookout-ozarks`); Northwest Missouri State University (`us-maryville-northwest-missouri`); University of Illinois Urbana-Champaign (`us-urbana-uiuc`); Olivet Nazarene University (`us-bourbonnais-olivet-nazarene`); Harding University (`us-searcy-harding`); Murray State University (`us-murray-state-university`); Southern Illinois University Carbondale (`us-carbondale-siu`); University of Missouri - Kansas City (`us-kansas-city-missouri`) | which University of Illinois and which Southern Illinois from the text's source, the post 'Re: ACM contest finals list' to comp.org.acm, 7 Jan 1995 (news:3en647$mi8@play.cs.columbia.edu): 'University of Illinois (Urbana, IL)', 'Southern Illinois University (Carbondale, IL)'; it gives the School of the Ozarks at Branson and Olivet Nazarene at Kankakee, whose campuses are in Point Lookout and Bourbonnais |
| ncna-1994 | satellite sites: Coe College, University of South Dakota, University of Nebraska - Lincoln, University of Wisconsin - Parkside, Winona State, Lake Superior State, University of Iowa, Carleton College, North Dakota State, William Penn College, Lawrence University, South Dakota School of Mines & Technology, Kansas State | Coe College (`us-cedar-rapids-coe`); University of South Dakota (`us-vermillion-south-dakota`); University of Nebraska-Lincoln (`us-lincoln-unl`); University of Wisconsin (`us-kenosha-wisconsin`); Winona State University (`us-winona-state-university`); Lake Superior State University (`us-sault-ste-marie-lssu`); University of Iowa (`us-iowa-city-uiowa`); Carleton College (`us-northfield-carleton`); North Dakota State University (`us-fargo-ndsu`); William Penn College (`us-oskaloosa-william-penn`); Lawrence University (`us-appleton-lawrence`); South Dakota School of Mines and Technology (`us-rapid-city-south-dakota-mines`); Kansas State University (`us-manhattan-ks-kansas-state`) | the cities as in the text's source, the post 'Re: ACM contest finals list' to comp.org.acm, 7 Jan 1995 (news:3en647$mi8@play.cs.columbia.edu), which gives each site's address |
| nena-1992 | Western New England College, Springfield, MA | Western New England College (`us-springfield-ma-western-new-england`) |  |
| nena-1994 | Westfield State College/Western New England College; SUNY Oswego | SUNY Oswego (`us-oswego-suny`) | SUNY Oswego only (MIT News of 1994-12-07 has the regional in Oswego); the text's other site, 'Westfield State College/Western New England College', is one planned site under two institutions' names and is not placed |
| nena-atlantic-2010 | Saint Mary's University | Saint Mary's University (`ca-halifax-saint-marys`) |  |
| nena-atlantic-2011 | St. Francis Xavier University | St. Francis Xavier University (`ca-antigonish-stfx`) | the site on record ('Saint Francis Xavier University'), not the text's 'Saint Mary's University', which is the CMS's leftover of the 2010 edition: Science Atlantic's page of the contest has 'ACM ICPC Preliminary Round October 14, 2011 – St. Francis Xavier University', local organizers from StFX (our website copy of scienceatlantic.ca) |
| nena-north-2011 | Clarkson | Clarkson University (`us-potsdam-clarkson`) |  |
| nena-north-2012 | Administrative Site Location; Clarkson | Clarkson University (`us-potsdam-clarkson`) |  |
| nena-north-2013 | Administrative Site Location; Clarkson | Clarkson University (`us-potsdam-clarkson`) |  |
| nordic-2002 | Linköping, Lund, Stockholm and Umeå | Linköping (`se-linkoping`); Lund (`se-lund`); Stockholm (`se-stockholm`); Umeå (`se-umea`) | the four Swedish cities the text names, no venue named; the sites in Norway and Denmark are not in the text |
| nordic-2003 | Linköping, Lund, Stockholm and Umeå | Linköping (`se-linkoping`); Lund (`se-lund`); Stockholm (`se-stockholm`); Umeå (`se-umea`) | the four Swedish cities the text names, no venue named; the sites in Norway and Denmark are not in the text |
| north-russia-2007 | St Petersburg | Saint Petersburg (`ru-saint-petersburg`) | the city only; no venue named |
| pacnw-1992 | California State University, Chico (Northern California); Western Washington University (Pacific Northwest) | California State University at Chico (`us-chico-california`); Western Washington University (`us-bellingham-wwu`) |  |
| poland-2018 | Wrocław | Wrocław (`pl-wroc-aw`) | the city only; no venue named |
| rmc-1989 | UC-Colorado Springs, Weber State and U. of Calgary | University of Colorado Colorado Springs (`us-colorado-springs-uccs`); Weber State University (`us-ogden-weber-state`); University of Calgary (`ca-calgary-university`) |  |
| rmc-1994 | three sites: University of Saskatchewan (Saskatoon), University of Colorado at Denver, Fort Lewis College (Durango) | University of Saskatchewan (`ca-saskatoon-saskatchewan`); University of Colorado Denver (`us-denver-ucd`); Fort Lewis College (`us-durango-fort-lewis`) |  |
| scusa-1988 | Baylor (11 Nov 1988, contact poucher@baylor) | Baylor University (`us-waco-baylor`) | the text is the 1988 contest's note (11 Nov 1988) |
| scusa-1989 | SCR Conference, Tulsa, OK | Tulsa (`us-tulsa`) | the city only; the SCR conference's venue is not named |
| scusa-1992 | Texas A&M University, College Station, TX | Texas A&M University (`us-college-station-tamu`) |  |
| scusa-1994 | Texas Tech | Texas Tech University (`us-lubbock-ttu`) |  |
| scusa-1995 | Texas Tech | Texas Tech University (`us-lubbock-ttu`) | the text alone; no source on record names the site |
| scusa-1996 | Baylor | Baylor University (`us-waco-baylor`) | Sam Houston State's news of 5 Nov 1996 has 'the South Central Regional Computer Programming Contest held at Baylor University' (https://todayatsam.shsu.edu/T@S/1996/computerwin.html) |
| scusa-1997 | Baylor | Baylor University (`us-waco-baylor`) | the text alone; no source on record names the site |
| seerc-1992 | Varna, Bulgaria | Varna (`bg-varna`) | the city only; no venue named |
| seusa-1989 | Florida International University, Miami, FL | Florida International University (`us-miami-fiu`) |  |
| seusa-1992 | University of North Florida, Jacksonville, FL | University of North Florida (`us-jacksonville-unf`) |  |
| shanghai-1996 | Shanghai Univ. | Shanghai University (`cn-shanghai-university`) |  |
| socal-1979 | California State University, Northridge | California State University, Northridge (`us-northridge-csun`) |  |
| socal-1980 | California State University, Northridge | California State University, Northridge (`us-northridge-csun`) |  |
| socal-1992 | San Diego State University | San Diego State University (`us-san-diego-sdsu`) |  |
| socal-1993 | Cal Poly, San Luis Obispo | California Polytechnic State University (`us-san-luis-obispo-cal-poly`) |  |
| south-pacific-1992 | Auckland Institute of Technology (Wellesley campus), Auckland; Phillip Institute of Technology (Bundoora campus), Victoria | AUT University (`nz-auckland-aut`); Phillip Institute of Technology (`au-bundoora-pit`) |  |
| south-pacific-1993 | Perth (site not named); Royal Melbourne Institute of Technology; Bond University, Gold Coast | Perth (`au-perth`); RMIT University (`au-melbourne-rmit`); Bond University (`au-gold-coast-bond`) | Perth at city level: its site is not named |
| swerc-1994 | ETH Zurich, Switzerland | ETH Zurich (`ch-zurich-eth`) |  |
| taiwan-2016 | xxxx | Taoyuan (`tw-taoyuan`) | the text is 'xxxx'; the place is in the site's name, 'Asia Chung-Li On Site Regional Contest': Chung-Li (Zhongli) is a district of Taoyuan City (GeoNames has the district as an administrative division, not as a populated place), so the site is at the city of Taoyuan. The contest's site (https://icpc2016.cse.yzu.edu.tw/) says it was held 'by Yuan Ze University, Chung-Li, Taoyuan, Taiwan'; the university is not in the text or the site's name and is not placed |
| urals-round-1-2002 | South Ural State University | South Ural State University (`ru-chelyabinsk-susu`) |  |
| urals-round-1-2003 | South Ural State University, Chelyabinsk | South Ural State University (`ru-chelyabinsk-susu`) |  |
| urals-round-2-2002 | South Ural State University | South Ural State University (`ru-chelyabinsk-susu`) |  |
| urals-round-2-2003 | South Ural State University, Chelyabinsk | South Ural State University (`ru-chelyabinsk-susu`) |  |

## Nodes added

| id | name | type | parent | geonameid | aliases |
|---|---|---|---|---|---|
| `ca-antigonish-stfx` | St. Francis Xavier University | institution | `ca-antigonish` |  | Saint Francis Xavier University, StFX |
| `ca-halifax-saint-marys` | Saint Mary's University | institution | `ca-halifax` |  |  |
| `hu-budapest-elte` | Eötvös Loránd University | institution | `hu-budapest` |  | ELTE, ELTE Faculty of Informatics |
| `us-bourbonnais` | Bourbonnais | city | `us-il` | 4885342 |  |
| `us-bourbonnais-olivet-nazarene` | Olivet Nazarene University | institution | `us-bourbonnais` |  | Olivet Nazarene |
| `us-carbondale` | Carbondale | city | `us-il` | 4235193 |  |
| `us-carbondale-siu` | Southern Illinois University Carbondale | institution | `us-carbondale` |  |  |
| `us-cedar-rapids` | Cedar Rapids | city | `us-ia` | 4850751 |  |
| `us-cedar-rapids-coe` | Coe College | institution | `us-cedar-rapids` |  |  |
| `us-denver-ucd` | University of Colorado Denver | institution | `us-denver` |  | University of Colorado at Denver |
| `us-durango` | Durango | city | `us-co` | 5420241 |  |
| `us-durango-fort-lewis` | Fort Lewis College | institution | `us-durango` |  |  |
| `us-iowa-city` | Iowa City | city | `us-ia` | 4862034 |  |
| `us-iowa-city-uiowa` | University of Iowa | institution | `us-iowa-city` |  |  |
| `us-patchogue-st-josephs` | St. Joseph's College | institution | `us-patchogue` |  |  |
| `us-point-lookout` | Point Lookout | city | `us-mo` | 4404079 |  |
| `us-point-lookout-ozarks` | College of the Ozarks | institution | `us-point-lookout` |  | School of the Ozarks |
| `us-villanova` | Villanova | city | `us-pa` | 5217246 |  |
| `us-villanova-university` | Villanova University | institution | `us-villanova` |  |  |

GeoNames ids were read from the GeoNames dump (cities500.txt and US.txt, downloaded 2026-12-11) by name and state.

Aliases added to existing nodes: `au-melbourne-rmit`: Royal Melbourne Institute of Technology; `ca-calgary-university`: U. of Calgary; `nz-auckland-aut`: Auckland Institute of Technology; `us-fargo-ndsu`: North Dakota State; `us-lincoln-unl`: University of Nebraska - Lincoln; `us-maryville-northwest-missouri`: Northwest Missouri State; `us-murray-state-university`: Murray State; `us-potsdam-clarkson`: Clarkson; `us-rapid-city-south-dakota-mines`: South Dakota School of Mines & Technology; `us-searcy-harding`: Harding; `us-shippensburg-university`: Shippensburg State; `us-waco-baylor`: Baylor; `us-winona-state-university`: Winona State.

## Not placed

### Placeholders that name no place (27)

- mcpc-1993: “satellite sites (not named)” — ACM's 1993-94 list says 'Satellite Sites TBA'; no source on record names them
- mcpc-1995: “(SMSU era; cs.smsu.edu/~mcpc)”
- mcpc-1996: “(SMSU era; cs.smsu.edu/~mcpc)”
- mcpc-1997: “(SMSU era; cs.smsu.edu/~mcpc)”
- ncna-1989: “a number of satellite sites”
- ncna-1992: “distributed sites”
- ncna-1993: “distributed sites”
- ncna-1995: “(UNO era begins)”
- ncna-1996: “(UNO era begins)”
- ncna-1997: “(UNO era begins)”
- pacnw-1995: “(Pacific)”
- rmc-1990: “(UC-Colorado Springs / Weber / Calgary affil.)” — the problem set on record (mountain.txt) names no site
- rmc-1996: “(Mountain)”
- rmc-1997: “(Mountain)”
- seusa-1988: “(rotating host)”
- socal-1981: “(SoCal)”
- socal-1982: “(SoCal)”
- socal-1983: “(SoCal)”
- socal-1984: “(SoCal)”
- socal-1985: “(SoCal)”
- socal-1986: “(SoCal)”
- socal-1987: “(SoCal)”
- socal-1988: “(SoCal)”
- socal-1995: “(SoCal)”
- socal-1996: “(SoCal; Harvey Mudd won 1997)”
- socal-1997: “(SoCal; Harvey Mudd won 1997)”
- taiwan-1994: “(host not recovered)”

### CMS bookkeeping labels (region, championship and division names, codes) (29)

- acpc-2022: “Africa and Arab; ACPC”
- acpc-2023: “Africa and Arab; Administrative Site Location”
- acpc-2025: “Africa and Arab; africa and arab”
- apc-2024: “The 2024 ICPC Asia Pacific Championship”
- apc-2026: “Administrative Site Location; The 2026 ICPC Asia Pacific Championship”
- ethiopia-2016: “Administrative Site Location”
- ethiopia-2017: “Administrative Site Location”
- ethiopia-2018: “Administrative Site Location”
- ethiopia-2019: “Administrative Site Location”
- ivory-coast-2017: “Administrative Site Location”
- kanpur-2023: “Administrative Site Location”
- kanpur-2024: “Administrative Site Location”
- nadc-2021: “ICPC North America Central; ICPC North America East; ICPC North America West; ICPC North America South”
- nena-atlantic-2014: “Administrative Site Location”
- nena-central-2014: “Administrative Site Location”
- nena-central-2016: “Administrative Site Location”
- nena-north-2014: “Administrative Site Location”
- oman-capital-2025: “OCPCCap”
- oman-capital-2026: “OCPCCap”
- oman-coastline-2025: “OCPCCos”
- oman-coastline-2026: “OCPCCos”
- oman-midland-2025: “OCPCSth”
- oman-midland-2026: “OCPCMid”
- oman-oriental-2026: “OCPCOri”
- oman-southern-2025: “OCPCSth”
- poland-2016: “Administrative Site Location”
- poland-2017: “Administrative Site Location”
- senegal-2017: “Administrative Site Location”
- south-pacific-2008: “Administrative Site Location”

### Online contests (nothing changed) (24)

- bapc-2020: “Delft (Online); Administrative Site Location”
- brazil-2020: “Administrative Site Location; Online”
- coimbatore-online-2005: “Internet”
- gny-2020: “Administrative Site Location; Online Contest 1”
- gny-2021: “Online Contest 1; Administrative Site Location”
- hungary-2008: “WWW; Virtual Reality”
- hungary-2010: “Administrative Site Location; Virtual Reality; WWW”
- hungary-2011: “Virtual Reality; Administrative Site Location; WWW”
- hungary-2012: “WWW; Virtual Reality; Administrative Site Location”
- hungary-2014: “Virtual Reality; Administrative Site Location; WWW”
- hungary-2015: “WWW; Administrative Site Location; Virtual Reality”
- hungary-2016: “Administrative Site Location; Virtual Reality; WWW”
- hungary-2017: “WWW; Administrative Site Location; Virtual Reality”
- hungary-2018: “Virtual Reality; Administrative Site Location; WWW”
- hungary-2019: “WWW; Virtual Reality; Administrative Site Location”
- kanpur-2020: “Online; Administrative Site Location (online component)”
- kanpur-2021: “Administrative Site Location; Online”
- nena-2020: “Administrative Site Location; Online NENA”
- nena-2021: “Administrative Site Location; NENA (microsites)”
- vietnam-2021: “Administrative Site Location; online”
- vietnam-2022: “Administrative Site Location; online”
- vietnam-2023: “online; Administrative Site Location”
- vietnam-2024: “Administrative Site Location; online”
- vietnam-2025: “online; Administrative Site Location”

### Croatia-2021 to 2025: online or at the universities is not known (5)

- croatia-2021: “Zagreb, Osijek, Rijeka and Pula”
- croatia-2022: “Zagreb, Osijek, Rijeka and Pula”
- croatia-2023: “Zagreb, Rijeka and Pula”
- croatia-2024: “Zagreb, Rijeka, Pula and Osijek (online contest at four universities)”
- croatia-2025: “Zagreb, Rijeka and Osijek (online contest at three universities)”

### Looked into, not confirmed or in conflict (8)

- nena-1997: “run from **Westfield State College**” — 'run from' names the director's college, not the contest's site; the region's page on record (cs.wsc.ma.edu, the 1998-99 copy) lists several contest sites and names none for 1997
- nigeria-2020: “unofficial; Nigiria” — 'Nigiria' is at most the country; the CMS site is 'ncpc'; whether the contest (21 Jan 2021) ran on site or online was not found (the standings on record and a web search say nothing about a venue)
- nigeria-2021: “unofficial; Administrative Site Location; Nigiria” — 'Nigiria' is at most the country; the CMS site is 'ncpc'; whether the contest ran on site or online was not found (the standings on record and a web search say nothing about a venue)
- scusa-1987: “Baylor (11 Nov 1988, contact poucher@baylor)” — the text is the 1988 contest's note ('11 Nov 1988'); no source on record names the 1987 site (the Rice history page lists Rice's placings only)
- seusa-1993: “University of South Florida, Tampa, FL” — CONFLICT: the text says 'Univ. of North Florida (UNF)', the contest's own scoreboard (news:2bv89p$7n6@suntan.eng.usf.edu, posted from USF on 12 Nov 1993) is headed '1993 Southeast Regional … University of South Florida'; the contest's notes already doubt UNF ('may be carried over from 1992'). Not placed here: the text was corrected and the contest placed at the University of South Florida, Tampa, by tools/fix_places_2026_12_11.py
- seusa-1996: “UCF” — the text 'UCF' is from the progress sheet, whose hosts for this series ran a year late in 1993, 1994 and 1995; nothing on record or found by a web search names the 1996 site. Placed at first, taken back out the same day (Fredrik, 2026-12-11; tools/fix_places_2026_12_11.py)
- socal-1990: “San Diego State (Pacific-southern slot)” — '(Pacific-southern slot)' marks a guess; the Daily Aztec items in the provenance are unread ('Unverified') and a web search found nothing naming the 1990 site
- socal-1991: “San Diego State (Pacific-southern slot)” — '(Pacific-southern slot)' marks a guess; nothing on record or found by a web search names the 1991 site

## To know

- Placed on the text alone, with no source on record that names the site: scusa-1995 (Texas Tech), scusa-1997 (Baylor).
  The text of seusa-1993, of the same bare form, turned out wrong (see above), so these two are the weakest placements
  (kept: Fredrik, 2026-12-11); seusa-1996 (UCF), of the same kind and from a sheet that was a year late for its series,
  was taken back out. shanghai-1996 (Shanghai Univ.) has no source for the site either, but the editions of 1998 to 2001
  are at Shanghai University and its problem-set page was kept there.
- Many of the placed texts are the *planned* site of ACM's lists of 1992-93, 1993-94 and 1994-95 (the contests' own
  provenance says "the list gives what was planned, so the place is not confirmed"): ecna-1992, gny-1992, gny-1993, mausa-1992,
  mausa-1994, mcpc-1992, mcpc-1994, ncna-1994, nena-1992, pacnw-1992, rmc-1994, scusa-1992, scusa-1994, seerc-1992, seusa-1992,
  socal-1992, socal-1993, south-pacific-1992, south-pacific-1993, swerc-1994.
- taiwan-2016: placed at the city (Taoyuan). Its site names the host, Yuan Ze University; an institution node for it and a
  re-pointing of the site is a follow-up if wanted.
- korea-2000 is at `kr-daejeon-kaist`; korea-2001 and korea-2002 sit at `kr-daejeon-kaist-taejon` ("KAIST-Taejon"), a
  duplicate node of the same institute.
- Existing nodes used as they are, whose parent city is wrong in the tree (not changed here): `us-newark-delaware`
  (University of Delaware, under Newark, New Jersey; it is in Newark, Delaware), `us-manhattan-kansas` (Kansas State
  University, under Manhattan, New York; it is in Manhattan, Kansas). `us-kenosha-wisconsin` is named "University of
  Wisconsin" and is UW-Parkside, so the ncna-1994 site keeps the name "University of Wisconsin - Parkside" (as ncna-1999
  does). Manhattan College has two nodes (`us-manhattan-college` under Manhattan, `us-the-bronx-manhattan` under The Bronx);
  the Bronx one is used, since the text says Riverdale.
- nena-atlantic-1998 and nena-atlantic-2001 are still at city level (Halifax, Antigonish) though their text names Saint
  Mary's and St. Francis Xavier, which now have nodes; they have placed sites, so they were not in this task's list.
