#!/usr/bin/env python3
"""Fredrik's rulings of 2026-12-12 on what description round 8 (run8-2026-12-11) found: the copies it judged useless
(../archive/reports/run8-useless-copies-2026-12-12.json, data/describe/run8-2026-12-11/second-reading.json) and the
slovenia-2022 sites that data/facts-run8-2026-12-12.json held for a ruling.

1. slovenia-2022: the physical sites at the University of Maribor and the University of Primorska (Koper) were the
   UPM's venues for its preliminary rounds only; the final was at FRI, Ljubljana. "They should go": the two entries
   are removed (not made administrative).
2. "Update as you indicate": sources that are another contest's.
   a. news:122329@tut.cis.ohio-state.edu, the rules of the 1991-1992 season (Finals 4 March 1992), leaves wf-1991 and
      is a `report` of wf-1992 (a notice of rules is a report, ruling of 2026-12-05). Its copy moves with it:
      ../archive/wf/wf-1991/report/20261205-usenet-f14af18d -> wf/wf-1992/report/20261205-usenet-f14af18d (manifest:
      contest wf-1992, no content_caveat, moved_from), and so does its one entry in ../archive/index.json.
   b. https://www.radford.edu/acm/midatl, whose only Wayback snapshot (20161011053647) is the 2016 contest's page,
      leaves mausa-2021 and mausa-2022 and is a `web` source of mausa-2016 pinned to that snapshot; its capture is
      queued in ../archive/site-queue-snapshots-2026-12-12b.json (capture_site.py page_only + snapshot).
   c. the Oswego address, whose last snapshot shows the Fall 2015 contest (nena-west-2015 cites it), leaves
      nena-west-2016, -2017 and -2018.
   d. hungary-2012's korabbi-versenyek page (lists only 2014-2025), west-siberia-1999's ikit page (East Siberia's
      history) and ukraine-2018's kit.ontu.edu.ua 2.pdf (another competition's report) go.
3. "Ok": the sources that can never get a useful copy go (archive.org item pages, which the Wayback Machine excludes;
   addresses whose snapshots are all of another time or that have none).
4. south-russia-2020 was held online (ruling of 2026-12-10: "if we have sources confirming they were online we should
   update the catalogue"; the chief judge's Codeforces post says so): an `{type: online}` entry, with no place, since
   no document we hold names the organising institution (the post names only the jury, ex-participants from Saratov
   State University).

Every source that leaves a contest is listed in data/removed-sources.json, so tools/enrich_from_archive.py never makes
it again; its filed descriptions go (data/source-descriptions; none were filed for these, the readers took none of
them for the document); its copies stay in the archive as they are (emptied into the host crawls, or caveated). One
provenance line per contest.

Dry run by default (prints the diffs); --write applies; --skip-index leaves ../archive/index.json alone (a later run
without it, or capture_urls.py's regen_index, which rebuilds the index from the manifests, brings the moved entry in
line). Idempotent.
Usage: python3 tools/run8_source_rulings_2026_12_12.py [--write] [--skip-index]
"""
from __future__ import annotations

import argparse
import bisect
import difflib
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from apply_facts_run7_2026_12_11 import add_line  # noqa: E402
from describe_apply import Lit, _Dumper  # noqa: E402
from resources import norm_key  # noqa: E402

TOOL = "run8_source_rulings_2026_12_12.py"
TAIL = "(description round 2026-12-11; Fredrik, 2026-12-12)"

