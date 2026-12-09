#!/usr/bin/env python3
"""Delft's local contests from the CHipCie archive (https://chipcie.wisv.ch/archive/), Fredrik 2026-12-10
("Yes, add!"): the Sjaars Kampioenschap Programmeren (SKP, 2008-2015), renamed Freshmen Programming
Contest (FPC, 2016-2026) - two series under the renaming rule - and the Delft preliminary round of the
NKP: SWEP 1990-1991 and DKP 1992-2004 (folder `vnkp`, voorronde NKP). From 2005 the DKP is the Delft
site of the BAPC preliminaries (bapc-prelims-YYYY) and is not added here.

Rows read off the held copy of the archive page (archive/erc/erc-1990/web-mirror/20261023-live-2d627470/
page.html) into data/delft-local-contests-2026-12-10.json. Per row: problem set -> problemset
(statement), presentation PDF -> editorial, scoreboard -> scoreboard; archives (.zip) are not sources
until a problem-archive repo holds them; photo albums are left; links that answer 404 are left
(2000/vnkp/nk00.pdf, 2003/vnkp/problems.pdf). A row with no document cites the archive page that lists
it. The DKP 2002 row's scoreboard link is 2003's file and is left; the DKP 1998 row's scoreboard is a
Wayback snapshot of 1998-01-21, before the 1998 contest, so it is filed under dkp-1997."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
REG = ROOT / 'registry' / 'non-mainline.yaml'
ROWS = json.load(open(ROOT / 'data' / 'delft-local-contests-2026-12-10.json'))
BASE = 'https://chipcie.wisv.ch'
PAGE = 'https://chipcie.wisv.ch/archive/'
MONTHS = {m: i + 1 for i, m in enumerate('January February March April May June July August September October November December'.split())}
NAMES = {'FPC': 'Freshmen Programming Contest {y}', 'SKP': 'Sjaars Kampioenschap Programmeren {y}',
         'DKP': 'Delfts Kampioenschap Programmeren {y}', 'SWEP': 'SWEP {y}'}
REASON = {
 'FPC': "outside the advancement hierarchy: Delft's contest for first-year students, run by CHipCie; the "
        "Sjaars Kampioenschap Programmeren renamed in 2016 (ruling 2026-12-10)",
 'SKP': "outside the advancement hierarchy: Delft's contest for first-year students (sjaars, first-year "
        "student), run by CHipCie; renamed Freshmen Programming Contest in 2016 (ruling 2026-12-10)",
 'DKP': "the Delft preliminary round of the NKP (CHipCie's folder `vnkp`, voorronde NKP); in the registry "
        "until it is known whether it qualified teams for the NKP (ruling 2026-12-10)",
 'SWEP': "the Delft preliminary round of the NKP before the name DKP (CHipCie's folder `vnkp`); in the "
         "registry until it is known whether it qualified teams for the NKP (ruling 2026-12-10)",
}
LEFT = {'/archive/2000/vnkp/nk00.pdf', '/archive/2003/vnkp/problems.pdf'}
ROLE = {'Problem Set': 'problemset', 'Presentation': 'editorial', 'Scoreboard': 'scoreboard'}

t = REG.read_text()
if '- id: fpc-2016\n' in t:
    sys.exit('already applied')

def q(s):
    return "'" + s.replace("'", "''") + "'"

def date(row):
    d = row['date'].strip()
    if not d:
        return None
    month, day = d.split()
    day = day.split('-')[-1]
    return '%04d-%02d-%02d' % (row['year'], MONTHS[month], int(day))

contests = {}
for row in ROWS:
    pre = row['name'].lower()
    if pre == 'dnakp':
        continue
    cid = '%s-%d' % (pre, row['year'])
    srcs = []
    for href, title in row['links']:
        href = href.strip('"')
        if href.startswith('http') and 'web.archive.org' not in href:
            continue                                  # photo albums
        if href in LEFT or href.endswith('.zip') or title not in ROLE:
            continue
        if cid == 'dkp-2002' and href == '/archive/2003/vnkp/scoreboard.png':
            continue
        if 'web.archive.org' in href:
            ts, orig = href.split('/web/')[1].split('/', 1)
            contests.setdefault('dkp-1997', {'srcs': []})['srcs'].append(
                (orig.replace(':80/', '/'), 'scoreboard', ts,
                 "CHipCie's archive page links this Wayback snapshot (1998-01-21) on its DKP 1998 row; "
                 "the snapshot is older than the 1998 contest, so it shows DKP 1997"))
            continue
        srcs.append((BASE + href, ROLE[title], None, None))
    c = contests.setdefault(cid, {'srcs': []})
    c.update(name=NAMES[row['name']].format(y=row['year']), date=date(row), pre=row['name'], year=row['year'])
    c['srcs'] = srcs + c['srcs']

ids = sorted(contests, key=lambda i: (i.rsplit('-', 1)[0], int(i.rsplit('-', 1)[1])))
lines = []
for k, cid in enumerate(ids):
    c = contests[cid]
    lines += ['- id: ' + cid, '  name: ' + c['name']]
    if c['date']:
        lines.append("  date: '%s'" % c['date'])
    lines.append('  cms_ids: []')
    nxt = ids[k + 1] if k + 1 < len(ids) and ids[k + 1].rsplit('-', 1)[0] == cid.rsplit('-', 1)[0] else None
    if nxt:
        lines.append('  next: ' + nxt)
    lines.append('  sources:')
    srcs = c['srcs'] or [(PAGE, 'web', None, None)]
    for url, role, as_of, note in srcs:
        lines += ['  - url: ' + url, '    roles:', '    - ' + role]
        if role == 'problemset':
            lines += ['    contains:', '    - statement']
        if as_of:
            lines.append("    as_of: '%s'" % as_of)
        if note is None:
            note = ("the organisers' archive page lists the contest with its date (read 2026-12-10)" if role == 'web'
                    else "published on the organisers' site, linked from %s (added 2026-12-10); not read yet" % PAGE)
        lines.append('    note: ' + q(note))
    lines.append('  reason: ' + q(REASON[c['pre']]))
REG.write_text(t.rstrip('\n') + '\n' + '\n'.join(lines) + '\n')
print(len(ids), 'contests;', sum(len(contests[i]['srcs']) or 1 for i in ids), 'sources')
