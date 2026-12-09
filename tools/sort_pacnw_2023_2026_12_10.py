#!/usr/bin/env python3
"""Sort the pacnw-2023 problem repo (Fredrik 2026-12-10: "Agree. Give me the commands.").

The find in unsorted/ is acmicpc-pacnw.org/ProblemSet/2023/pacnw2023.zip as captured 2026-09-05: the
judges' packages of the 2023 ICPC North America regionals (24 problems, "February 24, 2024") and the
two division solution talks. PacNW used 19 of them in two divisions (letters from the catalogue set,
contests/problemsets/pacnw-2023.yaml); the other five went to other NA regionals of that day and are
listed as unused-problems. Moves the packages to problems/, the talks to editorials/, copies the
division statements from ../statement-only, writes status.yaml and README.md.

usage: python3 sort_pacnw_2023_2026_12_10.py <path of the pacnw-2023 repo>"""
import pathlib, re, shutil, sys, yaml
REPO = pathlib.Path(sys.argv[1]).resolve()
SET = yaml.safe_load(open(pathlib.Path(__file__).resolve().parent.parent / 'problemsets' / 'pacnw-2023.yaml'))
U = REPO / 'unsorted'
assert U.is_dir(), 'nothing to sort'
names = {p['id']: p['name'] for p in SET['problems']}
divs = SET['contests'][0]['divisions']
letters = {}
for k, dv in enumerate(['Division 1', 'Division 2']):
    for L, pid in divs[dv].items():
        letters.setdefault(names[pid], ['–', '–'])[k] = L

def pname(d):
    for t in sorted((d / 'problem_statement').glob('*.tex')):
        m = re.search(r'\\problemname\{([^}]*)\}', t.read_text(errors='replace'))
        if m:
            return m.group(1).strip()
    return (yaml.safe_load((d / 'problem.yaml').read_text()) or {}).get('name')

(REPO / 'problems').mkdir(exist_ok=True)
used, unused = [], []
for d in sorted(p for p in U.iterdir() if p.is_dir()):
    for junk in d.rglob('.DS_Store'):
        junk.unlink()
    name = pname(d)
    y = yaml.safe_load((d / 'problem.yaml').read_text()) or {}
    custom = 'custom' in str(y.get('validation', ''))
    parts = [(d / 'problem_statement').is_dir(), (d / 'data' / 'secret').is_dir(),
             (d / 'submissions' / 'accepted').is_dir(), (d / 'input_validators').is_dir(),
             not custom or (d / 'output_validators').is_dir()]
    e = {'short_name': d.name, 'name': name, 'statement': ['set', 'own'] if name in letters else ['own'],
         'data': [k for k in ('sample', 'secret') if (d / 'data' / k).is_dir()],
         'solutions': ['judge'] if (d / 'submissions').is_dir() else [],
         'validator': 'present' if custom and (d / 'output_validators').is_dir() else ('missing' if custom else 'not_needed'),
         'package': 'complete' if all(parts) else 'partial'}
    if name in letters:
        used.append(dict(label='/'.join(letters.pop(name)), **e))
    else:
        e['statement'] = ['own']
        unused.append(e)
    shutil.move(str(d), str(REPO / 'problems' / d.name))
assert not letters, 'set problems missing from the package: %s' % letters
(REPO / 'editorials').mkdir(exist_ok=True)
for k in (1, 2):
    shutil.move(str(U / ('pacnwdiv%d.pdf' % k)), str(REPO / 'editorials' / ('pacnw-2023-division-%d.pdf' % k)))
(REPO / 'statements').mkdir(exist_ok=True)
for k in (1, 2):
    shutil.copy2(REPO.parent / 'statement-only' / ('pacnw-2023-division-%d.pdf' % k), REPO / 'statements' / ('pacnw-2023-division-%d.pdf' % k))
left = [p for p in U.rglob('*') if p.is_file()]
assert not left, left
shutil.rmtree(U)

def key(e):
    a, b = e['label'].split('/')
    return (a == '–', a if a != '–' else b)
used.sort(key=key)
def entry(e):
    out = []
    for k, v in e.items():
        if isinstance(v, list):
            v = '[' + ', '.join(v) + ']'
        elif k in ('label', 'name') and (any(c in v for c in ':#\'"/') or v[:1].isdigit()):
            v = '"' + v.replace('"', '\\"') + '"'
        out.append(('- ' if not out else '  ') + '%s: %s' % (k, v))
    return out
lines = ['problems:']
for e in used:
    lines += entry(e)
lines.append('unused-problems:')
for e in unused:
    lines += entry(e)
(REPO / 'status.yaml').write_text('\n'.join(lines) + '\n')
assert yaml.safe_load((REPO / 'status.yaml').read_text())['problems'][0]['short_name'] == used[0]['short_name']
(REPO / 'README.md').write_text("""# pacnw-2023

Source: the Pacific Northwest regional's site, `http://acmicpc-pacnw.org/ProblemSet/2023/pacnw2023.zip`
(the copy in the contest archive's site capture of 2026-09-05). The zip is the judges' package of the
2023 ICPC North America regionals held on 24 February 2024: 24 problems, each in problem package
form, and the two division solution talks of the Pacific Northwest.

The contest ran in two divisions, each with its own problem set: `statements/pacnw-2023-division-1.pdf`
and `statements/pacnw-2023-division-2.pdf`. A problem used in both divisions is listed once in
`status.yaml`; its label gives the letter in Division 1, then the letter in Division 2.

The Pacific Northwest used 19 of the 24 problems. The other five (listed under `unused-problems`) were
in the same package and were used by other North America regionals of that day (south-na-2023 and
mcpc-2023 share problems with this set).
""")
print(len(used), 'used,', len(unused), 'unused')