USENET = "news:122329@tut.cis.ohio-state.edu"
OLD_DIR = "wf/wf-1991/report/20261205-usenet-f14af18d"
NEW_DIR = "wf/wf-1992/report/20261205-usenet-f14af18d"
UTZOO = "https://archive.org/details/utzoo-wiseman-usenet-archive"
BRUIN = "https://archive.org/details/ucladailybruin131losa"
GNY = "http://www.acmgnyr.org/"
AAST = "https://aast.edu/en/centers/ric/contenttemp.php?page_id=41100066"
UPM = "http://upm.fri.uni-lj.si/"
IFMO = "http://www.ifmo.ru/neerc/"
CLARKSON = "http://www.clarkson.edu/clubs/acm"
ELENA = "http://elena.aut.ac.nz/homepages/acm_contest"
RADFORD = "https://www.radford.edu/acm/midatl"
RADFORD_TS = "20161011053647"
OSWEGO_HTTP = "http://www.cs.oswego.edu/~mohammad/contest/"
OSWEGO = "https://cs.oswego.edu/~mohammad/contest/"
SZEGED = "http://www.inf.u-szeged.hu/acm/korabbi-versenyek"
IKIT = "https://ikit.sfu-kras.ru/acm"
ONTU = "https://www.kit.ontu.edu.ua/upload/file/olympics/student/2.pdf"
CF20 = "https://codeforces.com/blog/entry/85881"

NO_COPY = "no useful copy can be had"
WHY_UTZOO = ("the Internet Archive's item page of the utzoo Usenet archive: our copy is archive.org's empty JavaScript "
             f"shell, and the Wayback Machine excludes archive.org; {NO_COPY}")
WHY_BRUIN = ("the Internet Archive's item page of a UCLA Daily Bruin microfilm reel: catalogue data and a JavaScript "
             f"book reader, not the newspaper's text, and the Wayback Machine excludes archive.org; {NO_COPY}")


def why_gny(y):
    return ("the series' front page, which now only redirects to the 2026 page, and the Wayback Machine excludes the "
            f"site; no copy of it as it stood for {y} can be had")


WHY_AAST = ("the AAST Regional Informatics Center's ECPC page as it is now (figures for ECPC 2024 and 2025), with "
            f"nothing of 2011, and the Wayback Machine has no snapshot of it; {NO_COPY}")
WHY_UPM = ("the address gives no page of its own (it leads to the ACM Tekmovanja's UPM history page, which links the "
           f"editions 2012 to 2025 only), and the Wayback Machine has no snapshot of it; {NO_COPY}")
WHY_IFMO = ("the ITMO university portal's front page: its Wayback snapshots start on 2009-10-26 and show NEERC only as "
            f"a menu link; {NO_COPY}")
WHY_CLARKSON = ("the Clarkson University ACM student chapter's page: its Wayback snapshots end in December 2004 and "
                f"say nothing of a 2013 contest; {NO_COPY}")
WHY_ELENA = ("the regional's home page: its first Wayback snapshot (September 2000) says only 'The regional contest is "
             f"now over.' and names no year; {NO_COPY}")
WHY_RADFORD = ("another contest's: the address's only Wayback snapshot (2016-10-11) is the Mid-Atlantic site for the "
               "'2016 Contest, Date November 5, 2016'; it is a source of mausa-2016 now")
WHY_OSWEGO = ("another contest's: the address's last Wayback snapshot (2016-02-05) is the Oswego page of the Fall 2015 "
              "contest (October 10th 2015), which nena-west-2015 already cites")
WHY_SZEGED = ("another contest's: the Szeged institute's 'Korábbi versenyek' (previous contests) page lists only the "
              "editions 2014 to 2025 of the university's local contest, nothing of 2012")
WHY_IKIT = ("another contest's: the SFU institute's (Krasnoyarsk) history of the East Siberian quarter-final, which "
            "names the West Siberian subregion only in passing and nothing of its 1999 contest")
WHY_ONTU = ("another competition's document: the report on the final of the second group of the All-Ukrainian "
            "student programming olympiad (Odesa, 10-12 October 2018), not this contest of 15 September 2018")
WHY_USENET = ("the Usenet post of 17 May 1991 'SYNOPSIS OF RULE CHANGES FOR THE 1991-1992 ACM SCHOLASTIC PROGRAMMING "
              "CONTEST' gives the next season's rules (regionals 18 October to 17 November 1991, Contest Finals 4 March "
              "1992)")

