#!/usr/bin/env python3
"""Documents of the SEERC year sites that the catalogue did not cite (site crawl of 2026-12-08, read 2026-12-09).

Per year site (seerc.icpc.global/YYYY/), added as sources of seerc-YYYY, each read in the held crawl:
  report     the regional director's report page (report*.htm) 1995-2016, 2018, 2019, 2021-2023; for 2017 the
             PDF the page links (report.htm there is only the link); 2020 says "To be announced" and is left
  problemset the problems page where it was not cited (1995, 1996, 1998, 2016-2021, 2023, 2024) and the
             statement PDFs of 2019, 2020, 2021 and 2023
  editorial  2019 seerc-2019-editorial.pdf
  problem    the per-problem statements of 1995 (a-f), 1996 (a-g) and 1998 (a-g), by letter
  scoreboard 2000: the PC^2 grids sumtime.html (times) and sumatt.html (attempts); teams appear by number only
The sets seerc-1995 and seerc-1996 get their letters from those problem pages (the titles agree, in order).
Idempotent. Run build_resources.py afterwards.
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from mine_judge_links import dump_set  # noqa: E402
from resources import norm_key  # noqa: E402

TOOL = "add_seerc_site_documents_2026_12_09.py"
B = "https://seerc.icpc.global"
NOTE = "found in the crawl of the year's site (2026-12-08)"
ADD: dict[int, list[dict]] = {}


def add(y, path, roles, **kw):
    ADD.setdefault(y, []).append({"url": f"{B}/{y}/{path}", "roles": roles, **kw})


for y in range(1995, 2024):
    if y == 2017:
        add(y, "report_files/final_report_2017.pdf", ["report"])
    elif y != 2020:
        add(y, f"report{y % 100}.htm" if y < 2000 else "report.htm", ["report"])
for y, name in ((1995, "probl95.htm"), (1996, "probl96.htm"), (1998, "probl98.htm"), (2016, "problems.htm"),
                (2017, "problems.htm"), (2018, "problems.htm"), (2019, "problems.htm"), (2020, "problems.htm"),
                (2021, "problems.htm"), (2023, "problems.htm"), (2024, "problems.htm")):
    add(y, name, ["problemset"], contains=["statement"])
for y, name in ((2019, "prob/probleme2019acm.pdf"), (2020, "prob/problems2020-2021.pdf"),
                (2021, "prob/problems-2021-2022.pdf"), (2023, "SEERC%202023.pdf")):
    add(y, name, ["problemset"], contains=["statement"])
add(2019, "prob/seerc-2019-editorial.pdf", ["editorial"])
for y, letters, pat in ((1995, "abcdef", "probl95{}.htm"), (1996, "abcdefg", "probl96{}.htm"), (1998, "abcdefg", "probleme/{}.pdf")):
    for l in letters:
        add(y, pat.format(l), ["problem"], problem=l.upper(), contains=["statement"])
for name, what in (("sumtime.html", "times"), ("sumatt.html", "attempts")):
    add(2000, name, ["scoreboard"], note=f"PC^2 grid of {what} per team and problem; teams appear by number only. " + NOTE)


def main() -> int:
    series = cat.load_series()
    doc = series["seerc"]
    n = 0
    for c in doc["contests"]:
        y = int(c["id"][-4:])
        have = {norm_key(s["url"]) for s in c.get("sources") or []}
        for s in ADD.get(y, []):
            if norm_key(s["url"]) in have:
                continue
            s = dict(s)
            s.setdefault("note", NOTE)
            s["url_state"], s["url_checked"] = "live", "2026-12-08"
            c.setdefault("sources", []).append(s)
            n += 1
        cat.sort_sources(c)
    if n:
        cat.dump_series("seerc", doc, TOOL)
    for sid in ("seerc-1995", "seerc-1996"):
        f = ROOT / "problemsets" / f"{sid}.yaml"
        s = yaml.safe_load(f.read_text())
        if s.get("letters") == "unknown":
            del s["letters"]
            e = next(e for e in s["contests"] if e["contest"] == sid)
            e["letters"] = {"ABCDEFG"[i]: p["id"] for i, p in enumerate(s["problems"])}
            s.setdefault("provenance", []).append(
                f"letters read off the organisers' per-problem pages {B}/{sid[-4:]}/probl{sid[-2:]}a.htm … (site crawl of 2026-12-08)")
            f.write_text(dump_set(s))
            print(sid, "letters set")
    print(n, "sources added")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
