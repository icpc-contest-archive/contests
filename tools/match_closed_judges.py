#!/usr/bin/env python3
"""Match the snapshots of the dead judges' problem pages to catalogue problems (decision 47).

Reads the pages fetched by _hunt/dead-judges-2026-12-02/fetch_snapshots.py (one Wayback snapshot per
problem page of HIT, BZOJ, FZU, CSU and HRBUST) and writes data/closed-judge-links-2026-12-03.json.
A page is matched when both hold: its source line (BZOJ: the tag before the title) names a catalogue
series and a year, and its title is a title in the set of that contest. Nothing else is guessed.
tools/add_closed_judges_2026_12_03.py then adds the links. Both can be run again after a new fetch.
"""
from __future__ import annotations

import collections
import gzip
import html
import json
import re
import sys
import zlib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import load_contests  # noqa: E402

PAGES = ROOT.parent / "_hunt" / "dead-judges-2026-12-02"
OUT = ROOT / "data" / "closed-judge-links-2026-12-03.json"
PARSE = {   # judge: (title, source)
    "bzoj": (r"<title>[^<]*? \d+\. -- (.*?)</title>", r"<h2>Source</h2>\s*<div[^>]*>(.*?)</div>"),
    "fzu": (r"<b>\s*Problem \d+\s+(.*?)</b>", r"Source</h2>(.*?)(?:</div>|<h2|<br)"),
    "csu": (r"<title>(.*?)</title>", r"Source</h2>\s*<div[^>]*>(.*?)</div>"),
    "hrbust": (r"<title>\d+ (.*?) @Hrbust", r"Source</.*?>(.*?)</"),
    "hit": (r"<h1[^>]*>\s*(.*?)\s*</h1>", r"<strong>Source</strong>\s*:\s*(.*?)</td>"),
}
ADDRESS = {"hit": r"^http://acm\.hit\.edu\.cn/hoj/problem/view\?id=(\d+)$",
           "bzoj": r"^https?://www\.lydsy\.com/JudgeOnline/problem\.php\?id=(\d+)$",
           "fzu": r"^http://acm\.fzu\.edu\.cn/problem\.php\?pid=(\d+)$"}
NENA = ["nena-north", "nena-west", "nena-east", "nena-central", "nena-atlantic"]
ALIAS = [   # words of a source line -> series
    (r"North-America North-East Preliminary", NENA),
    (r"Mid-Central European", ["mcerc"]), (r"Central European|Cerc", ["cerc"]), (r"East Central North America", ["ecna"]),
    (r"Mid-Central USA|Mid-central", ["mcpc"]), (r"South Central USA", ["scusa"]), (r"Beijing", ["beijing"]),
    (r"Greater New ?York", ["gny"]), (r"Tehran", ["tehran"]), (r"Northwestern Europe|NWERC", ["nwerc"]),
    (r"Southwestern Europe|SWERC", ["swerc"]), (r"Southeastern Europe|Seerc", ["seerc"]), (r"Pacific Northwest", ["pacnw"]),
    (r"South African", ["south-africa"]), (r"Taiwan|kaohsiung", ["taiwan"]), (r"South America", ["south-america"]),
    (r"Ehime|Aizu|Kanazawa|Tsukuba|Japan(?! ?\d* ?Domestic)", ["japan"]), (r"Domestic", ["japan-domestic"]),
    (r"Taejon", ["korea"]), (r"Mid-Atlantic", ["mausa"]), (r"Northeastern Europe|Neerc", ["neerc"]),
    (r"Nordic Collegiate", ["nordic"]), (r"Benelux", ["bapc"]), (r"CTU Open", ["ctuo"]), (r"Fuzhou", ["fuzhou"]),
    (r"Shanghai", ["shanghai"]),
]
OTHER_ROUND = r"Preliminary|Preliminery|Online Contest|Local"   # a round the catalogue files apart, or no ICPC contest


