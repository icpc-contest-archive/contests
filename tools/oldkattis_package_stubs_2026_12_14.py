"""Start packages with the old Kattis UUIDs (2026-12-14): for each catalogue problem matched to old Kattis
(categories 1 and 2 of the 2026-12-14 matching), every set repo listing it gets
problems/<short_name>/problem.yaml (legacy format: name, source, uuid) and package: partial in status.yaml,
unless the problem already has a package folder.

    stubs.py plan <matches.json> <cat2-plan.json> <problem-archive dir>      # prints the plan
    stubs.py apply <matches.json> <cat2-plan.json> <problem-archive dir>
"""
import json, os, re, sys, glob, subprocess, unicodedata, yaml
mode, mfile, c2file, P = sys.argv[1:5]

def norm(s):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower())

uuids = {}
for r in json.load(open(mfile)):
    if r['uuid_hits']:
        uuids[r['uuid']] = r['name']
for x in json.load(open(c2file)):
    uuids[x['new']] = x['old']
contest_name = {}
for f in glob.glob('series/*.yaml'):
    doc = yaml.safe_load(open(f)) or {}
    for c in doc.get('contests') or []:
        # a contest with no name of its own: '<year> <series name>'
        contest_name[c['id']] = c.get('name') or f"{str(c.get('date'))[:4]} {doc['series'].get('name', doc['series']['id'])}"
contest_name['seerc-1996'] = '1996 ICPC Southeastern Europe Regional Contest'   # its catalogue name is generic
contest_name['latam-2007'] = '2007 ACM-ICPC South America Contest'             # one set for both halves
for c in yaml.safe_load(open('registry/non-mainline.yaml'))['non_mainline_contests']:
    contest_name.setdefault(c['id'], c.get('name'))

jobs = {}; notes = []
for f in sorted(glob.glob('problemsets/*.yaml')):
    d = yaml.safe_load(open(f))
    for p in d.get('problems') or []:
        if p.get('uuid') not in uuids:
            continue
        repo = (d.get('repo') or '').split('/')[-1]
        if not repo or repo == 'statement-only':
            notes.append(f"{d['id']} {p['name']}: no set repo ({d.get('repo')})"); continue
        st = yaml.safe_load(open(f'{P}/{repo}/status.yaml'))
        entries = [e for sec in ('problems', 'practice-problems', 'unused-problems') for e in st.get(sec) or []]
        names = {norm(p['name'])} | {norm(n) for n in p.get('other_names') or []}
        hit = [e for e in entries if norm(str(e.get('name'))) in names] or \
              [e for e in entries if p.get('short_name') and e.get('short_name') == p['short_name']]
        if len(hit) != 1:
            notes.append(f"{d['id']} {p['name']}: {len(hit)} status entries in {repo}"); continue
        sn = hit[0]['short_name']
        py = f'{P}/{repo}/problems/{sn}/problem.yaml'
        if os.path.isdir(f'{P}/{repo}/problems/{sn}'):
            have = (yaml.safe_load(open(py)) or {}).get('uuid') if os.path.exists(py) else None
            notes.append(f"{repo}/{sn}: package exists, uuid {'matches' if have == p['uuid'] else 'DIFFERS: ' + str(have)}"); continue
        cids = [c['contest'] for c in d['contests']]
        cid = d['id'] if d['id'] in cids or d['id'] in contest_name else cids[0]
        jobs.setdefault(repo, []).append(dict(sn=sn, name=hit[0]['name'], uuid=p['uuid'], source=contest_name[cid], kid=uuids[p['uuid']]))

for n in notes: print('NOTE', n)
for repo, js in sorted(jobs.items()):
    print(repo, ' '.join(j['sn'] for j in js))
print(sum(map(len, jobs.values())), 'stubs in', len(jobs), 'repos')
if mode != 'apply':
    sys.exit()

def q(s):
    return json.dumps(s, ensure_ascii=False)
for repo, js in sorted(jobs.items()):
    R = f'{P}/{repo}'
    st = open(f'{R}/status.yaml').read()
    paths = ['status.yaml']
    for j in js:
        os.makedirs(f"{R}/problems/{j['sn']}")
        open(f"{R}/problems/{j['sn']}/problem.yaml", 'w').write(
            f"name: {q(j['name'])}\nsource: {q(j['source'])}\nuuid: {j['uuid']}\n")
        paths.append(f"problems/{j['sn']}/problem.yaml")
        pat = re.compile(r'(^  short_name: %s\n(?:  (?!short_name:).*\n)*?  package: )none$' % re.escape(j['sn']), re.M)
        st, k = pat.subn(r'\1partial', st)
        assert k == 1, (repo, j['sn'], k)
    open(f'{R}/status.yaml', 'w').write(st)
    g = ['git', '-c', 'user.name=Fredrik Niemelä', '-c', 'user.email=fredrik@niemela.se', '-C', R]
    subprocess.run(g + ['add', *paths], check=True)
    subprocess.run(g + ['commit', '-q', '-m', 'Start packages with the old Kattis UUIDs'], check=True)
