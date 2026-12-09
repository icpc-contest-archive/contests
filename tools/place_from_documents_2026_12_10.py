#!/usr/bin/env python3
"""Place contests where a document we hold says where they were held (Fredrik, 2026-12-10: "Please update the
locations when we have proper data").

The data: the location facts of the description rounds (data/describe/*/contest-facts.json), read from our
copies of the contests' documents, the newest reading per contest, high confidence only. A fact is applied
only when it names one place:
  - a contest with no site on record (or only the CMS's administrative groups) gets a site there;
  - a contest with one site, or one site in that city, recorded at city or country level (or not placed)
    gets the institution the document names;
  - a placeholder in the free-text `location` (`xxxx`, `TBD`) is replaced by the place.
The institution is a node of locations.yaml when one matches the document's name in that city (by name,
alias, or the same significant words); else a new node under the city, which must be in the tree already.
Not applied, listed in data/locations-from-documents-<day>.json: several places in one fact, a city the
tree lacks, a contest held online, another institution or city than the one on record (a ruling each).
Each applied fact adds a provenance line naming the document. Idempotent.

Usage: python3 tools/place_from_documents_2026_12_10.py [--write]
"""
from __future__ import annotations

import argparse
import datetime
import glob
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import Dumper, dump_series, load_locations, load_series  # noqa: E402
from migrate_locations import MERGE_DROP, is_institution_name, norm, short_slug  # noqa: E402

TOOL = "place_from_documents_2026_12_10.py"
PLACEHOLDER = re.compile(r"^(x{3,}|tbd|tba|n/?a|-+|\?+)$", re.I)
NOT_INST = re.compile(r"\b(faculty|facultad|faculdade|department|dept|building|hall of|main hall|campus|room|auditorium|floor|wing)\b", re.I)
VENUE = re.compile(r"\b(hall|centre|center|hotel|arena|palace|manege|expo|convention)\b", re.I)
MULTI = re.compile(r";|\b(online|remote|virtual|sites? in|with sites|and also|several|multi-site|(?:second|other|another|two|three|four|five) sites?|of (?:two|three|four|five|several) sites)\b", re.I)
ORGANISER = [("nanjing-2021", "cn-nanjing-nuaa", "https://icpc.pku.edu.cn/ssxx/1119_icpcbjzb_130713.htm",
              "南京航空航天大学将军路校区 (Nanjing University of Aeronautics and Astronautics, Jiangjun Road campus), planned on-site venue")]
PLANNED = [("jinan-2021", "https://icpc.pku.edu.cn/ssxx/1119_icpcbjzb_130711.htm",
            "齐鲁工业大学（山东省科学院）长清校区 (Qilu University of Technology, Changqing campus)"),
           ("shanghai-2021", "https://icpc.pku.edu.cn/ssxx/1119_icpcbjzb_130712.htm", "上海大学宝山校区 (Shanghai University, Baoshan campus)")]
IDS = {"The Chinese University of Hong Kong": "cuhk", "Chinese University of Hong Kong": "cuhk",
       "Shumen University 'Episkop Konstantin Preslavski'": "university"}

LOC = load_locations()
INST, CITY = defaultdict(set), defaultdict(set)
for nid, n in LOC.items():
    for k in [n["name"], *(n.get("aliases") or [])]:
        (INST if n["type"] == "institution" else CITY if n["type"] == "city" else defaultdict(set))[norm(k)].add(nid)
KIDS = defaultdict(list)
for nid, n in LOC.items():
    if n.get("parent"):
        KIDS[n["parent"]].append(nid)


def chain(nid):
    out = []
    while nid in LOC:
        out.append(nid)
        nid = LOC[nid].get("parent")
    return out


def of_type(nid, t):
    return next((x for x in chain(nid) if LOC[x]["type"] == t), None)


GENERIC = {"campus", "main", "central"}
STRONG = re.compile(r"\b(universit\w*|institute|instituto|institut|college|polytechn\w*|politehnica|politecn\w*|academy|school)\b", re.I)


def fix(s):
    return re.sub(r"\bhochiminh\b", "Ho Chi Minh", s, flags=re.I)


def sig(name, city=""):
    return set(norm(fix(name)).split()) - MERGE_DROP - GENERIC - set(norm(city).split())


def initials(name):
    words = [w for w in re.split(r"[\s\-]+", re.sub(r"[^\w\s\-]", " ", name)) if w]
    return "".join(w[0] for w in words if w.lower() not in {"of", "and", "for", "the", "de", "la", "del", "at", "in"}).upper()


