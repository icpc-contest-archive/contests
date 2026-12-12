#!/usr/bin/env python3
"""The other 22 editions of the ACM Hong Kong Chapter's contest (Fredrik, 2026-12-12: "Yes" to the parents listed in
reports/followups-2026-12-12.md).

Each edition is on the chapter's list of past winners. Its parent is inferred by the rule for Asia's national contests
(DEFINITIONS.md): the regionals of its season whose results name a Hong Kong university, found by a text search of the
results copies we hold (2026-12-12). The mainland campuses (CUHK Shenzhen, HKUST Guangzhou) do not count. 1991 and
1992 have `parent: null`: no Hong Kong university is in the season's Asian regionals. 1998 gets its day and host from
the chapter's 1998 page, 2009 its host from HKUST's news page.

Idempotent. Usage: python3 tools/apply_followups_2026_12_12d.py [--write]
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_rulings_2026_12_12 import HK_PAST, reorder  # noqa: E402
from catalogue import Dumper, add_source, dump_series, load_series  # noqa: E402

TOOL = "apply_followups_2026_12_12d.py"
DAY = "2026-12-12"
HKUST09 = "https://cse.hkust.edu.hk/News/ACM_ICPC_HK2009/"
CUHK, HKUST, HKU, CITYU = ("The Chinese University of Hong Kong", "Hong Kong University of Science and Technology",
                           "The University of Hong Kong", "City University of Hong Kong")
CHAMP = {1991: HKU, 1992: HKUST, 1996: HKUST, 1997: CUHK, 1998: CITYU, 1999: CUHK, 2001: CUHK, 2002: CUHK, 2003: CUHK,
         2004: HKUST, 2005: HKUST, 2006: HKU, 2007: CITYU, 2008: HKU, 2009: CUHK, 2010: CUHK, 2011: HKUST, 2012: CUHK,
         2013: HKUST, 2014: HKU, 2015: HKU, 2023: CUHK}
PARENTS = {
    1991: "", 1992: "", 1996: "taiwan", 1997: "shanghai taiwan", 1998: "japan shanghai taiwan",
    1999: "dhaka japan shanghai", 2001: "japan shanghai singapore taiwan", 2002: "japan korea manila taiwan xian",
    2003: "beijing guangzhou japan korea manila taiwan", 2004: "korea manila shanghai taiwan",
    2005: "hangzhou japan korea manila taiwan", 2006: "beijing japan korea manila taiwan vietnam",
    2007: "chengdu japan korea singapore taiwan vietnam", 2008: "jakarta japan",
    2009: "harbin jakarta japan korea manila ningbo taiwan thailand wuhan",
    2010: "jakarta kuala-lumpur taiwan vietnam", 2011: "fuzhou japan kuala-lumpur manila taiwan thailand",
    2012: "chengdu hangzhou jakarta japan korea taiwan thailand vietnam",
    2013: "changsha hangzhou jakarta taiwan thailand vietnam",
    2014: "beijing guangzhou korea kuala-lumpur shanghai taiwan thailand xian",
    2015: "beijing hefei japan korea shanghai shenyang singapore taiwan thailand",
    2023: "hangzhou hefei jinan macau nanjing shenyang xian"}
NEW_NODES = [("hk-hong-kong-hkbu", "Hong Kong Baptist University"),
             ("hk-hong-kong-hkust", "Hong Kong University of Science and Technology")]
HK_NOTES = (
    "The ACM Hong Kong Chapter's own contest, held since 1991 for teams of the universities of Hong Kong (later Macao "
    "too); the chapter calls it a local contest. It is Hong Kong's contest of its universities, and mainline for "
    "every edition under the rule for Asia's national contests (Fredrik, 2026-12-12: 'mainline it'): an edition "
    "advances to the Hong Kong regional in a season that has one, otherwise to the regionals its schools entered, "
    "read from the results we hold. In 1993 and 1994 the winner went straight to the World Finals as Hong Kong's team "
    "(the Far East was one region then, with one place for Taiwan and one for Hong Kong). The year in the id is the "
    "year on the chapter's list of winners; the contests whose date is known ran in June, before the season's "
    "regionals. The list has no contest for 2020 or 2021.")


def edition(y: int) -> dict:
    ps = [f"{s}-{y}" for s in PARENTS[y].split()]
    c = {"id": f"hong-kong-chapter-{y}", "season": y + 1, "location": "Hong Kong", "cms_ids": [],
         "sites": [{"location": "hk-hong-kong"}], "parent": None if not ps else ps[0] if len(ps) == 1 else ps,
         "sources": [{"url": HK_PAST, "roles": ["winners"], "scope": "champion"}],
         "provenance": [f"ran: the chapter's list of past contest winners has {y}, {CHAMP[y]} ({HK_PAST}, live, read {DAY})"],
         "notes": f"champion: {CHAMP[y]}"}
    if ps:
        c["provenance"].append(
            f"parent inferred (DEFINITIONS.md, Asia's national contests): the regionals of season {y + 1} whose results "
            f"name a Hong Kong university, by a text search of the results copies we hold ({DAY}; "
            "reports/followups-2026-12-12.md). The lists were not read one by one; a regional whose results we do not "
            "hold in a readable copy is not on it")
    else:
        c["provenance"].append(
            f"parent null (DEFINITIONS.md, Asia's national contests): no Hong Kong university is named in the results we "
            f"hold of the Asian regionals of season {y + 1} ({DAY})")
    c["provenance"].append(f"entered {DAY} (Fredrik: 'Yes' to the parents listed in reports/followups-2026-12-12.md)")
    if y == 1998:
        c.update(date="1998-06-27", location="Hong Kong Baptist University", sites=[{"location": "hk-hong-kong-hkbu"}])
        c["provenance"].append(
            "date and host: the chapter's 1998 page, read in the Wayback Machine on 2026-12-11, has the Seventh "
            "Scholastic Programming Contest on 27 June 1998 at Hong Kong Baptist University, 13 teams from seven "
            "universities in Hong Kong and Macao (reports/allegheny-capital-hong-kong-nena-2026-12-10.md, addendum; the "
            "page's address was not kept and the Wayback Machine was offline when this was entered, so it is not a "
            "source yet)")
        c["notes"] += "; 13 teams from seven universities in Hong Kong and Macao"
    if y == 2009:
        c.update(location="Hong Kong University of Science and Technology", sites=[{"location": "hk-hong-kong-hkust"}])
        add_source(c, HKUST09, "report")
        c["provenance"].append(f"host: HKUST's news page is titled 'HKUST Hosts ACM Collegiate Programming Contest (Hong "
                               f"Kong) 2009' ({HKUST09}, live, read {DAY}); the day is not entered")
    if y not in (1998, 2009):
        c["provenance"].append("date and host are not known")
    return reorder(c)


def main() -> int:
    write = "--write" in sys.argv
    series = load_series()
    by_id = {c["id"]: c for doc in series.values() for c in doc["contests"]}
    hk = series["hong-kong-chapter"]
    have = {c["id"] for c in hk["contests"]}
    added = [edition(y) for y in sorted(CHAMP) if f"hong-kong-chapter-{y}" not in have]
    for c in added:
        ps = c["parent"] if isinstance(c["parent"], list) else [c["parent"]] if c["parent"] else []
        for p in ps:
            assert p in by_id and by_id[p].get("season") == c["season"], (c["id"], p)
    lp = ROOT / "locations.yaml"
    text = lp.read_text()
    ldoc = yaml.safe_load(text)
    L = ldoc["locations"]
    ids = {n["id"] for n in L}
    new_nodes = [n for n in NEW_NODES if n[0] not in ids]
    print(len(added), "editions to add;", len(new_nodes), "new nodes")
    for c in added:
        print(" ", c["id"], "->", c["parent"])
    if not write or not (added or new_nodes):
        return 0
    for nid, name in new_nodes:
        sib = [i for i, n in enumerate(L) if n.get("parent") == "hk-hong-kong"]
        at = next((i for i in sib if L[i]["id"] > nid), sib[-1] + 1)
        L.insert(at, {"id": nid, "name": name, "type": "institution", "parent": "hk-hong-kong"})
    if new_nodes:
        hdr = "".join(l for l in text.splitlines(True) if l.startswith("#"))
        lp.write_text(hdr + yaml.dump(ldoc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100))
    if added:
        cs = sorted(hk["contests"] + added, key=lambda c: int(c["id"][-4:]))
        for a, b in zip(cs, cs[1:]):
            a["next"] = b["id"]
        hk["contests"] = [reorder(c) for c in cs]
        hk["series"]["notes"] = HK_NOTES
        dump_series("hong-kong-chapter", hk, TOOL)
    print("written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
