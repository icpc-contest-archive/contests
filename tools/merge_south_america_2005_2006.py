#!/usr/bin/env python3
"""south-america-2005 and south-america-2006 join latam-2005 and latam-2006 (open issue 3, 2026-12-06).

South America outside Brazil and Brazil's final were sites of one Latin America regional, on the same
day, with one problem set (ruling of 2026-11-12, tools/merge_problemsets.py). For 2005 and 2006 the
contest outside Brazil still had a set of its own with the same nine problems:
  2005: other problem ids (no shared judge link joined them on 2026-11-26); the same nine names under the
        same letters as brazil-2005. The latam ids are kept; the south-america ids become aliases (old
        problem pages redirect) and their judge links (Live Archive, beecrowd, HIT) join the rows.
  2006: the same ids already (tools/unify_shared_problems.py). Its letters were "unknown"; our copy of
        its statement (south-america/south-america-2006/problemset/20061218-wayback-767c7f84/problems.pdf,
        "South American Regional Contests, November 10-11, 2006") letters them A-I as brazil-2006.
The replaced set files are moved to ../_to_delete/problemsets-merged-2026-12-06/ (the mount refuses
unlink); their ids become aliases of the latam sets. Every check runs before anything is written.
Idempotent.
"""
import shutil
import sys
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "merge_south_america_2005_2006.py"
DAY = "2026-12-06"
HEAD = "# Problem set (DEFINITIONS.md, Problems): holdings, member contests with letter maps, problems.\n"
TRASH = ROOT.parent / "_to_delete" / "problemsets-merged-2026-12-06"
LETTERS_2006 = ("letters A-I read from our copy of the statement of south-america-2006 "
                "(south-america/south-america-2006/problemset/20061218-wayback-767c7f84/problems.pdf, "
                "'South American Regional Contests, November 10-11, 2006'), as brazil-2006")


def norm(t):
    t = unicodedata.normalize("NFKD", t or "").casefold()
    return "".join(ch for ch in t if ch.isalnum() and unicodedata.category(ch) != "Mn")


class Stop(Exception):
    pass


def merge(year):
    big_f, sa_f = ROOT / "problemsets" / f"latam-{year}.yaml", ROOT / "problemsets" / f"south-america-{year}.yaml"
    cid = f"south-america-{year}"
    if not sa_f.exists():
        return None
    big, sa = yaml.safe_load(big_f.read_text()), yaml.safe_load(sa_f.read_text())
    if any(e["contest"] == cid for e in big["contests"]):
        raise Stop(f"{year}: {cid} is in latam-{year} already but its own set is still there")
    if big.get("count") != sa.get("count"):
        raise Stop(f"{year}: counts differ ({big.get('count')} and {sa.get('count')})")
    by_name = {norm(p["name"]): p for p in big["problems"]}
    if set(by_name) != {norm(p["name"]) for p in sa["problems"]}:
        raise Stop(f"{year}: the two lists are not the same list")
    br = next(e for e in big["contests"] if e["contest"] == f"brazil-{year}")
    br_letter = {pid: L for L, pid in br["letters"].items()}
    kept = {}  # south-america id -> latam row
    for p in sa["problems"]:
        row = by_name[norm(p["name"])]
        kept[p["id"]] = row
        if p.get("uuid") and row.get("uuid") and p["uuid"] != row["uuid"]:
            raise Stop(f"{year}: {p['name']}: two uuids")
        if p["id"] != row["id"]:
            row["aliases"] = sorted(set(row.get("aliases") or []) | {p["id"]} | set(p.get("aliases") or []))
        have = {(j["judge"], j["url"]) for j in row.get("judges") or []}
        for j in p.get("judges") or []:
            if (j["judge"], j["url"]) not in have:
                row.setdefault("judges", []).append(j)
        for k, v in p.items():
            if k not in ("id", "name", "aliases", "judges") and k not in row:
                row[k] = v
    sa_entry = sa["contests"][0]
    if [e["contest"] for e in sa["contests"]] != [cid]:
        raise Stop(f"{year}: {sa['id']} has other contests")
    if sa_entry.get("letters"):
        letters = {L: kept[pid]["id"] for L, pid in sa_entry["letters"].items()}
        how = "its own letters"
    else:
        # 2006: from its statement, which names the same problems in Brazil's order
        letters = dict(br["letters"])
        how = LETTERS_2006
    for L, pid in letters.items():
        if br_letter.get(pid) != L:
            raise Stop(f"{year}: letter {L} is another problem in brazil-{year}")
    big["contests"] = sorted(big["contests"] + [{"contest": cid, "letters": letters}], key=lambda e: e["contest"])
    big["aliases"] = sorted(set(big.get("aliases") or []) | {sa["id"]} | set(sa.get("aliases") or []))
    big["provenance"] = (big.get("provenance") or []) + [x for x in sa.get("provenance") or [] if x not in (big.get("provenance") or [])] + [
        f"{DAY}: {cid} joins: a site of this regional, with the same nine problems; its own set {sa['id']} is "
        f"merged in ({how}; tools/{TOOL})"]
    return big_f, big, sa_f


def main() -> int:
    done = []
    try:
        plans = [m for m in (merge(2005), merge(2006)) if m]
    except Stop as e:
        print("stopped, nothing written:", e)
        return 1
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    touched = set()
    for big_f, big, sa_f in plans:
        big_f.write_text(HEAD + yaml.dump(big, Dumper=cat.Dumper, sort_keys=False, allow_unicode=True, width=100))
        TRASH.mkdir(parents=True, exist_ok=True)
        shutil.move(str(sa_f), str(TRASH / sa_f.name))
        cid = sa_f.stem
        c = byid[cid]
        c.setdefault("problems", {})["set"] = big["id"]
        touched.add(where[cid])
        done.append(f"{cid} -> {big['id']}")
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], TOOL)
    print("merged:", done or "nothing to do")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