def find_city(part, countries):
    p = re.sub(r"\s+(?:[A-Z]{2}|\(.*\))$", "", part.strip())          # "Fresno CA", "Milledgeville, GA"
    ids = CITY.get(norm(p), set())
    if countries:
        ids = {i for i in ids if of_type(i, "country") in countries}
    return next(iter(ids)) if len(ids) == 1 else None


def find_inst(part, city, countries):
    ids = INST.get(norm(part), set())
    if countries:
        ids = {i for i in ids if of_type(i, "country") in countries}
    if city:
        ids = {i for i in ids if of_type(i, "city") == city} or (ids if not any(of_type(i, "city") for i in ids) else set())
    if len(ids) == 1:
        return next(iter(ids))
    if city:
        ini = initials(part)
        hit = {k for k in KIDS.get(city, []) if LOC[k]["type"] == "institution" and len(ini) >= 3
               and ini in {LOC[k]["name"].upper(), *[x.upper() for x in LOC[k].get("aliases") or []]}}
        if len(hit) == 1:
            return next(iter(hit))
        s = sig(part, LOC[city]["name"])
        best = []
        for k in KIDS.get(city, []):
            if LOC[k]["type"] != "institution":
                continue
            for nm in [LOC[k]["name"], *(LOC[k].get("aliases") or [])]:
                t = sig(nm, LOC[city]["name"])
                if (s and t and len(s & t) / len(s | t) >= 0.75) or (not s and not t and STRONG.search(part) and STRONG.search(nm)) \
                        or (len(s & t) >= 3 and len(s & t) / min(len(s), len(t)) >= 0.8):
                    best.append(k)
        best = sorted(set(best))
        if len(best) == 1:
            return best[0]
    return None


