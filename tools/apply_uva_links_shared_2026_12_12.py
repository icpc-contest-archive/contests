#!/usr/bin/env python3
"""Follow-up to apply_uva_links_2026_12_12.py: titles found in several sets that are one problem (one id).

The first run linked a title found in several sets only when exactly one set was confirmed; when those sets share the
problem (the same id, e.g. the 2000 set shared by nwerc, swerc and mcerc), several are confirmed and nothing was linked.
Here such a title is linked when every set with it holds the same problem id and at least one set is confirmed.
Original description follows.

Add `uva` judge links matched by title (2026-12-12; ruling: add the confident links).

The UVa problem list is crawled from onlinejudge.org (_hunt/uva-2026-12-12/crawl.json; uHunt's API answered 502).
A UVa problem is linked to a catalogue problem when its title equals the problem's name (letters and digits, case
ignored), the title is unique on UVa, and the set is confirmed: either another problem of the same set matched within
30 UVa numbers, or UVa files the problem under a contest category naming the set's year. Titles matching several sets
are linked only when exactly one of them is confirmed that way. Rows sharing the problem's id in other sets get the
same link. Text is inserted in place, so the files keep their layout. usage: apply_uva_links_2026_12_12.py [--dry-run]"""
import collections, glob, json, re, sys
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parent.parent
DRY = '--dry-run' in sys.argv
crawl = json.load(open(ROOT.parent / '_hunt/uva-2026-12-12/crawl.json'))
U = crawl['problems']
norm = lambda t: re.sub(r'[^a-z0-9]', '', (t or '').lower())
NOTE = 'uva links matched by title, confirmed by neighbouring UVa numbers or a UVa contest category (tools/apply_uva_links_2026_12_12.py, tools/apply_uva_links_shared_2026_12_12.py)'

sets = {}
for f in sorted(glob.glob(str(ROOT / 'problemsets/*.yaml'))):
    d = yaml.safe_load(open(f)); sets[d['id']] = (f, d)
bytitle = collections.defaultdict(list)          # norm name -> [(set, row)]
byid = collections.defaultdict(list)             # problem id -> [(set, row)]
for sid, (f, d) in sets.items():
    for p in d.get('problems') or []:
        bytitle[norm(p.get('name'))].append((sid, p)); byid[p['id']].append((sid, p))
ut = collections.defaultdict(list)
for n, v in U.items(): ut[norm(v['title'])].append(n)

def year_ok(n, sid):
    ys = [m.group(1) for c in U[n]['cats'] for m in [re.search(r'(\d{4})', c)] if m and c.startswith(('ACM-ICPC World Finals', 'ACM-ICPC Dhaka', 'Western'))]
    return any(y in sid for y in ys)
cand = {}                                         # uva number -> candidate sets
for n, v in U.items():
    t = norm(v['title'])
    if not t or len(ut[t]) != 1 or t not in bytitle: continue
    cand[n] = sorted({s for s, _ in bytitle[t]})
one = collections.defaultdict(set)
for n, ss in cand.items():
    if len(ss) == 1: one[ss[0]].add(int(n))
picked = {}
for n, ss in cand.items():
    ok = [s for s in ss if any(abs(m - int(n)) <= 30 and m != int(n) for m in one[s]) or year_ok(n, s)]
    rows_ids = {p['id'] for s, p in bytitle[norm(U[n]['title'])]}
    if len(ss) > 1 and len(rows_ids) == 1 and ok: picked[n] = ok[0]

edits = collections.defaultdict(list)             # set -> [(problem id, uva number)]
skipped = collections.Counter()
for n, sid in picked.items():
    rows = [p for s, p in bytitle[norm(U[n]['title'])] if s == sid]
    if len(rows) != 1: skipped['two problems of that title in the set'] += 1; continue
    p = rows[0]
    if any(j.get('judge') == 'uva' for j in p.get('judges') or []): skipped['already linked'] += 1; continue
    for s2, p2 in byid[p['id']]:
        if not any(j.get('judge') == 'uva' for j in p2.get('judges') or []):
            if (p['id'], n) not in edits[s2]: edits[s2].append((p['id'], n))

def entry(n, ind):
    v = U[n]
    return [f'{ind}- judge: uva',
            f'{ind}  url: https://onlinejudge.org/index.php?option=com_onlinejudge&Itemid=8&page=show_problem&problem={v["id"]}',
            f"{ind}  id: '{n}'",
            f'{ind}  statement_url: https://onlinejudge.org/external/{int(n) // 100}/p{n}.pdf']

total = 0
for sid, items in sorted(edits.items()):
    f, d = sets[sid]
    lines = open(f).read().split('\n')
    try: start = lines.index('problems:')
    except ValueError: skipped['no problems section'] += 1; continue
    for pid, n in items:
        i = next(k for k in range(start, len(lines)) if lines[k] == f'- id: {pid}')
        j = i + 1
        while j < len(lines) and lines[j].startswith('  '): j += 1        # end of the row
        jl = next((k for k in range(i + 1, j) if lines[k] == '  judges:'), None)
        if jl is not None:
            lines[jl + 1:jl + 1] = entry(n, '  ')
        else:
            lines[j:j] = ['  judges:'] + entry(n, '  ')
        total += 1
    # provenance line
    if 'provenance:' in lines and f'- {NOTE}' not in lines:
        k = lines.index('provenance:') + 1
        while k < len(lines) and (lines[k].startswith('- ') or lines[k].startswith('  ')): k += 1
        lines[k:k] = [f'- {NOTE}']
    if not DRY: open(f, 'w').write('\n'.join(lines))
print(f'picked {len(picked)} UVa problems; links added {total} in {len(edits)} sets; skipped {dict(skipped)}')
