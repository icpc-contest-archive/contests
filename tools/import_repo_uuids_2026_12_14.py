"""UUIDs into the catalogue, 2026-12-14.

  1. every problems/<short_name>/problem.yaml in icpc-problem-archive whose uuid the catalogue row lacks
     (repo-uuid-scan.json, 'add'), and the rows whose UUID was made up (set provenance "new UUIDs")
     where the repo holds a package with a different one ('conflict', cur_kind minted)
  2. the old Kattis UUIDs of the nine problems matched by their accepted solutions (cat3-plan.json),
     wf-2000 Internet Bandwidth included: its package takes the old Kattis UUID too, so the repo's
     a740070d... is not imported

    python3 tools/import_repo_uuids_2026_12_14.py repo-uuid-scan.json cat3-plan.json
"""
import json, re, sys
scan, cat3 = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
UUID = re.compile(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$')
for k in ('add', 'conflict'):
    bad = [x for x in scan[k] if not UUID.match(x['uuid'])]
    for x in bad: print('not a UUID, skipped:', x['repo'], x['sn'], repr(x['uuid']))
    scan[k] = [x for x in scan[k] if UUID.match(x['uuid'])]
skip = {(x['set'], x['pid']) for x in cat3}
todo = {}
for x in scan['add']:
    if (x['set'], x['pid']) not in skip:
        todo.setdefault(x['set'], []).append((x['pid'], None, x['uuid']))
for x in scan['conflict']:
    if x['cur_kind'] == 'minted':
        todo.setdefault(x['set'], []).append((x['pid'], x['cur'], x['uuid']))
for x in cat3:
    todo.setdefault(x['set'], []).append((x['pid'], x['cur'], x['new']))
added = replaced = 0
for s, rows in sorted(todo.items()):
    path = f'problemsets/{s}.yaml'
    t = open(path).read()
    for pid, cur, new in rows:
        if cur:
            pat = re.compile(r'^(- id: %s\n(?:  .*\n|    .*\n)*?)  uuid: %s\n' % (re.escape(pid), re.escape(cur)), re.M)
            t, k = pat.subn(r'\g<1>  uuid: %s\n' % new, t); replaced += k
        else:
            pat = re.compile(r'^(- id: %s\n)(?!  uuid:)' % re.escape(pid), re.M)
            t, k = pat.subn(r'\g<1>  uuid: %s\n' % new, t); added += k
        assert k == 1, (s, pid, cur, new, k)
    open(path, 'w').write(t)
print(added, 'added,', replaced, 'replaced, in', len(todo), 'sets')
