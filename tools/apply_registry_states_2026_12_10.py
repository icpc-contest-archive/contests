#!/usr/bin/env python3
"""URL states and held copies for sources of contests in the non-mainline registry, which
tools/apply_url_states.py and tools/enrich_from_archive.py do not touch. Reads a capture run's
url-states report as it is, sets url_state / url_checked (and as_of where the run recorded a Wayback
snapshot), and lists the copies data/resources.json holds for the address under the contest's folder.

usage: python3 tools/apply_registry_states_2026_12_10.py ../archive/reports/url-states-<run>.json"""
import json, pathlib, sys, yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import catalogue as cat
ROOT = pathlib.Path(__file__).resolve().parent.parent
REG = ROOT / 'registry' / 'non-mainline.yaml'
rows = json.load(open(sys.argv[1]))
text = REG.read_text()
doc = yaml.safe_load(text)
byid = {c['id']: c for c in doc['non_mainline_contests']}
res = json.load(open(ROOT / 'data' / 'resources.json'))['locators']
copies = {}
for v in res.values():
    for r in v.get('resources', {}).values():
        for c in r.get('captures', []):
            copies.setdefault(v['url'], []).append(c['path'])
# Edit the text in place (yaml.dump would re-wrap other contests' lines): each source's block in a
# contest's entry gets the new keys after its last line.
lines = text.split('\n')
def span(cid):
    i = lines.index('- id: ' + cid)
    j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith('- id: ')), len(lines))
    return i, j
n = a = 0
for r in rows:
    c = byid.get(r['contest'])
    if not c or not cat.find_source(c, r['catalogue_url']):
        continue
    i, j = span(r['contest'])
    k = next(k for k in range(i, j) if lines[k] == '  - url: ' + r['catalogue_url'])
    e = k + 1
    while e < j and lines[e].startswith('    '):
        e += 1
    block = lines[k:e]
    if any(l.startswith('    url_state:') for l in block):
        continue
    add = ["    url_state: %s" % r['state'], "    url_checked: '%s'" % r['checked']]
    if r.get('wayback_timestamp') and not any(l.startswith('    as_of:') for l in block):
        add.append("    as_of: '%s'" % r['wayback_timestamp'])
    pre = r['contest'].rsplit('-', 1)[0] + '/' + r['contest'] + '/'
    paths = sorted(p for p in copies.get(r['catalogue_url'], []) if p.startswith(pre))
    if paths:
        add.append('    archived:')
        add += ['    - ' + p for p in paths]
        a += len(paths)
    lines[e:e] = add
    n += 1
REG.write_text('\n'.join(lines))
yaml.safe_load(REG.read_text())
print(n, 'sources given a state;', a, 'copies listed')
