#!/usr/bin/env python3
"""coimbatore-2005's `online.pdf` is the problem set of the preliminary round (2026-12-08).

The document is headed "Coimbatore Site, 12th November 2005" and has five problems, none of them in the
regional's set. The organisers' site (held, http://www.amrita.edu/icpc/prelims.htm and dates.htm) says: a
preliminary contest on 12 November 2005, over the Internet, three hours, five problems; the main contest
on 11-12 December 2005 at Amrita University. A round is a contest of its own and its documents belong to
it (rulings 2026-11-24, 2026-11-25, 2026-12-08), so:
  - the contest coimbatore-online-2005 enters the catalogue (new series coimbatore-online), parent coimbatore-2005;
  - the source moves there with its copy (../archive/coimbatore-online/coimbatore-online-2005/problemset/);
  - its five problems become the set coimbatore-online-2005, with the statement's titles.
Idempotent. Run build_resources.py afterwards.
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from content_check_pack import norm_key  # noqa: E402
from describe_apply import Lit, _Dumper  # noqa: E402
from mine_judge_links import dump_set, pid  # noqa: E402

TOOL = "add_coimbatore_online_2005_2026_12_08.py"
OLD, NEW, SER = "coimbatore-2005", "coimbatore-online-2005", "coimbatore-online"
URL = "http://www.amrita.edu/icpc/downloads/online.pdf"
CAP = "20060226-wayback-e8f87488"
TITLES = ["Counting Primes", "Child's Play", "Kisses and Slaps", "The Best Schedule", "Tom and Jerry"]


def main() -> int:
    series = cat.load_series()
    old = next(c for c in series["coimbatore"]["contests"] if c["id"] == OLD)
    src = next((s for s in old.get("sources") or [] if norm_key(s["url"]) == norm_key(URL)), None)
    if SER not in series:
        if src is None:
            src = {"url": URL, "roles": ["problemset"]}
        src = {k: v for k, v in src.items() if k not in ("note", "archived")}
        src["contains"] = ["statement"]
        src["note"] = f"was filed under {OLD}; the document is the preliminary round's problem set (read 2026-12-08)"
        doc = {"series": {"id": SER, "name": "ACM Asia Programming Contest - Coimbatore, Preliminary Contest (Online)",
                          "tier": "subregional", "region": "Asia West", "naming": "season-start"},
               "contests": [{
                   "id": NEW, "season": 2006, "name": "2005 ACM Asia Programming Contest - Coimbatore, Preliminary Contest",
                   "date": "2005-11-12", "location": "Internet", "parent": OLD, "sources": [src],
                   "problems": {"set": NEW},
                   "provenance": [
                       "ran: its problem set is held, headed \"Asia Region, Coimbatore Site … 12th November 2005\" "
                       f"({URL}, Wayback 2006-02-26)",
                       "date, medium and format from the organisers' site as held: \"The preliminary contest will be held on "
                       "12th November 2005 … three hours … five posed programming problems … over the Internet\" "
                       "(http://www.amrita.edu/icpc/prelims.htm, Wayback 2006-01-25); no CMS record",
                   ]}]}
        cat.dump_series(SER, doc, TOOL)
        print(f"{NEW} added in the new series {SER}")
    if any(norm_key(s["url"]) == norm_key(URL) for s in old.get("sources") or []):
        old["sources"] = [s for s in old["sources"] if norm_key(s["url"]) != norm_key(URL)]
        cat.dump_series("coimbatore", series["coimbatore"], TOOL)
        rp = ROOT / "data" / "removed-sources.json"
        r = json.loads(rp.read_text())
        r.setdefault(OLD, [])
        if URL not in r[OLD]:
            r[OLD].append(URL)
        rp.write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n")
        print(f"{OLD}: the source left")
    f = ROOT / "problemsets" / f"{NEW}.yaml"
    if not f.exists():
        probs, letters = [], {}
        for n, name in enumerate(TITLES):
            L = "ABCDE"[n]
            p = {"id": pid(None, NEW, L, name), "name": name}
            probs.append(p)
            letters[L] = p["id"]
        f.write_text(dump_set({"id": NEW, "count": 5, "contests": [{"contest": NEW, "letters": letters}], "problems": probs,
                               "provenance": [f"problem names read from the published statement {URL} (capture "
                                              f"coimbatore-online/{NEW}/problemset/{CAP}/online.pdf) ({TOOL}, 2026-12-08)"]}))
        print(f"{NEW}: 5 problems listed")
    # the copy
    ip = ARCH / "index.json"
    idx = json.loads(ip.read_text())
    od, nd = ARCH / "coimbatore" / OLD / "problemset" / CAP, ARCH / SER / NEW / "problemset" / CAP
    if od.exists() and not nd.exists():
        nd.parent.mkdir(parents=True, exist_ok=True)
        od.rename(nd)
        mf = nd / "manifest.json"
        if mf.exists():
            m = json.loads(mf.read_text())
            m["contest"] = NEW
            m["moved_from"] = f"coimbatore/{OLD}/problemset/{CAP} (2026-12-08: the preliminary round's problem set)"
            mf.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
        for c in idx["captures"]:
            if c["path"].startswith(f"coimbatore/{OLD}/problemset/{CAP}/"):
                c["path"] = c["path"].replace(f"coimbatore/{OLD}/", f"{SER}/{NEW}/", 1)
                c["contest"] = NEW
        ip.write_text(json.dumps(idx, indent=1, ensure_ascii=False))
        print("copy moved")
    # its description
    D = ROOT / "data" / "source-descriptions"
    of, nf = D / "coimbatore" / f"{OLD}.yaml", D / SER / f"{NEW}.yaml"
    if of.exists() and not nf.exists():
        d = yaml.safe_load(of.read_text())
        mine = [e for e in d["sources"] if norm_key(e["url"]) == norm_key(URL)]
        if mine:
            head = of.read_text().split("\n", 1)[0] + "\n"
            for e in mine:
                e["copy"] = e["copy"].replace(f"coimbatore/{OLD}/", f"{SER}/{NEW}/", 1)
            d["sources"] = [e for e in d["sources"] if e not in mine]
            for doc, path in ((d, of), ({"contest": NEW, "sources": mine}, nf)):
                for e in doc["sources"]:
                    e["description"] = Lit(e["description"])
                path.parent.mkdir(exist_ok=True)
                path.write_text(head + yaml.dump(doc, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=10000))
            print("description moved")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
