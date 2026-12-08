#!/usr/bin/env python3
"""Add the news.icpc.global/wf<year>/ pages and the contest data archives they link to
as sources of the World Finals (Fredrik, 2026-12-08). Text insertion, so the file keeps its layout."""
import re, sys, pathlib
F = pathlib.Path(__file__).resolve().parent.parent / 'series' / 'wf.yaml'
B = 'https://icpc.global/worldfinals/problems/%d-ICPC-World-Finals/%s'
NEWS = [2002, 2003, 2004, 2005, 2008, 2009, 2010, 2014, 2017, 2018, 2019, 2020, 2021, 2024, 2025]
DATA = {2011: 'icpc2011data.zip', 2012: 'icpc2012-testdata.tar.gz', 2013: 'icpc2013-data.tar.gz',
        2014: 'icpc2014-data.tar.gz.zip', 2015: 'icpc2015-data.tar.gz', 2016: 'wf2016testdata.tar.bz2',
        2017: 'icpc2017data.tar.bz2', 2018: 'icpc2018data.tar.bz2', 2019: 'icpc2019data.tar.bz2',
        2020: 'icpc2020data.zip', 2021: 'icpc2021data.zip', 2022: 'icpc2022data.zip',
        2023: 'icpc2023data.zip', 2024: 'icpc2024data.zip', 2025: 'icpc2025data.zip'}
lines = F.read_text().split('\n')
text = '\n'.join(lines)
out, cur, done, skipped = [], None, [], []
for ln in lines:
    out.append(ln)
    m = re.match(r'- id: wf-(\d{4})\s*$', ln)
    if m: cur = int(m.group(1)); continue
    if ln == '  sources:' and cur:
        y = cur; add = []
        if y in NEWS:
            u = 'https://news.icpc.global/wf%d/' % y
            if ('url: ' + u) in text: skipped.append(u)
            else:
                add += ['  - url: ' + u, '    roles:', '    - winners', '    - report', '    scope: champion',
                        "    url_state: live", "    url_checked: '2026-12-08'"]; done.append(u)
        if y in DATA:
            u = B % (y, DATA[y])
            if ('url: ' + u) in text: skipped.append(u)
            else:
                add += ['  - url: ' + u, '    roles:', '    - problemset', '    contains:', '    - data',
                        "    url_state: live", "    url_checked: '2026-12-08'",
                        '    note: contest data, linked from https://news.icpc.global/wf%d/' % y,
                        '    held_in: icpc-problem-archive/wf-%d' % y]; done.append(u)
        out += add; cur = None
F.write_text('\n'.join(out))
print('added', len(done)); print('already there', skipped)
want = {'https://news.icpc.global/wf%d/' % y for y in NEWS} | {B % (y, f) for y, f in DATA.items()}
print('not placed (no contest block or no sources list):', sorted(want - set(done) - set(skipped)))
