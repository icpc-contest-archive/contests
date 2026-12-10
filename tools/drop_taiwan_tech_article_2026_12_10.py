#!/usr/bin/env python3
"""taiwan-ncpc-2016: the chinatimes.com article of 2 July 2016 is about another contest (2026-12-10).

It reports the first 全國科技大專院校程式設計競賽 (quánguó kējì dàzhuān yuànxiào chéngshì shèjì jìngsài, "national
programming contest of the universities of science and technology"), which the ICPC Asia association authorised
National Formosa University (虎尾科大, Hǔwěi Kēdà) to hold: 30 teams of technical universities, four hours. The NCPC
(全國大專電腦軟體設計競賽, the Ministry of Education's national collegiate contest) is another event. The source leaves
taiwan-ncpc-2016 with a provenance line; the catalogue has no contest for the article (a ruling to add one, if wanted).
Idempotent.  Usage: python3 tools/drop_taiwan_tech_article_2026_12_10.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402

URL = "https://www.chinatimes.com/realtimenews/20160702004318-260405"
LINE = (f"source {URL} removed 2026-12-10: the article reports the first 全國科技大專院校程式設計競賽 (national programming "
        "contest of the universities of science and technology), held by National Formosa University in July 2016, not the NCPC")
S = load_series()
c = next(c for c in S["taiwan-ncpc"]["contests"] if c["id"] == "taiwan-ncpc-2016")
if any(s["url"] == URL for s in c.get("sources") or []):
    c["sources"] = [s for s in c["sources"] if s["url"] != URL]
    if LINE not in (c.get("provenance") or []):
        c.setdefault("provenance", []).append(LINE)
    dump_series("taiwan-ncpc", S["taiwan-ncpc"], "drop_taiwan_tech_article_2026_12_10.py")
    print("removed")
else:
    print("nothing to do")