# contest -> [(url, why)]: sources that leave the contest
DROP = {
    "ecna-1989": [(UTZOO, WHY_UTZOO)],
    "wf-1991": [(UTZOO, WHY_UTZOO)],
    **{f"socal-{y}": [(BRUIN, WHY_BRUIN)] for y in (1990, 1991, 1992, 1993)},
    **{f"gny-{y}": [(GNY, why_gny(y))] for y in (2001, 2002, 2003)},
    "egypt-2011": [(AAST, WHY_AAST)],
    "slovenia-2009": [(UPM, WHY_UPM)],
    "slovenia-2010": [(UPM, WHY_UPM)],
    "neerc-1999": [(IFMO, WHY_IFMO)],
    "nena-north-2013": [(CLARKSON, WHY_CLARKSON)],
    "south-pacific-1999": [(ELENA, WHY_ELENA)],
    "mausa-2021": [(RADFORD, WHY_RADFORD)],
    "mausa-2022": [(RADFORD, WHY_RADFORD)],
    "nena-west-2016": [(OSWEGO_HTTP, WHY_OSWEGO)],
    "nena-west-2017": [(OSWEGO, WHY_OSWEGO)],
    "nena-west-2018": [(OSWEGO, WHY_OSWEGO)],
    "hungary-2012": [(SZEGED, WHY_SZEGED)],
    "west-siberia-1999": [(IKIT, WHY_IKIT)],
    "ukraine-2018": [(ONTU, WHY_ONTU)],
}
# (from, to, url, roles, extra fields, why on the old contest, provenance line on the new one)
MOVES = [
    ("wf-1991", "wf-1992", USENET, ["report"], {"archived": [f"{NEW_DIR}/message.txt"]},
     f"moved to wf-1992 as a report: {WHY_USENET}",
     f"{USENET} is a source here (report), moved from wf-1991 with its copy: {WHY_USENET}; a notice of rules is a "
     f"report (ruling of 2026-12-05) {TAIL}"),
]
ADD = [  # (contest, url, role, fields, provenance line)
    ("mausa-2016", RADFORD, "web", {"as_of": RADFORD_TS},
     f"{RADFORD} as of {RADFORD_TS} is a source here (web), moved from mausa-2021 and mausa-2022: the address's only "
     "Wayback snapshot, 2016-10-11, is the Mid-Atlantic site for the '2016 Contest, Date November 5, 2016' "
     f"(Maryland, Virginia, DC; linking the 2015 problem set) {TAIL}"),
]
SLO = "slovenia-2022"
SLO_GONE = ("si-maribor-university", "si-koper-primorska")
SLO_LINE = ("sites at the University of Maribor (si-maribor-university) and the University of Primorska, Koper "
            "(si-koper-primorska) removed: they were the UPM's venues for its preliminary rounds only; the final was at "
            "FRI in Ljubljana ('Finale je bilo letos na FRI v Ljubljani', this year the final was at FRI in Ljubljana: "
            "https://tekmovanja.acm.si/?q=upm, in our copy of https://tekmovanja.acm.si/?q=node/729) "
            "(Fredrik, 2026-12-12: \"They should go.\")")
SR = "south-russia-2020"
SR_LINE = (f"held online, read from {CF20} (the chief judge's post after the contest, our copy of 2026-12-05: 'This "
           "year the competition took place online. 108 teams competed'): an online entry added, with no place, since "
           "no document we hold names the organising institution (the post names only the jury, ex-participants from "
           "Saratov State University) (ruling of 2026-12-10: sources confirming online update the catalogue; applied "
           "2026-12-12)")

