"""Add the old Kattis UUIDs of 39 catalogue problems matched by title and source (2026-12-14)."""
import json, re, sys
plan = json.load(open(sys.argv[1]))
by_set = {}
for x in plan:
    if x['cur']:
        continue
    by_set.setdefault(x['set'], []).append(x)
n = 0
for s, xs in by_set.items():
    path = f'problemsets/{s}.yaml'
    text = open(path).read()
    for x in xs:
        pat = re.compile(r'^(- id: %s\n)(?!  uuid:)' % re.escape(x['pid']), re.M)
        text, k = pat.subn(r'\1  uuid: %s\n' % x['new'], text)
        assert k == 1, (s, x['pid'], k)
        n += 1
    open(path, 'w').write(text)
print(n, 'uuids added')
