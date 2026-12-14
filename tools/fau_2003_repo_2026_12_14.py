"""fau-2003 gets a repo (2026-12-14): its statement moves out of icpc-problem-archive/statement-only (problem A
was matched to old Kattis `sumnk`); the catalogue's repo field follows and the problems get short names.

    python3 tools/fau_2003_repo_2026_12_14.py <problem-archive dir>
"""
import re, sys, shutil, subprocess, pathlib, unicodedata, yaml
P = pathlib.Path(sys.argv[1]); S = 'fau-2003'
def short(name):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode().lower())
path = pathlib.Path(f'problemsets/{S}.yaml'); t = path.read_text()
t, k = re.subn(r'^repo: icpc-problem-archive/statement-only$', f'repo: icpc-problem-archive/{S}', t, flags=re.M); assert k == 1
d = yaml.safe_load(t)
for p in d['problems']:
    if not p.get('short_name'):
        t, k = re.subn(r'^(- id: %s\n(?:  .*\n)*?  name: .*\n)' % p['id'], r'\1  short_name: %s\n' % short(p['name']), t, flags=re.M); assert k == 1
path.write_text(t)
d = yaml.safe_load(t)
letters = {v: l for c in d['contests'] for l, v in (c.get('letters') or {}).items()}
repo = P / S; assert not repo.exists()
(repo / 'statements').mkdir(parents=True)
shutil.copyfile(P / 'statement-only' / f'{S}.pdf', repo / 'statements' / f'{S}.pdf')
lines = ['problems:']
for p in d['problems']:
    lines += [f'- label: "{letters[p["id"]]}"', f"  short_name: {p['short_name']}", f'  name: "{p["name"]}"',
              '  statement: [set]', '  data: []', '  solutions: []', '  validator: unknown', '  package: none']
(repo / 'status.yaml').write_text('\n'.join(lines) + '\n')
(repo / 'README.md').write_text(f"""# {S}

`statements/{S}.pdf` is the problem set of the FAU-Programmierwettbewerb of summer 2003 (Friedrich-Alexander-Universität Erlangen-Nürnberg), from http://icpc.informatik.uni-erlangen.de/problemset_summer_2003.pdf. It was in `statement-only` until 2026-12-14; the set got a repo when problem A was matched to old Kattis (Kattis's earlier judge) `oldkattis.sumnk` (author Alex Gevak, as in the statement), whose accepted solutions solve it.
""")
g = ['git', '-c', 'user.name=Fredrik Niemelä', '-c', 'user.email=fredrik@niemela.se']
subprocess.run(g + ['-C', str(repo), 'init', '-q', '-b', 'master'], check=True)
subprocess.run(g + ['-C', str(repo), 'add', 'README.md', 'status.yaml', f'statements/{S}.pdf'], check=True)
subprocess.run(g + ['-C', str(repo), 'commit', '-q', '-m', 'Add statement, moved from statement-only'], check=True)
subprocess.run(g + ['-C', str(P / 'statement-only'), 'rm', '-q', f'{S}.pdf'], check=True)
subprocess.run(g + ['-C', str(P / 'statement-only'), 'commit', '-q', '-m', 'Move fau-2003 to its own repo'], check=True)