QUEUE = ARCH / "site-queue-snapshots-2026-12-12b.json"
QUEUE_DOC = {
    "generated": "2026-12-12",
    "about": ("Wayback snapshot of a single cited page (capture_site.py 1.22: page_only + snapshot): "
              f"{RADFORD}, moved to mausa-2016 by Fredrik's ruling of 2026-12-12 (tools/{TOOL} in the contests "
              "repo); its only 200 snapshot, 20161011053647, is the 2016 contest's page (the copies under mausa-2021 "
              "and mausa-2022 were emptied into the host crawls, see reports/run8-useless-copies-2026-12-12.json)"),
    "queue": [{
        "contest": "mausa-2016",
        "seeds": [RADFORD],
        "pivot": "20161105",
        "scopes": [{"host": "www.radford.edu", "path": "/", "rule": "whole-host (undated — repurposing risk)"}],
        "page_only": True,
        "snapshot": RADFORD_TS,
    }],
}
MOVED_FROM = (f"{OLD_DIR} (2026-12-12: the rules of the 1991-1992 season, Finals 4 March 1992, a report of wf-1992; "
              "Fredrik's ruling on description round 8)")


def render(sid: str, doc: dict) -> str:
    return cat.HEADER.format(tool=TOOL) + yaml.dump(doc, Dumper=cat.Dumper, sort_keys=False, allow_unicode=True,
                                                    width=100)


def show_diff(name: str, old: str, new: str) -> None:
    for ln in difflib.unified_diff(old.splitlines(), new.splitlines(), name, name, n=0, lineterm=""):
        print("   ", ln)


def catalogue(series: dict, where: dict, log: list) -> tuple[set, dict, list]:
    """The catalogue side, in memory: series touched, {contest: [urls]} removed, [(from, to, url)] moved."""
    touched, removed, moved = set(), {}, []
    lines: dict[str, list[str]] = {}
    for cid, items in DROP.items():
        sid, c = where[cid]
        for url, why in items:
            hit = [s for s in cat.sources(c) if s["url"] == url]
            if not hit:
                continue
            c["sources"] = [s for s in c["sources"] if s["url"] != url]
            if not c["sources"]:
                del c["sources"]
            removed.setdefault(cid, []).append(url)
            lines.setdefault(cid, []).append(f"{url} is no longer a source: {why}")
            log.append(f"{cid}: drop {url}")
            touched.add(sid)
    for frm, to, url, roles, extra, why, line in MOVES:
        sid_f, cf = where[frm]
        sid_t, ct = where[to]
        hit = [s for s in cat.sources(cf) if s["url"] == url]
        if hit:
            cf["sources"] = [s for s in cf["sources"] if s["url"] != url]
            if not cf["sources"]:
                del cf["sources"]
            removed.setdefault(frm, []).append(url)
            lines.setdefault(frm, []).append(f"{url} {why}")
            log.append(f"{frm}: drop {url} (moved to {to})")
            touched.add(sid_f)
        if cat.find_source(ct, url) is None:
            s, _ = cat.add_source(ct, url, roles[0], **extra)
            s["roles"] = list(roles)
            norm = cat.normalise_source(s)
            s.clear()
            s.update(norm)
            add_line(ct, line)
            moved.append((frm, to, url))
            log.append(f"{to}: add {url} {roles} {extra}")
            touched.add(sid_t)
    for cid, url, role, fields, line in ADD:
        sid, c = where[cid]
        if cat.find_source(c, url) is None:
            s, _ = cat.add_source(c, url, role, **fields)
            norm = cat.normalise_source(s)
            s.clear()
            s.update(norm)
            add_line(c, line)
            log.append(f"{cid}: add {url} [{role}] {fields}")
            touched.add(sid)
    for cid, ls in lines.items():
        sid, c = where[cid]
        add_line(c, "; ".join(ls) + f" {TAIL}")
    # 1. slovenia-2022's preliminary-round sites
    sid, c = where[SLO]
    gone = [s for s in c.get("sites") or [] if not s.get("type") and s.get("location") in SLO_GONE]
    if gone:
        c["sites"] = [s for s in c["sites"] if s not in gone]
        add_line(c, SLO_LINE)
        log.append(f"{SLO}: sites removed {[s['location'] for s in gone]}")
        touched.add(sid)
    # 4. south-russia-2020 online
    sid, c = where[SR]
    if not any(s.get("type") == "online" for s in c.get("sites") or []):
        assert all(s.get("type") for s in c.get("sites") or []), "south-russia-2020 has a physical site"
        c.setdefault("sites", []).append({"type": "online"})
        add_line(c, SR_LINE)
        log.append(f"{SR}: online entry added")
        touched.add(sid)
    return touched, removed, moved


