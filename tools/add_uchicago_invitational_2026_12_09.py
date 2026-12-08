#!/usr/bin/env python3
"""The University of Chicago Invitational Programming Contest 2012 and 2013 (Fredrik, 2026-12-09):
the precursor of NAIPC. The registry had them as naipc-2012 and naipc-2013; they get their own ids
and names, the serjudging.vanb.org posts as sources, and problem sets read off the statements."""
import hashlib, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
REG = ROOT / 'registry' / 'non-mainline.yaml'
SETS = {
 'uchicago-invitational-2012': ['CosmoCraft', 'Covered Walkway', 'Double Dealing', 'The End of the World', 'Estimation',
        'Juggler', 'Red/Blue Spanning Tree', 'The Red Gem', 'Science!', 'The Worm in the Apple'],
 'uchicago-invitational-2013': ['Winter Roads', 'Can of Worms', 'Automatic Trading', '3D Printer', 'Flooding Fields', 'Goat Ropes',
        'Job Postings', 'Overlapping Maps', 'Unreal Estate', 'Satisfaction Guaranteed', 'Uniform Subtrees'],
}
t = REG.read_text()
if 'id: uchicago-invitational-2012' in t: sys.exit('already applied')
def src(url, note):
    return ['  - url: ' + url, '    roles:', '    - problemset', '    contains:', '    - statement', '    - data', '    - solutions',
            '    url_state: live', "    url_checked: '2026-12-08'", '    note: ' + note]
rep = [
 ('- id: naipc-2012\n  name: 2012 North American Invitational Programming Contest\n',
  '- id: uchicago-invitational-2012\n  name: The University of Chicago Invitational Programming Contest 2012\n'),
 ('  next: naipc-2013\n', '  next: uchicago-invitational-2013\n'),
 ('- id: naipc-2013\n  name: 2013 North American Invitational Programming Contest\n',
  '- id: uchicago-invitational-2013\n  name: The University of Chicago Invitational Programming Contest 2013\n'),
]
for a, b in rep:
    assert t.count(a) == 1, a
    t = t.replace(a, b)
def add(t, cid, urls):
    lines = t.split('\n'); i = lines.index('- id: ' + cid)
    j = next(k for k in range(i + 1, len(lines)) if lines[k].startswith('  reason:'))
    new = []
    for u, n in urls: new += src(u, n)
    new += ['  problems:', '    set: ' + cid]
    return '\n'.join(lines[:j] + new + lines[j:])
t = add(t, 'uchicago-invitational-2012', [('http://serjudging.vanb.org/?p=359', "the judges' post with the problem set, test data and solutions per problem; held in icpc-problem-archive/uchicago-invitational-2012")])
t = add(t, 'uchicago-invitational-2013', [('http://serjudging.vanb.org/?p=467', "the judges' post with the problem set, test data and solutions per problem; held in icpc-problem-archive/uchicago-invitational-2013"),
                             ('http://serjudging.vanb.org/?p=459', 'the problem set and the test data as one password-protected zip; the same files are in the other post')])
REG.write_text(t)
for sid, names in SETS.items():
    L = 'ABCDEFGHIJKLMNOP'
    ids = ['p-' + hashlib.sha1(f'{sid}|{L[k]}|{n}'.encode()).hexdigest()[:8] for k, n in enumerate(names)]
    out = ['# Problem set (DEFINITIONS.md, Problems): holdings, member contests with letter maps, problems.',
           'id: ' + sid, 'repo: icpc-problem-archive/' + sid, 'count: %d' % len(names), 'statement: full', 'data: full',
           'solutions: full', 'package: none', 'contests:', '- contest: ' + sid, '  letters:']
    out += ['    %s: %s' % (L[k], ids[k]) for k in range(len(names))]
    out += ['problems:']
    for k, n in enumerate(names):
        out += ['- id: ' + ids[k], "  name: '%s'" % n if n[0].isdigit() or '!' in n else '  name: ' + n]
    (ROOT / 'problemsets' / (sid + '.yaml')).write_text('\n'.join(out) + '\n')
print('done')
