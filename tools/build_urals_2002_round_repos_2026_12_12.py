#!/usr/bin/env python3
"""Make the problem repos urals-round-1-2002 and urals-round-2-2002 (Fredrik 2026-12-12: "Yes, create those
local repos please"). Each repo is made in three commits, by REPO-STRUCTURE.md:
1. the round's statement, the organisers' problems<r>.pdf (round 1: the Wayback copy of 2021-12-07 held in the
   contest archive; round 2: the copy in statement-only, the same bytes as the live fetch of 2026-12-08);
2. the find, solutions<r>.zip from https://sp.urfu.ru/chu/2002/ (fetched live 2026-12-12 by
   tools/fetch_repo_gaps_2026_12_10.py), unpacked into unsorted/;
3. sorted: SOLVE<n>.C -> solutions/<short_name>/, JUDGE<n>.* (checkers) -> validators/<short_name>/,
   <team>_<n>.* (the teams' sources) -> submissions/<short_name>/sp-urfu-ru-chu-2002/ with origin.yaml,
   TEAM<nn>.INF (team names) -> records/teams/; status.yaml and README.md.
The repos are new local repos (branch master, no remote); Fredrik creates them on GitHub and pushes.
statement-only's copy of round 2 is removed there in a commit of its own.
usage: python3 tools/build_urals_2002_round_repos_2026_12_12.py <icpc-problem-archive folder> <fetched folder>"""
import pathlib, re, shutil, subprocess, sys, yaml, zipfile
PA, FETCHED = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
CONTESTS = pathlib.Path(__file__).resolve().parent.parent
ARCH = CONTESTS.parent / "archive"
AUTHOR = ["-c", "user.name=Fredrik Niemelä", "-c", "user.email=fredrik@niemela.se"]
ORIGIN = "sp-urfu-ru-chu-2002"


def git(repo, *a):
    subprocess.run(["git", *AUTHOR, *a], cwd=repo, check=True, stdout=subprocess.DEVNULL)


