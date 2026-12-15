# Brief for classifying one group of organisers' hosts (decision 56), 2026-12-12

You are preparing one slice of "decision 56" of the ICPC contest archive: documents the organisers
published become sources of their contest. You CLASSIFY your group's uncited document links and write ONE
staging file. You do not apply it, do not commit, do not run git commands that write. The parent applies.

## Where things are
- Shell: mcp__remote-devices__device_bash (load with ToolSearch "select:mcp__remote-devices__device_bash").
  Repos: $HOME/mnt/icpc-contests/contests (catalogue), $HOME/mnt/icpc-contests/archive (held copies),
  $HOME/mnt/icpc-problem-archive/<set>/ (problem repos; status.yaml lists problems: / practice-problems:
  with label, short_name, name).
- NEVER run `ls` on $HOME/mnt/icpc-contests itself. Each shell call must end within 170 s; keep output
  small. Background jobs do not survive a call. /tmp is small and is wiped now and then: keep scratch in
  /tmp/<your-group>/ and recreate it if gone.
- Another session and sibling agents work in the same repos. READ ONLY except your one output file. Never
  git add/commit/reset/checkout, never run tools/apply_*.py, build_resources.py, enrich_from_archive.py,
  never edit series/*.yaml, registry/*.yaml or problemsets/*.yaml.
- Census: contests/data/hub-sweep-2026-12-04/document-links.json = {"contests": {contest_id: {page_url:
  [link, ...]}}}. YOUR LINKS are already extracted: contests/data/staging-remaining-2026-12-12.json,
  ["groups"][<your group>]["links"] = [{census_contest, page, url}] (uncited and in no plan as of
  2026-12-12; still check before adding, since another session works in parallel). When checking, COMPARE ADDRESSES PERCENT-DECODED (urllib.parse.unquote), with and without www and http/https, ignoring
  a trailing slash: the census spells some addresses differently from the catalogue.
  Also skip links already in a `left` list of contests/data/published-documents-2026-12-08*.json.
- Catalogue in Python (run from contests/): sys.path.insert(0,'tools'); import catalogue as cat;
  series=cat.load_series() (contests are series[sid]['contests']: id, date, problems: {set}); cat.sources(c);
  cat.find_source(c,url); cat.load_non_mainline() gives the registry contests (local and other
  non-mainline contests); problem sets: cat.load_sets().
- Held copies: contests/data/resources.json {"locators": {id: {"url", "resources": {ts: {"captures":
  [{"path"}]}}}}} (paths relative to archive/); site captures: archive/<series>/<contest>/website/<capture>/
  site-manifest.json {"pages": {url: {"file", "status"}}} with files under .../files/<file>. Read the linking
  page's HTML from these copies to get each link's text and context.
- You may fetch small things from the live host with curl (HEAD, an HTML page, a file of a few kB). Do not
  download large files. If a site refuses (403, bot check, bad certificate), do not work around it; record
  it. Never touch the Wayback Machine (web.archive.org).

## Rules
1. On an organisers' host everything published becomes a source of the contest it belongs to.
2. The year AND the contest in the address must match the contest. The census key is often wrong (index
   pages list many years; a page copied from last year carries last year's links). Decide from the address
   and the linking page's own text. A first phase / preliminary / round is a contest of its own. If the
   right contest is in neither the catalogue nor the registry, leave the link with the reason "no contest
   <name> <year> in the catalogue" and list such contests once in `notes` with their link counts.
3. Roles (one per source): problemset (whole set; `contains` any of statement, data, solutions, package;
   `scope: practice session` or a division; information sheets, time-limit sheets, team instructions and
   rules are NOT problemset but `report` with that scope — Fredrik 2026-12-11), problem
   (one problem's file; `problem: <letter>`; contains as above), scoreboard (final, per-problem cells),
   frozen_scoreboard, standings (totals only), rankings, winners, teams, report (run lists, clarifications,
   statistics, judge reports, slides, press releases, rules), editorial (solution slides, analyses), web.
   A source covering only a part (one site, one division) gets `scope` saying which.
4. Archives (zip, tar, rar, tgz, 7z) and test data are recorded, not captured: they need
   `held_in: icpc-problem-archive/<set>`, allowed only after you LOOK in the repo: the set's folder exists
   and has non-empty data/<short_name>/ or problems/<short_name>/ for every problem the archive covers (for
   a practice archive: every practice problem). Set id = the contest's problems.set. If the repo does not
   hold it, leave the link with "the repo <set> does not hold ..." (or "no repo <set>").
5. A per-problem file gets the letter the REPO's status.yaml gives the problem (match by title/short name).
   In two-division sets labels read "A/B" or "D/–": use the contest's own division letter.
6. Loose single test files (.in, .out, .ans, .dat, single source files) are NOT sources: count them per
   contest and folder under "loose".
7. Team submissions and teams' own files (home directories) are not sources: Fredrik's ruling is one
   source per edition citing the page that lists them, role report, scope "teams' home directories", with
   a note of how many archives it links — add that one page (if not cited), not the archives. Photographs
   are left. Junk (.db, editor backups) is left.
8. A link inside an HTML comment, or not visibly linked, is left. Strip <!-- --> first.
9. Census fault: when the linking page's address has no trailing slash and is a directory, the census
   resolved its links one folder too high. Check suspicious addresses against held copies or with a HEAD
   request and use the corrected address (then check again whether it is already cited).
10. A file's name is a weak guide. Where a held copy exists, read it (pdftotext is installed; zip/tar can be
   listed with Python) and classify from content. Otherwise from the link's text and address.
11. Same file at two addresses: take the one existing sources of that contest use, else the one naming the
   year; leave the other with that reason.
12. Fredrik: it is very unlikely that a World Finals shares problems with a regional.
13. A file on a host that is plainly not the organisers' (a newspaper, a file-sharing site, a judge or a
   personal page of an outsider) is left with the reason "third-party host: <what>"; list press articles
   in `notes` (contest, url, linking page) for the parent to decide.
14. A held copy that is an HTML page (error page, bot check, a site's home page, a viewer page) where the
   address is a document is NOT the document: classify from the link text and say so in `notes`.
15. Census fault (rule 9) often produces a misspelled address of a file the contest ALREADY cites: then
   leave it with "census fault: <cited address> already cited".

## Output
One file, written once, complete:
$HOME/mnt/icpc-contests/contests/data/staging-published-<group>-2026-12-12.json
{"group": "...", "about": "<one paragraph: what the files are, how contest/role/letter were decided>",
 "added": [{"contest": id, "url": link, "from": linking page url, "role": role, "problem": letter?,
   "scope": text?, "contains": [..]?, "held_in": "icpc-problem-archive/<set>"?}],
 "left": [{"contest": id or census key, "url": link, "why": reason}],
 "loose": [{"contest": id, "folder": url, "count": n, "types": {...}}],
 "notes": ["doubts, letters that differ, contests missing from the catalogue, mistakes found in existing
   sources, rulings needed"]}
Every link of your group must end in added, left or loose (or be already cited). Before writing,
assert: no (contest, url) twice; every contest id exists (catalogue or registry; say in notes which are
registry); every `problem` letter exists in the set; every held_in was checked in the repo.

## Report back (your final message, short)
Counts by role, counts left by reason, contests touched, every doubt and ruling Fredrik must make, any
mistake you found in existing catalogue sources. Do not paste the plan.