def text(b: bytes) -> str:
    if b[:2] == b"\x1f\x8b":
        try:
            b = gzip.decompress(b)
        except Exception:  # noqa: BLE001
            try:
                b = zlib.decompressobj(31).decompress(b)
            except Exception:  # noqa: BLE001
                pass
    for enc in ("utf-8", "gb18030"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            pass
    return b.decode("utf-8", "replace")


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def norm(t: str) -> str:
    return re.sub(r"[^a-z0-9]", "", t.lower())


def main() -> int:
    contests = load_contests()
    titles = collections.defaultdict(list)
    for f in sorted((ROOT / "problemsets").glob("*.yaml")):
        d = yaml.safe_load(f.read_text())
        members = [m["contest"] for m in d.get("contests") or []]
        for p in d.get("problems") or []:
            for n in [p.get("name"), *(p.get("other_names") or [])]:
                if n and norm(n):
                    titles[norm(n)].append((d["id"], p["id"], members))
    links, unmatched, pages = [], [], {}
    for judge, (pt, ps) in PARSE.items():
        index = json.loads((PAGES / judge / "index.json").read_text())
        pages[judge] = {"in_index": len(index), "fetched": sum("bytes" in r for r in index.values()),
                        "failed": sum("error" in r for r in index.values()), "notices": sum(bool(r.get("notice")) for r in index.values())}
        for num, r in sorted(index.items(), key=lambda kv: int(kv[0])):
            p = PAGES / judge / f"{num}.html"
            if "bytes" not in r or r.get("notice") or not p.exists():
                continue
            t = text(p.read_bytes())
            m = re.search(pt, t, re.S | re.I)
            title = clean(m.group(1)) if m else ""
            m = re.search(ps, t, re.S | re.I)
            source = clean(m.group(1)) if m else ""
            tag = re.match(r"\[(.*?)\]", title) if judge == "bzoj" else None
            if tag:
                source, title = (source + " " + tag.group(1)).strip(), title[tag.end():].strip()
            if judge == "bzoj" and not re.search(r"(?i)neerc|nwerc|seerc|cerc|swerc|icpc|world final", source):
                continue   # BZOJ's other tags are olympiads ("BeiJing2011")
            s2 = source.replace("The 35th ACM/ICPC Asia Regional Fuzhou Site", "Fuzhou 2010")
            years = re.findall(r"(?<!\d)(19[89]\d|20[012]\d)(?!\d)", s2)
            series = [a for pat, ids in ALIAS if re.search(pat, s2, re.I) for a in ids]
            if not title or not norm(title) or not series or not years:
                continue
            row = {"judge": judge, "id": num, "title": title, "source": source}
            want = {f"{a}-{y}" for a in series for y in years[:1 if series[0] in NENA else None]}
            if re.search(OTHER_ROUND, source) and series[0] not in NENA:
                unmatched.append({**row, "why": "a preliminary, online or local contest"})
                continue
            hit = [c for c in titles.get(norm(title), []) if want & set(c[2])]
            if not hit or judge not in ADDRESS:
                unmatched.append({**row, "why": "contest in the catalogue, no such title in its set" if want & set(contests)
                                  else "no such contest in the catalogue"})
                continue
            url = re.sub(r":80(?=/)", "", r["url"])
            assert re.match(ADDRESS[judge], url), url
            links.append({"judge": judge, "id": num, "url": url, "as_of": r["timestamp"], "title": title, "source": source,
                          "set": hit[0][0], "problem": hit[0][1], "contest": sorted(want & set(hit[0][2]))[0]})
    OUT.write_text(json.dumps({
        "_about": "Problems of three dead judges matched to catalogue problems (decision 47): the judge page, read from a Wayback "
                  "snapshot, names the contest and year in its source line, and its title equals a title in that contest's set. "
                  "as_of is the snapshot read. Written by tools/match_closed_judges.py.",
        "pages": pages, "links": links, "named_a_contest_but_not_matched": unmatched}, indent=1, ensure_ascii=False) + "\n")
    print(len(links), "matched", dict(collections.Counter(x["judge"] for x in links)), "|", len(unmatched), "name a contest and are not matched",
          dict(collections.Counter(x["why"] for x in unmatched)))
    print(pages)
    return 0


if __name__ == "__main__":
    sys.exit(main())