ROUNDS = {
    1: dict(date="24 April 2002", lang="Russian", other=2,
            statement=ARCH / "urals-round-1/urals-round-1-2002/problemset/20211207-wayback-16258619/problems1.pdf",
            stmsg="Add the statement from https://sp.urfu.ru/chu/2002/problems1.pdf (Wayback, 2021-12-07)",
            link="Решения жюри и участников для 1 тура"),
    2: dict(date="26 April 2002", lang="English", other=1,
            statement=PA / "statement-only/urals-round-2-2002.pdf",
            stmsg="Add the statement from statement-only (https://sp.urfu.ru/chu/2002/problems2.pdf, fetched 2026-12-08)",
            link="Решения жюри и участников для 2 тура"),
}
for r, R in ROUNDS.items():
    name = f"urals-round-{r}-2002"
    repo = PA / name
    if (repo / ".git").exists():
        print(name, "exists, skipped"); continue
    sset = yaml.safe_load((CONTESTS / "problemsets" / f"{name}.yaml").read_text())
    pid = {p["id"]: p for p in sset["problems"]}
    probs = {int(n): pid[i] for n, i in sset["contests"][0]["letters"].items()}
    repo.mkdir()
    subprocess.run(["git", "init", "-q", "-b", "master"], cwd=repo, check=True)
    # 1. the statement
    (repo / "statements").mkdir()
    shutil.copy2(R["statement"], repo / "statements" / f"{name}.pdf")
    git(repo, "add", "statements"); git(repo, "commit", "-q", "-m", R["stmsg"])
    # 2. the find
    zp = FETCHED / name / f"solutions{r}.zip"
    with zipfile.ZipFile(zp) as z:
        z.extractall(repo / "unsorted")
    git(repo, "add", "unsorted")
    git(repo, "commit", "-q", "-m", f"Add material from https://sp.urfu.ru/chu/2002/solutions{r}.zip (fetched 2026-12-12)")
    # 3. sort
    U = repo / "unsorted"
    have = {n: dict(judge=False, checker=False, teams=0) for n in probs}
    for f in sorted(U.iterdir()):
        m = re.fullmatch(r"(SOLVE|JUDGE)(\d)\.(\w+)", f.name, re.I) or re.fullmatch(r"(\d\d)_(\d)\.(\w+)", f.name)
        t = re.fullmatch(r"TEAM\d\d\.INF", f.name, re.I)
        if t:
            dest = repo / "records" / "teams"
        elif m and m.group(1).upper() == "SOLVE":
            n = int(m.group(2)); have[n]["judge"] = True
            dest = repo / "solutions" / probs[n]["short_name"]
        elif m and m.group(1).upper() == "JUDGE":
            n = int(m.group(2)); have[n]["checker"] = True
            dest = repo / "validators" / probs[n]["short_name"]
        elif m:
            n = int(m.group(2)); have[n]["teams"] += 1
            dest = repo / "submissions" / probs[n]["short_name"] / ORIGIN
        else:
            raise SystemExit(f"unexpected file {f.name}")
        dest.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "mv", str(f), str(dest / f.name)], cwd=repo, check=True)
    assert not any(U.iterdir())
    U.rmdir()
    for n, p in probs.items():
        d = repo / "submissions" / p["short_name"] / ORIGIN
        if d.is_dir():
            (d / "origin.yaml").write_text(
                f"source: https://sp.urfu.ru/chu/2002/solutions{r}.zip   # linked as \"{R['link']}\" on https://sp.urfu.ru/chu/2002/\n"
                "fetched: 2026-12-12\n"
                "author: the teams of the round   # <team>_<problem>.<ext>; team names in records/teams/TEAM<team>.INF\n"
                "role: contestant\n"
                "expected: unknown             # the archive gives no verdicts\n"
                "basis: none\n")
    lines = ["problems:"]
    for n, p in sorted(probs.items()):
        h = have[n]
        sol = (["judge"] if h["judge"] else []) + (["other"] if h["teams"] else [])
        lines += [f"- label: '{n}'", f"  short_name: {p['short_name']}", f"  name: {p['name']}",
                  "  statement: [set]", "  data: []", f"  solutions: [{', '.join(sol)}]",
                  f"  validator: {'present' if h['checker'] else 'unknown'}", "  package: none"]
    (repo / "status.yaml").write_text("\n".join(lines) + "\n")
    yaml.safe_load((repo / "status.yaml").read_text())
    chk = ", ".join(str(n) for n in sorted(probs) if have[n]["checker"])
    (repo / "README.md").write_text(f"""# {name}

- This is round {r} ({R['date']}, problems in {R['lang']}) of the 6th Ural Championship (6-й чемпионат Урала,
  6-y chempionat Urala), in the catalogue the 2002 Eastern Subregional Contest, Round {r}. Round {R['other']} is
  urals-round-{R['other']}-2002. Labels 1-9 are the problem numbers of the statement and of the round's results page
  (https://sp.urfu.ru/chu/2002/results{r}.html).
- `statements/{name}.pdf` is the organisers' problems{r}.pdf from https://sp.urfu.ru/chu/2002/.
- Everything else is from `solutions{r}.zip` on the same page, linked as "{R['link']}" (jury and participants'
  solutions for round {r}): the judges' solutions `SOLVE<n>.C` in `solutions/`, the checkers (problems {chk}) in
  `validators/`, the teams' sources `<team>_<problem>.<ext>` in `submissions/<short_name>/{ORIGIN}/`, and the
  files `TEAM<team>.INF` that give each team's name in `records/teams/`. The archive says nothing about which
  submissions were accepted. Text files are in DOS Cyrillic (CP866), as found; no tests are in the archive.
""")
    git(repo, "add", "-A"); git(repo, "commit", "-q", "-m", "Sort material by type")
    print(name, {n: h for n, h in have.items()})
# statement-only: round 2's statement leaves it, now that the set has a repo
so = PA / "statement-only"
if (so / "urals-round-2-2002.pdf").exists():
    subprocess.run(["git", "rm", "-q", "urals-round-2-2002.pdf"], cwd=so, check=True)
    git(so, "commit", "-q", "-m", "urals-round-2-2002 moves to its own repo")
    print("statement-only: urals-round-2-2002.pdf removed")