def resolve(value, countries):
    """-> (node id, kind, new-node spec or None, why-not)"""
    if MULTI.search(value):
        return None, None, None, "several places or online"
    acr = [x for x in re.findall(r"\(([A-Z][A-Z\-]{1,9})\)", value)]
    v = re.sub(r"\([^()]*\)", " ", value).replace('"', "").replace("“", "").replace("”", "")
    raw = [p.strip(" .") for p in re.split(r",", v) if p.strip(" .")]
    parts = []
    for p in raw:
        if parts and ("&" in p or re.match(r"(Technology|Science|Engineering|Arts)\b", p)) and not find_city(p, countries) \
                and (is_institution_name(parts[-1]) or STRONG.search(parts[-1])):
            parts[-1] += ", " + p
        else:
            parts.append(p)
    for p in parts:
        if re.search(r"(^|\s)and\s", p) and not (STRONG.search(p) or is_institution_name(p)):
            return None, None, None, "several places"
    cities = {c for p in parts if (c := find_city(p, countries))}
    if len(cities) > 1:
        return None, None, None, "several cities"
    city = next(iter(cities), None)
    inst_parts = [p for p in parts if not find_city(p, countries) and not NOT_INST.search(p)
                  and (is_institution_name(p) or VENUE.search(p))]
    inst_parts.sort(key=lambda p: 0 if STRONG.search(p) else 1)
    for x in acr:
        n = find_inst(x, city, countries)
        if n:
            return n, "inst", None, None
    for p in inst_parts + [p for p in parts if p not in inst_parts and not find_city(p, countries)]:
        n = find_inst(p, city, countries)
        if n:
            return n, "inst", None, None
    if len(inst_parts) > 1 and " and " in value:
        return None, None, None, "several places"
    if inst_parts and city:
        name = re.sub(r"^the\s+", "", inst_parts[0].strip(), flags=re.I)
        m = re.search(r"\bof\s+(.+)$", name)
        if m and STRONG.search(m.group(1)) and STRONG.search(name[:m.start()]):
            name = m.group(1)                       # "Polytechnic Institute of Siberian Federal University"
            n = find_inst(name, city, countries)
            if n:
                return n, "inst", None, None
        if name.isupper() or len(name) < 4:
            return city, "city", None, None
        same = [k for k, n in LOC.items() if n["type"] == "institution" and of_type(k, "country") == of_type(city, "country")
                and ((sig(n["name"]) and sig(n["name"]) == sig(name))
                     or (len(sig(n["name"]) & sig(name)) >= 3 and len(sig(n["name"]) & sig(name)) / min(len(sig(n["name"])), len(sig(name))) >= 0.8)
                     or initials(name) in {(a or "").upper() for a in n.get("aliases") or []})]
        if same:
            return None, None, None, f"on record in another city: {LOC[same[0]]['name']} ({LOC[LOC[same[0]]['parent']]['name']})"
        words = [w for w in re.findall(r"[\w']+", name) if w.lower() not in {"of", "and", "for", "the", "de", "la", "del"}
                 and norm(w) not in set(norm(LOC[city]["name"]).split())]
        ini = initials(name)
        tail = IDS.get(name) or (ini.lower() if STRONG.search(name) and len(words) >= 3 and len(ini) >= 3 else short_slug(name, LOC[city]["name"]))
        nid = f"{city}-{tail}"
        if nid in LOC:
            if LOC[nid].get("parent") == city and (LOC[nid]["name"] == name or ini in LOC[nid]["name"].upper().split()):
                return nid, "inst", None, None
            return None, None, None, f"id {nid} taken by {LOC[nid]['name']}"
        spec = {"id": nid, "name": name, "type": "institution", "parent": city}
        al = [x for x in acr if not any(x in (n.get("aliases") or []) and of_type(k, "country") == of_type(city, "country") for k, n in LOC.items())]
        if al:
            spec["aliases"] = al
        return nid, "inst", spec, None
    if inst_parts and not city:
        return None, None, None, "institution in a city not in the tree, or no city named"
    if city:
        return city, "city", None, None
    return None, None, None, "no place resolved"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    facts = {}
    for f in sorted(glob.glob(str(ROOT / "data" / "describe" / "*" / "contest-facts.json"))):
        run = Path(f).parent.name
        d = json.loads(Path(f).read_text())
        for r in (d if isinstance(d, list) else next(iter(d.values()))):
            if r.get("fact") == "location":
                facts[r["contest"]] = (run, r)
    series = load_series()
    where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    ser_countries = defaultdict(Counter)
    for sid, doc in series.items():
        for c in doc["contests"]:
            for s in c.get("sites") or []:
                if s.get("location") in LOC:
                    ser_countries[sid][of_type(s["location"], "country")] += 1
    done, listed, new_nodes, touched = [], [], {}, set()
    for cid, (run, r) in sorted(facts.items()):
        if cid not in where or r.get("confidence") != "high":
            continue
        sid, c = where[cid]
        sites = c.get("sites") or []
        countries = {of_type(s["location"], "country") for s in sites if s.get("location") in LOC} - {None}
        if not countries and ser_countries[sid]:    # every country the series has held a tenth of its sites in
            tot = sum(ser_countries[sid].values())      # (ECNA: the US and Canada), not only the most common one
            countries = {k for k, n in ser_countries[sid].items() if k and n >= 0.1 * tot}
        T, kind, spec, why = resolve(r["value"], countries)
        if not T:
            listed.append({"contest": cid, "value": r["value"], "why": why, "run": run})
            continue
        CT = T if kind == "city" else (spec["parent"] if spec else of_type(T, "city"))
        known = set(chain(T)) if not spec else {T, *chain(spec["parent"])}
        phys = [s for s in sites if not s.get("type")]
        act, target = None, None
        if not phys and any(s.get("type") == "online" for s in sites):
            listed.append({"contest": cid, "value": r["value"], "why": "the contest ran online", "run": run}); continue
        if not phys:
            act = "add"
        elif len(phys) == 1:
            L = phys[0].get("location")
            if L == T or (kind == "city" and L in LOC and T in chain(L)):
                act = "same"
            elif L is None or L in known:
                act, target = "set", phys[0]
            else:
                listed.append({"contest": cid, "value": r["value"], "run": run,
                               "why": f"on record: {LOC[L]['name'] if L in LOC else L}"}); continue
        else:
            if any(p.get("location") == T for p in phys):
                act = "same"
            else:
                inc = [p for p in phys if p.get("location") == CT]
                if kind == "inst" and len(inc) == 1:
                    act, target = "set", inc[0]
                else:
                    listed.append({"contest": cid, "value": r["value"], "run": run, "why": "several sites on record"}); continue
        loc_str = c.get("location") or ""
        toks = [t.strip() for t in loc_str.split(";")] if loc_str else []
        disp = re.sub(r"\s+,", ",", re.sub(r"\s+", " ", re.sub(r"\([^()]*\)", "", r["value"]).replace('"', ""))).strip(" ,")
        new_str = loc_str
        if not toks:
            new_str = disp if act in ("add", "set") else loc_str
        elif any(PLACEHOLDER.match(t) for t in toks):
            new_str = "; ".join(disp if PLACEHOLDER.match(t) else t for t in toks)
        if act == "same" and new_str == loc_str:
            continue
        if spec:
            new_nodes[spec["id"]] = spec
            if spec["id"] not in LOC:
                LOC[spec["id"]] = spec
                KIDS[spec["parent"]].append(spec["id"])
                INST[norm(spec["name"])].add(spec["id"])
        done.append({"contest": cid, "action": act, "node": T, "kind": kind, "new_node": bool(spec),
                     "was": target.get("location") if target else None, "value": r["value"],
                     "location": [loc_str, new_str] if new_str != loc_str else None, "run": run, "from": r.get("from")})
        if a.write:
            if act == "add":
                sites.append({"location": T})
                c["sites"] = sites
            elif act == "set":
                target["location"] = T
            if new_str != loc_str:
                c["location"] = new_str
            day = re.search(r"\d{4}-\d{2}-\d{2}", run)
            line = (f"location {disp} read from {r.get('from') or 'a document we hold'} "
                    f"(description round {day.group(0) if day else run}; placed 2026-12-10)")
            if line not in (c.get("provenance") or []):
                c.setdefault("provenance", []).append(line)
            touched.add(sid)
    # the ICPC Beijing headquarters articles (2026-12-10): written before the contest; a planned venue is not where
    # a contest was held, but it names the organiser, which is where an online contest is placed (DEFINITIONS.md)
    for cid, nid, url, value in ORGANISER:
        sid, c = where[cid]
        if any(s.get("location") == nid for s in c.get("sites") or []):
            continue
        on = [s for s in c.get("sites") or [] if s.get("type") == "online" and s.get("location") in (of_type(nid, "city"), None)]
        if len(on) != 1 or any(not s.get("type") for s in c.get("sites") or []):
            listed.append({"contest": cid, "value": value, "why": "organiser: the contest is not on record as online at one site"}); continue
        loc_str = c.get("location") or ""
        new_str = "; ".join(LOC[nid]["name"] + " (organiser; held online)" if PLACEHOLDER.match(t.strip()) else t.strip() for t in loc_str.split(";")) if loc_str else loc_str
        done.append({"contest": cid, "action": "organiser", "node": nid, "kind": "inst", "new_node": False, "was": on[0].get("location"),
                     "value": value, "location": [loc_str, new_str] if new_str != loc_str else None, "run": "article", "from": url})
        if a.write:
            on[0]["location"] = nid
            c["location"] = new_str
            line = f"organiser {LOC[nid]['name']} read from {url} (the organisers' announcement; placed 2026-12-10)"
            if line not in (c.get("provenance") or []):
                c.setdefault("provenance", []).append(line)
            touched.add(sid)
    for cid, url, value in PLANNED:
        listed.append({"contest": cid, "value": value, "from": url,
                       "why": "planned venue only: the organisers' announcement, written before the contest with a covid caveat"})
    print(Counter(d["action"] for d in done), f"{len(new_nodes)} new nodes;", f"{len(listed)} listed:",
          Counter(x["why"].split(":")[0] for x in listed))
    out = ROOT / "data" / "locations-from-documents-2026-12-10.json"
    if a.write:
        if new_nodes:
            p = ROOT / "locations.yaml"
            text = p.read_text()
            hdr = "".join(l for l in text.splitlines(True) if l.startswith("#"))
            doc = yaml.safe_load(text)
            have = {n["id"] for n in doc["locations"]}
            for k, n in new_nodes.items():          # the file is in tree order: a new node goes after its city's block
                if k not in have:
                    L = doc["locations"]
                    L.insert(max(i for i, x in enumerate(L) if x["id"] == n["parent"] or x.get("parent") == n["parent"]) + 1, n)
            p.write_text(hdr + yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100))
        for sid in sorted(touched):
            dump_series(sid, series[sid], TOOL)
        out.write_text(json.dumps({"applied": done, "listed": listed}, indent=1, ensure_ascii=False) + "\n")
        print(f"written: {len(touched)} series files; {out.relative_to(ROOT)}")
    else:
        json.dump({"applied": done, "listed": listed}, open("/tmp/loc-dry.json", "w"), indent=1, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