def removed_sources(removed: dict) -> tuple[str, str]:
    rp = ROOT / "data" / "removed-sources.json"
    old = rp.read_text()
    rem = json.loads(old)
    assert json.dumps(rem, indent=1, ensure_ascii=False) + "\n" == old, "removed-sources.json is not in its usual form"
    for cid, urls in removed.items():
        lst = rem.setdefault(cid, [])
        for u in urls:
            if u not in lst:
                lst.append(u)
    # a source that came to a contest must not be listed as taken off it
    for cid, url in [(to, url) for _f, to, url, *_ in MOVES] + [(a[0], a[1]) for a in ADD]:
        if cid in rem and any(norm_key(u) == norm_key(url) for u in rem[cid]):
            rem[cid] = [u for u in rem[cid] if norm_key(u) != norm_key(url)]
    return old, json.dumps(rem, indent=1, ensure_ascii=False) + "\n"


def descriptions(series_of: dict, contests: dict, log: list) -> dict[Path, str]:
    """Drop the descriptions of the sources that left a contest; a moved source's description moves with it."""
    out: dict[Path, str] = {}
    docs: dict[Path, dict] = {}

    def load(cid):
        f = ROOT / "data" / "source-descriptions" / series_of[cid] / f"{cid}.yaml"
        if f not in docs and f.exists():
            docs[f] = yaml.safe_load(f.read_text())
        return f, docs.get(f)

    moving = {(frm, norm_key(url)): to for frm, to, url, *_ in MOVES}
    for cid in sorted(set(DROP) | {m[0] for m in MOVES}):
        f, doc = load(cid)
        if not doc:
            continue
        cited = {norm_key(s["url"]) for s in contests[cid].get("sources") or []}
        gone = {norm_key(u) for u, _w in DROP.get(cid, [])} | {norm_key(m[2]) for m in MOVES if m[0] == cid}
        keep = []
        for e in doc.get("sources") or []:
            k = norm_key(e["url"])
            if k in gone and k not in cited:
                to = moving.get((cid, k))
                if to:
                    ft, dt = load(to)
                    assert dt is not None, f"no description file for {to}"
                    e2 = dict(e)
                    e2["copy"] = e["copy"].replace(OLD_DIR, NEW_DIR)
                    if not any(norm_key(x["url"]) == k for x in dt.get("sources") or []):
                        dt.setdefault("sources", []).append(e2)
                        log.append(f"description {cid} -> {to}: {e['url']}")
                else:
                    log.append(f"description dropped {cid}: {e['url']}")
                continue
            keep.append(e)
        if len(keep) != len(doc.get("sources") or []):
            doc["sources"] = keep
    for f, doc in docs.items():
        old = f.read_text()
        for e in doc.get("sources") or []:
            e["description"] = Lit(e["description"])
        new = old.split("\n", 1)[0] + "\n" + yaml.dump(doc, Dumper=_Dumper, sort_keys=False, allow_unicode=True,
                                                       width=10000)
        if new != old:
            out[f] = new
    return out


