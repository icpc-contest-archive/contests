# Websites are published (2026-12-12)

Ruling of 2026-12-12, which takes back decision 6 of 2026-11-24 ("The archived websites are not
published"). Baked locally into five new replay shards. Nothing is committed or pushed.

## The ruling

Fredrik, on source `27652d946d25` (nordic.icpc.io/ncpc2005, "not published"): "I see not reason to not
publish our copy of what is **public** webpages", then "Yes, sounds good" and "do it!" to these terms:

- Our copy of a public website is published: the crawled pages and their assets.
- Statement, data and solution files inside a crawl are left out (ruling of 2026-12-06: statements
  stay private; their home is the ICPC Problem Archive).
- Crawls of hosts that are excluded from the Wayback Machine are left out.

Why decision 6 is taken back: it recorded the premise of a question about local links ("We don't want
to *publish* those website, but should they not be linked through the local pages served by
`tools/serve.py`?"). Publishing was never put as a question. Before 2026-11-24 the About page gave size
as the reason ("too big for GitHub Pages, so it is not published yet"). `reports/decisions-2026-11-24.md`
is not edited; this report and DEFINITIONS.md ("What is published") carry the new rule.

## What was built

- **`replay/tools/bake_sites.py` 1.2** bakes each crawl into a static copy:
  `s/<contest>/<crawl>/` in a website shard, with an `index.html` that forwards to the crawl's first page.
  - Pages are transcoded to UTF-8 and get the archive's banner, `noindex` and a canonical link.
  - Pictures, style sheets and fonts are stored once per shard, under `s/_assets/`.
  - A link to something that is not in the copy leads to the Wayback Machine at the page's own time
    (snapshot crawl) or to the address itself (live crawl).
  - Session and access tokens are redacted, as in `bake.py`.
- **Shards:** `replay/sites-shards.json` gives every contest a shard, filled by year to 850 MB. A contest
  never moves; a new contest goes to the last shard.
- **Site:** `contests/tools/build_site.py` reads `data/sites-index.json`; a source's page links
  *open our copy of the website* to the published copy. A local build still plays the whole crawl back.
- **Records:** DEFINITIONS.md, `replay/README.md`, a note at `SHARDS` in `bake.py`.

## Result

| shard | contests of | crawls | on disk |
| --- | --- | --- | --- |
| replay-5 | 1977 to 2014 | 1,196 | 903 MB |
| replay-6 | 2014 to 2018 | 449 | 838 MB |
| replay-7 | 2018 to 2022 | 432 | 874 MB |
| replay-8 | 2022 to 2025 | 247 | 874 MB |
| replay-9 | 2025 to 2026 | 125 | 293 MB |

- **Published:** 2,449 crawls of 1,876 contests; 47,493 pages; 21,437 uses of pictures, style sheets and
  fonts (13,492 files in the shards, each kept once per shard).
- **Left out of the published copies:** 13,129 documents and files, 2,964 scripts, 49 statement pages.
- **Crawls not published (532):** 332 whose front page is a shell or an error page and 105 empty crawls
  (neither counts as a website copy on the site); 58 on excluded hosts; 37 that hold files only.
- **Site:** 3,529 source pages now open a published website. Source 27652d946d25 opens
  `replay-5/s/nordic-2005/2026-09-04-live-8028ebef/`.

## Checks

- Every sixth page (8,300 pages, 111,529 relative links): all resolve to a file in the shard, apart
  from 16 `mailto:` links written as character entities, which are not file links.
- No page carries a script that runs.
- File types in the shards: HTML, pictures, CSS and fonts only.
- `tools/validate.py`: 0 errors. `build_site.py` builds; the link check (`--check-links`) and the tests
  were not run here (the build takes longer than this shell allows; pytest is not installed in it).

## Choices made on the way

- **Scripts are removed from pages**, script elements included. The result pages keep inline scripts;
  for whole websites that would run other people's trackers and redirects under our address. A page
  that draws its content with a script shows less than the crawl holds.
- **Statement pages:** a page cited as `problem` is always left out. A page cited as `problemset` (not a
  names list) is left out only when it reads like the statements (input/output named three times or
  more, fewer than three links to document files); a page that hands out the set's files is a list and
  is published. 49 pages are left out by this.
- **A crawl that starts at a file, a picture or a statement page** opens at its shallowest page.
- **Framesets** get no banner (it would break them); their frames carry it. 518 pages.
- **Repository names** `replay-5` to `replay-9` follow `replay-4`. A new year shard of `bake.py` takes
  the next free number.

## Open

1. **Excluded hosts, 58 crawls:** acmgnyr.org (29, Greater New York), hsin.hr (20, Croatia),
   codeforces.com (7), dl.acm.org (1), cgi.cse.unsw.edu.au (1). The Codeforces ones are pages of a host
   whose exclusion is not the contest organisers'. Publishing the GNY and Croatian sites would take the
   organisers' word.
2. **PDFs that are not statements** (results sheets, posters, reports) inside crawls are not published
   unless a contest cites them. 7,564 PDF, PostScript and Word files are in the crawls.
3. **A source that is an inner page of a crawl** opens the crawl's first page, not that page (the local
   playback does the same).
4. **The roughly 240 web-only sources whose page states results** (the question this started from) are
   now readable in public, but are still filed as `web`, so they do not count as results. nordic-2005,
   -2015, -2023 and -2024 are among them.
5. **replay-5 is at 903 MB**, above the 850 MB target (the estimate does not count the banner and file
   system overhead). It holds contests to 2014 and will not grow much.

## To publish

```
bash ~/Claude/icpc-contests/03_website_shards.sh
```

creates the five repositories, pushes them and turns on Pages. Then commit `replay`
(`tools/bake_sites.py`, `tools/bake.py`, `README.md`, `sites-*.json`) and `contests`
(`tools/build_site.py`, `DEFINITIONS.md`, `data/sites-index.json`, this report) and push.
