#!/usr/bin/env python3
"""DKP 2015 (Fredrik 2026-12-10: "take a deeper look"). chipcie.wisv.ch/archive/2015/dkp/dkp2015.pdf
holds the eleven statements of bapc-prelims-2015 under working titles and in another order (the
edition of the Leiden solutions talk of 19 September 2015); DKP 2015 used the shared set.
Sets the scope and a provenance line on the problem-set source. Idempotent."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import catalogue as cat

URL = 'https://chipcie.wisv.ch/archive/2015/dkp/dkp2015.pdf'
SCOPE = ('the Leiden (LKP) edition of the shared set: the same eleven statements under working '
         'titles and in another order')
NOTE = ('read 2026-12-10: the statements of the set under working titles, the edition of the Leiden '
        'solutions talk (tools/apply_dkp_2015_2026_12_10.py)')

ser = cat.load_series()
doc = ser['bapc-prelims']
c = next(c for c in doc['contests'] if c['id'] == 'bapc-prelims-2015')
s = cat.find_source(c, URL)
s['scope'] = SCOPE
if NOTE not in (s.get('note') or ''):
    s['note'] = ((s['note'] + '; ') if s.get('note') else '') + NOTE
cat.dump_series('bapc-prelims', doc, 'apply_dkp_2015_2026_12_10.py')
print('bapc-prelims-2015:', URL, 'scoped')