def archive_side(write: bool, skip_index: bool, log: list) -> None:
    """2a's copy: the folder, its manifest, its index entry; 2b's queue item."""
    old_d, new_d = ARCH / OLD_DIR, ARCH / NEW_DIR
    assert not (old_d.exists() and new_d.exists()), f"both {OLD_DIR} and {NEW_DIR} exist"
    if old_d.exists():
        log.append(f"archive: mv {OLD_DIR} {NEW_DIR}")
        if write:
            new_d.parent.mkdir(parents=True, exist_ok=True)
            old_d.rename(new_d)
    mf = (new_d if new_d.exists() else old_d) / "manifest.json"
    t = mf.read_text()
    m = json.loads(t)
    assert json.dumps(m, indent=1, ensure_ascii=False) + ("\n" if t.endswith("\n") else "") == t, "manifest form"
    if m.get("contest") != "wf-1992" or "content_caveat" in m or "moved_from" not in m:
        m["contest"] = "wf-1992"
        m.pop("content_caveat", None)
        m["moved_from"] = MOVED_FROM
        log.append(f"archive: {NEW_DIR}/manifest.json: contest wf-1992, content_caveat removed, moved_from")
        if write:
            (new_d / "manifest.json").write_text(json.dumps(m, indent=1, ensure_ascii=False)
                                                  + ("\n" if t.endswith("\n") else ""))
    ip = ARCH / "index.json"
    t = ip.read_text()
    idx = json.loads(t)
    caps = idx["captures"]
    old_p, new_p = f"{OLD_DIR}/message.txt", f"{NEW_DIR}/message.txt"
    at = [i for i, x in enumerate(caps) if x["path"] == old_p]
    if at:
        assert json.dumps(idx, indent=1, ensure_ascii=False) == t, "index.json is not in capture_urls.py's form"
        assert not any(x["path"] == new_p for x in caps)
        e = caps.pop(at[0])
        e["contest"] = "wf-1992"
        e["path"] = new_p
        e.pop("content_caveat", None)
        paths = [x["path"] for x in caps]
        pos = bisect.bisect_left(paths, new_p) if paths == sorted(paths) else at[0]
        caps.insert(pos, e)
        if skip_index:
            log.append(f"archive: index.json entry {old_p} -> {new_p} NOT written (--skip-index)")
        else:
            log.append(f"archive: index.json entry {old_p} -> {new_p} (contest wf-1992, no content_caveat; "
                       f"position {at[0]} -> {pos})")
            if write:
                ip.write_text(json.dumps(idx, indent=1, ensure_ascii=False))
    q = json.dumps(QUEUE_DOC, indent=1, ensure_ascii=False) + "\n"
    if not QUEUE.exists() or QUEUE.read_text() != q:
        log.append(f"archive: {QUEUE.name} (1 item: mausa-2016 {RADFORD} @ {RADFORD_TS})")
        if write:
            QUEUE.write_text(q)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--skip-index", action="store_true")
    a = ap.parse_args()
    series = cat.load_series()
    before = {sid: (ROOT / "series" / f"{sid}.yaml").read_text() for sid in series}
    where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    log: list[str] = []
    touched, removed, _moved = catalogue(series, where, log)
    rem_old, rem_new = removed_sources(removed)
    contests = {cid: c for cid, (_s, c) in where.items()}
    desc = descriptions({cid: s for cid, (s, _c) in where.items()}, contests, log)
    archive_side(a.write, a.skip_index, log)
    for x in log:
        print(" ", x)
    files = [f"series/{sid}.yaml" for sid in sorted(touched)]
    if rem_new != rem_old:
        files.append("data/removed-sources.json")
    files += [str(f.relative_to(ROOT)) for f in desc]
    if not a.write:
        for sid in sorted(touched):
            show_diff(f"series/{sid}.yaml", before[sid], render(sid, series[sid]))
        show_diff("data/removed-sources.json", rem_old, rem_new)
        for f, new in desc.items():
            show_diff(str(f.relative_to(ROOT)), f.read_text(), new)
        print("files:", ", ".join(files) or "none", "(dry run; --write applies)")
        return 0
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], TOOL)
    if rem_new != rem_old:
        (ROOT / "data" / "removed-sources.json").write_text(rem_new)
    for f, new in desc.items():
        f.write_text(new)
    print("written:", ", ".join(files) or "nothing in the contests repo")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
