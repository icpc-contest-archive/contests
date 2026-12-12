#!/usr/bin/env python3
"""nena-west-1998: the 1998 RIT preliminary's problem set (RIT_1998.pdf, "RIT Contest Questions 1998"), which was
filed in the nena-1998 repo by mistake, becomes the contest's own set (2026-12-12). The contest's source already
names the file; RIT's page lists it as "1998 RIT Preliminary". Its problems differ from the regional final's."""
import hashlib, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sid = 'nena-west-1998'
names = ['Where are we?', 'Who is on first?', 'Y2K', 'Bits and bits and bits and …', 'Back to BASIC?', 'In, Out, or on the Edge?']
ids = ['p-' + hashlib.sha1(f'{sid}|{k + 1}|{n}'.encode()).hexdigest()[:8] for k, n in enumerate(names)]
q = lambda s: "'" + s.replace("'", "''") + "'"
out = ['# Problem set (DEFINITIONS.md, Problems): holdings, member contests with letter maps, problems.',
       'id: ' + sid, 'repo: icpc-problem-archive/statement-only', 'count: 6', 'statement: full', 'data: none',
       'solutions: none', 'package: none', 'contests:', '- contest: ' + sid, '  letters:']
out += [f"    '{k + 1}': {ids[k]}" for k in range(6)]
out += ['problems:'] + [l for k, n in enumerate(names) for l in ('- id: ' + ids[k], '  name: ' + q(n))]
out += ['provenance:', '- problem numbers and titles from https://www.cs.rit.edu/~icpc/questions/RIT_1998.pdf ("RIT Contest Questions',
        '  1998", listed as "1998 RIT Preliminary" on https://www.cs.rit.edu/~icpc/prob.html); the file had been filed with',
        '  nena-1998 and is held as icpc-problem-archive/statement-only/nena-west-1998 (2026-12-12)']
p = ROOT / 'problemsets' / (sid + '.yaml')
if p.exists(): sys.exit('exists')
p.write_text('\n'.join(out) + '\n')
s = ROOT / 'series' / 'nena-west.yaml'; L = s.read_text().split('\n')
i = L.index('- id: ' + sid); j = next(k for k in range(i + 1, len(L)) if L[k] == '  provenance:')
L[j:j] = ['  problems:', '    set: ' + sid]
s.write_text('\n'.join(L))
print('done')
