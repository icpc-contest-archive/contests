#!/usr/bin/env python3
"""UVa links for titles found in several sets, decided by the statements' text (2026-12-12; Fredrik: compare with the
sources we have to tell which is which). _hunt/uva-2026-12-12/compare_texts.py scored each candidate set by the share of
UVa's word 5-grams found in the statements we hold for it; text-decisions.tsv lists the links taken: one set clearly
ahead, or two sets holding the same text (both linked), and two decided by other evidence (see its basis column).
Text is inserted in place. usage: apply_uva_links_text_2026_12_12.py [--dry-run]"""
import csv, json, re, sys
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parent.parent
H = ROOT.parent / '_hunt/uva-2026-12-12'
DRY = '--dry-run' in sys.argv
U = json.load(open(H / 'crawl.json'))['problems']
norm = lambda t: re.sub(r'[^a-z0-9]', '', (t or '').lower())
NOTE = ('uva links of titles found in several sets, decided by comparing the UVa statement with the held statements '
        '(tools/apply_uva_links_text_2026_12_12.py)')
total, skipped = 0, []
for r in csv.DictReader(open(H / 'text-decisions.tsv'), delimiter='\t'):
    n, sid = r['uva'], r['set']
    f = ROOT / 'problemsets' / f'{sid}.yaml'
    d = yaml.safe_load(open(f))
    rows = [p for p in d['problems'] if norm(p['name']) == norm(U[n]['title'])]
    if len(rows) != 1: skipped.append((n, sid, f'{len(rows)} rows')); continue
    p = rows[0]
    if any(j.get('judge') == 'uva' for j in p.get('judges') or []): skipped.append((n, sid, 'already linked')); continue
    lines = open(f).read().split('\n')
    start = lines.index('problems:')
    i = next(k for k in range(start, len(lines)) if lines[k] == f'- id: {p["id"]}')
    j = i + 1
    while j < len(lines) and lines[j].startswith('  '): j += 1
    ent = ['  - judge: uva',
           f'    url: https://onlinejudge.org/index.php?option=com_onlinejudge&Itemid=8&page=show_problem&problem={U[n]["id"]}',
           f"    id: '{n}'",
           f'    statement_url: https://onlinejudge.org/external/{int(n) // 100}/p{n}.pdf']
    jl = next((k for k in range(i + 1, j) if lines[k] == '  judges:'), None)
    if jl is not None: lines[jl + 1:jl + 1] = ent
    else: lines[j:j] = ['  judges:'] + ent
    if 'provenance:' in lines and f'- {NOTE}' not in lines:
        k = lines.index('provenance:') + 1
        while k < len(lines) and (lines[k].startswith('- ') or lines[k].startswith('  ')): k += 1
        lines[k:k] = [f'- {NOTE}']
    if not DRY: open(f, 'w').write('\n'.join(lines))
    total += 1
print(f'links added {total}; skipped {skipped}')
