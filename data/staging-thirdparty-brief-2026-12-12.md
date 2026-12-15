# Brief: third-party gap-fillers (decision 56), 2026-12-12

You classify one group of document links on THIRD-PARTY hosts for the ICPC contest archive and write ONE
staging file. You do not apply it, do not commit, do not edit catalogue files. The parent applies.

## The rule (Fredrik, 2026-12-08 and later)
- Organisers' documents are all sources; a document on another host (the ETH ACM ProblemSetArchive mirror,
  Codeforces gym/contest attachments, onlinejudge.org, GitHub) becomes a source ONLY IF IT FILLS A GAP: the
  contest it belongs to has no statement from the organisers (for a statement file) or no editorial from the
  organisers (for an editorial file). "Only keep gyms (and similar mirrors) as a statement when that is the best
  we can get." Test data and solution archives are gap-fillers only when the contest's repo lacks them AND the
  repo holds what they contain (`held_in` after LOOKING in the repo, as for organisers' archives); otherwise leave
  them with "the repo <set> does not hold ..." so they can be imported later.
- A gap is judged per kind: statement, editorial, data, solutions. A contest whose sources include an organisers'
  problemset (contains statement) or per-problem statements for all its problems, or whose problem-set repo holds
  the organisers' statements (statements/<set>.pdf from the organisers, see the repo README), has NO statement gap.
  A copy already cited from another third party (Live Archive, a judge copy, icpcarchive.github.io, an earlier
  ETH/gym file) also closes the gap: never add a second third-party copy of the same kind.
- Decide the contest from the document itself, the gym's or page's title and the address, NOT the census key
  (the census lists a link under the contest whose page carries it; gym pages are often cited by several
  contests). A gym that mirrors a contest is the contest's only if its title names that contest and year.
  World Finals and regionals never share problems (Fredrik: "incredibly unlikely").
- Letters: from the repo's status.yaml or the set (no letter-only matching of judge copies: titles must match).
- Every added row gets a `note` that says what it is and that it is a third-party copy filling a gap, e.g.
  "third-party copy filling a gap (no statement from the organisers is held): the ACM ProblemSetArchive mirror at
  ETH Zurich" or "the statements attached to Codeforces gym 100123 '<gym title>'".
- Roles: problemset (contains statement/data/solutions), problem (letter), editorial; reports and results are
  not taken from third parties.

## Where things are
- Shell: mcp__remote-devices__device_bash (ToolSearch "select:mcp__remote-devices__device_bash"). Repos:
  $HOME/mnt/icpc-contests/contests (catalogue), $HOME/mnt/icpc-contests/archive (held copies),
  $HOME/mnt/icpc-problem-archive/<set>/ (problem repos: status.yaml, README.md, statements/).
- Your links: contests/data/staging-thirdparty-2026-12-12.json, ["groups"][<group>]["links"] =
  [{census_contest, page, url}]. Re-check each against the catalogue before adding (another session works in
  parallel); compare addresses percent-decoded, with/without www, http/https, trailing slash.
- Catalogue in Python (from contests/): sys.path.insert(0,'tools'); import catalogue as cat;
  cat.load_series() (contests: id, date, problems: {set}); cat.sources(c); cat.find_source(c,url);
  cat.load_non_mainline() (registry); cat.load_sets() (sets: repo, statement/data/solutions holdings, contests
  with letters, problems with judges). Judge links of problems (codeforces gym ids) are in the sets' problems.
- Held copies: contests/data/resources.json locators {url, resources: {ts: {captures: [{path}]}}} (paths under
  archive/). Read linking pages from these copies; you may fetch small things live (HEAD, a page, a small file).
  Codeforces may refuse scripted fetches: do not work around a refusal or a bot check. Never touch the Wayback
  Machine. pdftotext is installed.
- READ ONLY except your one output file. Each shell call ends within 170 s; keep output small; scratch in
  /tmp/<group>/ (recreate if gone).

## Output
$HOME/mnt/icpc-contests/contests/data/staging-thirdparty-<group>-2026-12-12.json
{"group": "...", "about": "<one paragraph>",
 "added": [{"contest", "url", "from" (linking page), "role", "problem"?, "scope"?, "contains"?, "held_in"?, "note"}],
 "left": [{"contest" (or census key), "url", "why"}],
 "notes": ["doubts, contests missing from the catalogue, mistakes found in existing sources, rulings needed"]}
Every link of your group must end in added or left. Typical left reasons: "no gap: <the organisers' document
already cited/held>", "no gap: a third-party copy is already cited (<url>)", "the repo <set> does not hold ...",
"not a contest document", "no contest <name> in the catalogue".
Before writing assert: no (contest, url) twice; every contest exists; every letter exists; every held_in checked.

## Report back (short)
Counts added by role and left by reason, contests touched, doubts and rulings needed, mistakes found.
