# Brief: organisers' and other files the problem repos hold but the catalogue does not cite (decision 56), 2026-12-14

The census of decision 56 only listed links on hub pages it knew. The problem repos were filled from many other
addresses (their commit messages say "Add material from <address> (fetched/Wayback …)"). 659 such addresses in
450 repos are cited by no contest of the repo's set. You CLASSIFY one group of them and write ONE staging file.
You do not apply it, do not commit, do not edit catalogue files. The parent applies. Fredrik: "Agreed, A".

## Your rows
contests/data/staging-repo-provenance-2026-12-14.json = list of {repo, contests (the contests using the repo's
set; for the multi-contest repo `statement-only` the one contest the commit names), url, subject (the commit
message), cited_by_other_contests, left_by_an_earlier_plan}. Your group's hosts:
contests/data/staging-repo-provenance-groups-2026-12-14.json[<group>]; a row is yours if the host of its url
(lower case, without www., port kept) is in that list. Every one of your rows must end in `added` or `left`.

## Rules (in force; Fredrik's rulings)
1. Organisers' documents are all sources of the contest they belong to (a host run by the contest, its region,
   its university or its judges; the organisers' GitHub repositories; the jury's own repositories). The year
   and contest in the document must match. A first phase / preliminary / round is a contest of its own.
2. A file on a third-party host (ETH ProblemSetArchive mirror, Codeforces gyms/attachments, onlinejudge.org /
   UVa / Live Archive, icpcarchive.github.io, serjudging.vanb.org, acm.shu.edu.cn, outsiders' GitHub
   collections, uDebug, judges) becomes a source ONLY if it fills a gap: the contest has nothing of that kind
   (statement / editorial / data / solutions) from the organisers AND no third-party copy of that kind is
   already cited. Never a second third-party copy of the same kind. Its note says "third-party copy filling
   a gap (…)". Copies on Baylor (icpc.baylor.edu, cs.baylor.edu) of files cited on the organisers' host stay
   out (2026-12-10).
3. Not sources: contest-system archives with team submissions (BOCA databases, run logs), teams' own files,
   photographs, junk; solution collections imported into submissions/ folders.
4. Roles (one per source): problemset (whole set; `contains` from statement, data, solutions, package;
   `scope: practice session` or a division), problem (one problem; `problem: <letter>` from the repo's
   status.yaml, matched by title), editorial (solution slides, analyses, judges' comments), report
   (information/time-limit sheets, team instructions, rules, posters, judge reports, statistics), scoreboard,
   standings, winners, teams, web. A page whose content is the contest's problem list with the statements
   is a problemset (precedent: gny-1997 problems.shtml, tehran-2003 problems page). `held_in` only on
   problemset/problem rows; `contains` only on problemset/problem.
5. held_in: icpc-problem-archive/<repo> when the repo holds what the file contains — LOOK in the repo
   (README says which files came from where; statements/, data/, problems/, solutions/, editorials/).
6. A directory or hub address (ends in /, an index page, a GitHub repository root, a Google Drive folder):
   decide what it is. If it is the organisers' page of the contest's materials, it can be a source itself
   (problemset if it lists the problems/statements; web if it is the contest site; for a GitHub repository
   of the organisers or jury: problemset with contains). Then find the files the repo took from it (README,
   commit message) and check each file address against the catalogue: add the uncited organisers' files,
   each with its own role. Report directories you could not resolve.
7. left_by_an_earlier_plan rows: read the why in contests/data/published-documents-2026-12-08*.json `left`
   lists; keep it unless it is plainly wrong (then say so in notes).
8. cited_by_other_contests rows: the address is cited by a contest outside this set. Decide whose it is from
   the document; if it belongs to this set's contest(s) too (a shared set: a shared set's statement, data and
   editorial go to every contest using the set), add it; if it was filed on the wrong contest, say so in notes.
9. Shared sets: add the row once per contest using the set (the `contests` list), unless the document names
   only one of them (then only that one, and say so).
10. Compare addresses percent-decoded, with and without www, http/https, trailing slash, before adding; also
   a redirect target already cited counts as cited. Another session works in parallel: re-check at the end.
11. Read the file when a held copy exists (contests/data/resources.json locators -> archive/<path>) or the
   repo's own copy (the repo file IS the document; use it to decide title, year, letters). pdftotext is
   installed; zip/tar list with Python. You may fetch small things live (HEAD, a page). Do not download large
   files. A refusal (403, bot check, bad certificate) is never worked around; record it. Never touch the
   Wayback Machine.
12. Every added row gets a `note` saying what the document is and, for third-party rows, that it fills a gap.

## Where things are
- Shell: mcp__remote-devices__device_bash (ToolSearch "select:mcp__remote-devices__device_bash").
  $HOME/mnt/icpc-contests/contests (catalogue), $HOME/mnt/icpc-contests/archive (held copies; never git
  status/diff there), $HOME/mnt/icpc-problem-archive/<repo>/ (problem repos).
- Catalogue in Python (run from contests/): sys.path.insert(0,'tools'); import catalogue as cat;
  cat.load_series() (dict series_id -> {'contests': [...]}, contest: id, date, problems: {set}, sources);
  cat.sources(c); cat.find_source(c,url); cat.load_non_mainline(); cat.load_sets().
- READ ONLY except your one output file. Never git add/commit/reset/checkout, never run tools/apply_*.py,
  build_resources.py or enrich_from_archive.py. Each shell call ends within 170 s; keep output small.
  $HOME's disk is full: scratch only in /tmp/<group>/ (recreate if gone). Never `ls` $HOME/mnt/icpc-contests.

## Output
$HOME/mnt/icpc-contests/contests/data/staging-provenance-<group>-2026-12-14.json, written once, complete:
{"group", "about": "<one paragraph>",
 "added": [{"contest", "url", "from" (the page linking it, or ""), "role", "problem"?, "scope"?,
   "contains"?, "held_in"?, "note"}],
 "left": [{"contest" (or repo), "url", "why"}],
 "notes": ["doubts, contests missing from the catalogue, mistakes in existing sources or repos, rulings needed"]}
Before writing assert: no (contest, url) twice; every contest exists; every letter exists in the set;
held_in only on problemset/problem rows and checked in the repo; every row of your group is in added or left
(a directory resolved into files counts as handled when the directory itself is in added or left).

## Report back (short)
Counts added by role, left by reason, contests touched, doubts and rulings needed, mistakes found. Do not
paste the plan.
