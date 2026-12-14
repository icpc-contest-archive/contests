"""calgary-2007, nzpc-1993 and bapc-prelims-2006 get repos (2026-12-14): their statements move out of
icpc-problem-archive/statement-only, the catalogue's repo fields follow, the two titles-only sets get
short names, and bapc-prelims-2006 E and G take the old Kattis package UUIDs in place of the UUIDs
minted on 2026-12-09.

Usage: statement_only_to_repos_2026_12_14.py catalogue  |  repos <problem-archive dir>
"""
import re, sys, subprocess, shutil, pathlib, unicodedata, yaml

SETS = {
 'calgary-2007': dict(
   src='http://psc.cpsc.ucalgary.ca/ccpc/2007/CCPC2007.pdf (Wayback 20200702040032)',
   title='the Calgary Collegiate Programming Contest 2007 (University of Calgary)',
   kattis=[('C', 'oldkattis.chaos', 'Counting Chaos', '5782108b-865b-439f-bf43-29b4bbe65d19')]),
 'nzpc-1993': dict(
   src='https://www.cs.auckland.ac.nz/~mjd/prog_contest/problems/NZPC1993.pdf',
   title='the New Zealand Programming Contest of 1993 (running heads "NZ Contest, 1993, Division I/II")',
   kattis=[('H/–', 'oldkattis.citydirections', 'City Directions', '1fb18a46-05f0-4f27-98d5-a1e5f2d91770')]),
 'bapc-prelims-2006': dict(
   src='https://chipcie.wisv.ch/archive/2006/dkp/qualif2006.pdf (fetched 2026-11-23)',
   title='the BAPC qualifier of 2006',
   kattis=[('E', 'oldkattis.projects', 'Projects', 'd7734ec7-25af-4b50-a13f-6f80d0ffb916'),
           ('G', 'oldkattis.oulipo', 'Oulipo', '66a665b0-c379-4657-a074-15ae22c6b42c')]),
}
# nzpc-1993: Division I A-H, Division II S-Z, read from the running heads and problem heads of NZPC1993.pdf
NZ = {'Ananagrams': 'A/–', 'Route Finding': 'B/–', 'Calendar': 'C/U', 'Word Crosses': 'D/X',
      'Factors and Factorials': 'E/–', 'Traffic Lights': 'F/–', 'Beggar My Neighbour': 'G/V',
      'City Directions': 'H/–', 'Counting Out': '–/S', 'Tax Avoidance': '–/T',
      'Rotations and Reflections': '–/W', 'Anniversaries': '–/Y', 'Telephone Numbers': '–/Z'}
REPLACE = {'p-9174748c': ('d6e39b17-2f06-4651-bcc7-8a184764c261', 'd7734ec7-25af-4b50-a13f-6f80d0ffb916'),
           'p-0d37c4b7': ('a9109e3a-fc72-4533-9ec8-d8252a9a6326', '66a665b0-c379-4657-a074-15ae22c6b42c')}

def short(name):
    s = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]', '', s)

def catalogue():
    for s in SETS:
        path = pathlib.Path(f'problemsets/{s}.yaml'); t = path.read_text()
        t, k = re.subn(r'^repo: icpc-problem-archive/statement-only$', f'repo: icpc-problem-archive/{s}', t, flags=re.M)
        assert k == 1, s
        d = yaml.safe_load(t)
        for p in d['problems']:
            if not p.get('short_name'):
                t, k = re.subn(r'^(- id: %s\n(?:  .*\n)*?  name: .*\n)' % p['id'], r'\1  short_name: %s\n' % short(p['name']), t, flags=re.M)
                assert k == 1, (s, p['id'])
            if p['id'] in REPLACE:
                old, new = REPLACE[p['id']]
                t, k = re.subn(r'^  uuid: %s$' % old, f'  uuid: {new}', t, flags=re.M)
                assert k == 1, p['id']
        t = t.replace("problems, labels and count read from the statement icpc-problem-archive/statement-only/bapc-prelims-2006 (2026-12-09); new UUIDs",
                      "problems, labels and count read from the statement icpc-problem-archive/statement-only/bapc-prelims-2006 (2026-12-09); new UUIDs, except E and G, which take the old Kattis package UUIDs (oldkattis.projects, oldkattis.oulipo; 2026-12-14)")
        path.write_text(t)

def git(repo, *a):
    subprocess.run(['git', '-c', 'user.name=Fredrik Niemelä', '-c', 'user.email=fredrik@niemela.se', '-C', str(repo), *a], check=True, stdout=subprocess.DEVNULL)

def repos(P):
    P = pathlib.Path(P)
    for s, info in SETS.items():
        d = yaml.safe_load(open(f'problemsets/{s}.yaml'))
        repo = P / s
        assert not repo.exists(), repo
        (repo / 'statements').mkdir(parents=True)
        shutil.copyfile(P / 'statement-only' / f'{s}.pdf', repo / 'statements' / f'{s}.pdf')
        letters = {}
        for c in d['contests']:
            for l, v in (c.get('letters') or {}).items():
                letters[v] = l
        lines = ['problems:']
        for p in d['problems']:
            label = NZ[p['name']] if s == 'nzpc-1993' else letters[p['id']]
            lines += [f'- label: "{label}"', f"  short_name: {p['short_name']}", f'  name: "{p["name"]}"',
                      '  statement: [set]', '  data: []', '  solutions: []', '  validator: unknown', '  package: none']
        (repo / 'status.yaml').write_text('\n'.join(lines) + '\n')
        k = '\n'.join(f'- {lab} {name}: old Kattis `{kid}`, package UUID `{u}`.' for lab, kid, name, u in info['kattis'])
        extra = ''
        if s == 'nzpc-1993':
            extra = ('\n- The contest had two divisions: Division I had problems A–H, Division II S–Z. Labels in `status.yaml` give '
                     'the letter in Division I first, then in Division II. C/U, D/X and G/V have the same titles and are listed once.\n')
        if s == 'bapc-prelims-2006':
            extra = '\n- Old Kattis gives Oulipo\'s source as "Adapted from Benelux Algorithm Programming Contest Qualifier 2006": its package may differ from the problem as set.\n'
        (repo / 'README.md').write_text(f"""# {s}

`statements/{s}.pdf` is the problem set of {info['title']}, from {info['src']}. It was in `statement-only` until 2026-12-14; the set got a repo when its problems were matched to old Kattis (Kattis's earlier judge), which holds packages for:

{k}
{extra}""")
        git(repo, 'init', '-q', '-b', 'master')
        git(repo, 'add', 'README.md', 'status.yaml', f'statements/{s}.pdf')
        git(repo, 'commit', '-q', '-m', 'Add statement, moved from statement-only')
    so = P / 'statement-only'
    git(so, 'rm', '-q', *[f'{s}.pdf' for s in SETS])
    git(so, 'commit', '-q', '-m', 'Move three sets to their own repos')

if __name__ == '__main__':
    catalogue() if sys.argv[1] == 'catalogue' else repos(sys.argv[2])
