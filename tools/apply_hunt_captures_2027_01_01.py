#!/usr/bin/env python3
"""The captures of 2027-01-01 (queues hunts-pages, hunts-codeforces, battalion), read and filed. Run after
tools/apply_url_states.py with the day's three reports.

- what each copy turned out to be: notes, roles and scopes;
- copies that are not the document were taken out of the archive (to _to_delete/archive/): a proxy's page (EKP 2010), Utrecht's
  board of 2010 filed for 2011, a database error (naq-2012), the site's own page in place of the PDF (kanpur-2021), uHunt's empty
  shells (hungary-2012 and 2013: the board is drawn by a script);
- two copies went to the contest they show: gwalior-2017's problem set, and the 2016 board at http://140.117.6.92/;
- verdicts corrected: one day's 403, 502 or timeout is no proof that an address is gone;
- Codeforces shows 200 rows a page: pages 2 and on, where the gym is the contest's only scoreboard, become sources of their own;
- pakistan-2022's problem set.
A second run changes nothing.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_facts_run7_2026_12_11 import add_line  # noqa: E402
from apply_rulings_2026_12_12 import make_set  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

D = "(2027-01-01)"
GP = "http://acm.iteso.mx/share/standings_20151019.pdf"
COLS = {"round-1": "'Gran Premio Fase I', 11 de Abril", "premio-1": "'Premio Fase I', 9 de mayo", "torneo-1": "'Torneo Fase I', 22 de agosto (no points)",
        "round-2": "'Gran Premio Fase II', 12 de Septiembre", "round-3": "'Gran Premio Fase III', 26 de Septiembre",
        "premio-2": "'Premio Fase II', 10 de Octubre", "round-4": "'Gran Premio Fase IV', 17 de Octubre"}
NOT_READ = re.compile(r"; not read yet( \(2027-01-01\))?")
# (contest, part of the address): what was read, and other keys to set
READ = {
    ("bapc-prelims-2010", "judge.a-eskwadraat.nl"): ("'Scoreboard UKP (BAPC preliminary)', final, 3 teams", {"as_of": "20101026081923"}),
    ("bapc-prelims-2010", "chipcie/score"): ("'Delfts Kampioenschap Programmeren 2010', final scores, 2 October 2010", {}),
    ("bapc-prelims-2011", "eapc.gewis.nl"): ("'Eindhoven Algorithm Programming Contest', final standings, 1 October 2011, 11 teams", {}),
    ("bapc-prelims-2011", "deleidscheflesch"): ("'Scoreboard LKP2011', final standings, 7 teams", {}),
    ("colombia-maraton-2005", "id=533"): ("the official national ranking with problems solved, points and site", {}),
    ("colombia-maraton-2006", "id=824"): ("'Resultados Oficiales': rank, problems solved of 8, points, team, university and site", {}),
    ("hong-kong-chapter-2003", "acmresult.doc"): ("names the first three teams and their members", {"roles": ["winners"], "scope": "top 3"}),
    ("hong-kong-chapter-2005", "PressRelease"): ("names the first three of 20 teams, with problems solved and time", {"roles": ["winners", "report"], "scope": "top 3"}),
    ("nwerc-2026", "practice.zip"): ("three packages (assemblingprimes, bicryption, koeriwurstwerfen), the statements and the solution slides", {}),
    ("pakistan-2022", "ICPC_Feb2023"): ("'The 2022 ICPC Asia Topi Regional On-site Contest', eight problems", {}),
    ("taiwan-ncpc-2018", "ncpc2018/sb"): ("the board at the end, 6 October 2018, 17:31; it says that the prize list follows after the appeals", {}),
    ("taiwan-ncpc-2019", "Scoreboard(official)"): ("the official DOMjudge scoreboard of the final", {}),
    ("thailand-national-2024", "scoreboard-archive/2024"): ("'ICPC Thailand National Competition', DOMjudge final standings", {}),
    ("gran-premio-mexico-round-2-2025", "gym/105979"): ("the teams of the contest are its 'ghost participants'", {}),
}
NOTE = {
    ("bapc-prelims-2010", "gepwnage"): "the one snapshot (2021) is a proxy's page, not the board",
    ("naq-2012", "contest.scrool.se"): "the snapshots say 'Could not connect to database'",
    ("kanpur-2021", "problems2021.pdf"): "the address serves the site's own page and there is no snapshot",
    ("hungary-2012", "uhunt"): "uHunt draws the board with a script, so a plain copy is an empty page",
    ("hungary-2013", "uhunt"): "uHunt draws the board with a script, so a plain copy is an empty page",
}
DROP = {("taiwan-ncpc-2017", "http://140.117.6.92/"): "its only snapshot, 2016-10-20, shows the scoreboard of 2016",
        ("bapc-prelims-2011", "http://judge.a-eskwadraat.nl/public/"): "its snapshot near the contest, 2010-10-26, shows Utrecht's scoreboard of 2010",
        ("gwalior-pune-2018", "http://icpc-iiitm.com/docs/Problem.pdf"): "the document is headed '2017 ACM ICPC Asia Gwalior Regional Contest': gwalior-2017's"}
NEW = {"taiwan-ncpc-2016": {"url": "http://140.117.6.92/", "roles": ["scoreboard"], "as_of": "20161020014722", "url_state": "dead", "url_checked": "2027-01-01",
                            "note": f"'NCPC 2016 - SCOREBOARD', last updated on Sunday 16 October 2016, 14:58 {D}"},
       "gwalior-2017": {"url": "http://icpc-iiitm.com/docs/Problem.pdf", "roles": ["problemset"], "contains": ["statement"], "as_of": "20180127152741",
                        "url_state": "dead", "url_checked": "2027-01-01",
                        "note": f"'2017 ACM ICPC Asia Gwalior Regional Contest', the official problem set, nine problems {D}"}}
LIVE = {("hong-kong-chapter-2005", "PressRelease"), ("nkp-1991", "wikipedia"), ("nkp-1997", "computable"), ("nkp-2001", "delta.tudelft"), ("scusa-1992", "tamu")}
UNKNOWN = ("newspaper.library.tamu.edu", "domjudge.cms.inf.elte.hu", "midatl.radford.edu", "ncpc.ntnu.edu.tw", "fpmi.bsu.by", "www4.comp.polyu", "www.comp.polyu")
NO_OTHER = ["aec-2018", "aec-2021", "chengdu-2024", "hangzhou-2024", "nanjing-2018", "nanjing-2019", "nanjing-2024", "shanghai-2020",
            "shenyang-2020", "shenyang-2025", "xuzhou-2018", "yinchuan-2019"]  # and the Gran Premio rounds
PK = [("PCN-Bot", "pcnbot"), ("Assignment Similarity Check", "assignmentsimilaritycheck"), ("Slim Intelligent", "slimintelligent"),
      ("The Arab Lineage", "thearablineage"), ("Real Estate Dilemma", "realestatedilemma"), ("Shrek's Wall", "shrekswall"),
      ("Friendly Aliens Come to GIK Institute", "friendlyalienscometogikinstitute"), ("Predator", "predator")]


def last_pages() -> dict:
    """contest -> (gym standings address, last page), from the links in the copies we hold."""
    out = {}
    for c in json.loads((ROOT / "data" / "archive-index.json").read_text())["captures"] + json.loads((ROOT.parent / "archive" / "index.json").read_text())["captures"]:
        u = c.get("url") or ""
        if re.fullmatch(r"https://codeforces\.com/gym/\d+/standings", u) and (c["contest"] in NO_OTHER or c["contest"].startswith("gran-premio-mexico")):
            p = ROOT.parent / "archive" / c["path"]
            pg = [int(x) for x in re.findall(r"standings/page/(\d+)", html.unescape(p.read_text(errors="replace")))] if p.exists() else []
            if pg:
                out[c["contest"]] = (u, max(pg))
    return out


def main() -> int:
    series = load_series()
    where = {c["id"]: (k, c) for k, d in series.items() for c in d["contests"]}
    before = {k: json.dumps(d, default=str) for k, d in series.items()}
    used = set()
    for cid, (_, c) in where.items():
        for s in c.get("sources") or []:
            for (i, part), (text, keys) in READ.items():
                if i == cid and part in s["url"] and "2027-01-01" in s.get("note", ""):
                    used.add((i, part))
                    if text not in s["note"]:
                        s["note"] = NOT_READ.sub("", s["note"]).replace("; it did not load on 2027-01-01, the gyms of the other rounds hold the contest's board as ghost participants", "") + f": {text}; read 2027-01-01"
                    s.update(keys)
            for (i, part), text in NOTE.items():
                if i == cid and part in s["url"] and "2027-01-01" in s.get("note", ""):
                    used.add((i, part))
                    if cid in ("bapc-prelims-2010", "naq-2012", "hungary-2012", "hungary-2013"):
                        s.pop("as_of", None)   # the snapshot is not the board
                    if text not in s["note"]:
                        s["note"] = NOT_READ.sub("", s["note"]) + f"; {text} {D}"
            if cid.startswith("nkp-") and s["url"] == "https://en.wikipedia.org/wiki/BAPC":   # one table of winners for all years
                s.update(as_of="20170114152240", url_state="live", url_checked="2027-01-01")
            if s["url"] == GP:
                used.add(GP)
                r = re.sub(r"^gran-premio-mexico-|-2015$", "", cid)
                s["note"] = f"the organisers' accumulated table of 2015, with points, problems solved and time for each of the seven dates; this round is the columns headed {COLS[r]}; read 2027-01-01"
            if s.get("url_checked") == "2027-01-01":
                if any(i == cid and p in s["url"] for i, p in LIVE) and s["url_state"] in ("changed", "replaced"):
                    s["url_state"] = "live"
                if s["url_state"] == "dead" and any(h in s["url"] for h in UNKNOWN):
                    s["url_state"] = "unknown"
    missing = (set(READ) | set(NOTE) | {GP}) - used
    assert not missing, missing
    for (cid, url), why in DROP.items():
        c = where[cid][1]
        if any(s["url"] == url for s in c["sources"]):
            c["sources"] = [s for s in c["sources"] if s["url"] != url]
            add_line(c, f"source {url} removed 2027-01-01: {why}")
    for cid, s in NEW.items():
        if not any(x["url"] == s["url"] for x in where[cid][1]["sources"]):
            where[cid][1]["sources"].append(s)
    pages = 0
    for cid, (u, last) in sorted(last_pages().items()):
        src = where[cid][1]["sources"]
        i = next((i for i, s in enumerate(src) if s["url"] == u), None)
        if i is None:   # the contest no longer cites the gym's board
            continue
        for n in range(2, last + 1):
            if not any(s["url"] == f"{u}/page/{n}" for s in src):
                src.insert(i + n - 1, {"url": f"{u}/page/{n}", "roles": ["scoreboard"], "scope": f"rows {200 * n - 199} to {200 * n}",
                                       "note": f"Codeforces shows 200 rows a page; the first page is a source of its own {D}"})
                pages += 1
    f = ROOT / "problemsets" / "pakistan-2022.yaml"
    c = where["pakistan-2022"][1]
    if not f.exists():
        d = make_set("pakistan-2022", "pakistan-2022", [(str(i), n) for i, (n, _) in enumerate(PK, 1)],
                     ["labels and titles read from https://giki.edu.pk/wp-content/uploads/2023/03/ICPC_Feb2023.docx-Edited-P6.pdf (2027-01-01)",
                      "statement held as icpc-problem-archive/pakistan-2022 (2027-01-01)"], repo="icpc-problem-archive/pakistan-2022")
        for p, (_, sh) in zip(d["problems"], PK):
            p["short_name"] = sh
        f.write_text(dump_set(d))
    c["problems"] = {"set": "pakistan-2022"}
    rf = ROOT / "data" / "removed-sources.json"
    raw = rf.read_text()
    r = json.loads(raw)
    for cid, url in DROP:
        if url not in r.setdefault(cid, []):
            r[cid].append(url)
    new = json.dumps(r, indent=1, ensure_ascii=False) + "\n"
    if json.loads(raw) != r:
        rf.write_text(new)
    touched = [k for k, d in series.items() if json.dumps(d, default=str) != before[k]]
    for k in touched:
        dump_series(k, series[k], Path(__file__).name)
    print(pages, "further pages,", len(touched), "series files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
