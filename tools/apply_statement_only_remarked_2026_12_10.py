#!/usr/bin/env python3
"""Sets whose statement is in icpc-problem-archive/statement-only with a remark in its README (2026-12-10).

tools/apply_repo_holdings_2026_12_08.py leaves those sets for a person. Each file below was checked: the
PDF holds every problem of the set (the catalogue's problem names found in its text, or its problem headings
counted against the set's count; names that did not match were a ligature, punctuation or the language of
the copy). The remark is about where the copy comes from (an online judge, a GitHub collection, the
Shanghai University mirror, a Word document converted to PDF), not about missing problems, so the set gets
`repo: icpc-problem-archive/statement-only`, `statement: full` and `none` for the rest, as the tool would
have given it. The six sets with a remark about missing pages or problems were settled earlier and are not
in this list. swiss-subregional-2023 had no set: it is made here without a problem list (as
apply_new_sets_from_repos_2026_12_08.py does for statement-only files), with the count read from the PDF.
Idempotent.

    python3 tools/apply_statement_only_remarked_2026_12_10.py
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_statement_only_remarked_2026_12_10.py"
WHY = {
    "judge": "a copy from an online judge (the statements attached to a Codeforces gym)",
    "github": "from a GitHub collection, not from the organisers' site",
    "shu": "a copy kept by Shanghai University's ACM site (acm.shu.edu.cn)",
    "doc": "converted to PDF from the organisers' Word document",
}
SETS = {
    "asia-east-online-1-2023": "judge", "central-russia-2004": "doc", "central-russia-2017": "judge",
    "dhaka-2019": "github", "dhaka-2020": "github", "dhaka-2023": "github", "egypt-2013": "judge",
    "egypt-2016": "judge", "egypt-2018": "judge", "egypt-2021": "github", "egypt-2022": "github",
    "ethiopia-2021": "github", "jiaozuo-2018": "judge", "moscow-2003": "doc", "moscow-2009": "judge",
    "moscow-2019": "judge", "moscow-2020": "judge", "nanjing-2019": "judge", "shanghai-1997": "shu",
    "shenyang-2018": "judge", "south-russia-2008": "judge", "south-russia-2009": "judge",
    "south-russia-2010": "judge", "south-russia-2012": "judge", "south-russia-qualification-2018": "judge",
    "swiss-subregional-2023": "judge", "syria-2018": "judge", "taiwan-1996": "shu", "taiwan-1997": "shu",
    "taiwan-1999": "shu", "taiwan-online-2025": "judge", "urals-2013": "judge", "urals-2014": "judge",
    "west-neerc-2009": "judge", "west-neerc-2010": "judge", "west-neerc-2011": "judge",
    "west-neerc-2012": "judge", "xuzhou-2018": "judge",
}
NEW = {"swiss-subregional-2023": ("swiss-subregional", 11)}
RANK = {None: 0, "none": 0, "partial": 1, "full": 2}


def main() -> int:
    series = load_series()
    for sid, (ser, cnt) in NEW.items():
        f = ROOT / "problemsets" / f"{sid}.yaml"
        if not f.exists():
            f.write_text(dump_set({"id": sid, "count": cnt, "contests": [{"contest": sid}], "provenance": [
                f"set made 2026-12-10: the archive holds the statement as icpc-problem-archive/statement-only/{sid}"
                f" (problems A-K, so count {cnt}); problems not read into the catalogue yet"]}))
        c = next(c for c in series[ser]["contests"] if c["id"] == sid)
        if not c.get("problems"):
            c["problems"] = {"set": sid}
            dump_series(ser, series[ser], TOOL)
    n = 0
    for sid, kind in SETS.items():
        f = ROOT / "problemsets" / f"{sid}.yaml"
        d = yaml.safe_load(f.read_text())
        before = dict(d)
        d["repo"] = "icpc-problem-archive/statement-only"
        if RANK[d.get("statement")] < 2:
            d["statement"] = "full"
            if d.get("counts"):
                d["counts"].pop("statement", None)
                if not d["counts"]:
                    d.pop("counts")
        for k in ("data", "solutions", "package"):
            d.setdefault(k, "none")
        line = (f"statement: full, held as icpc-problem-archive/statement-only/{sid}.pdf, {WHY[kind]}; checked "
                f"2026-12-10 to hold all {d.get('count')} problems (statement-only README remark)")
        if d == before and line in (d.get("provenance") or []):
            continue
        if line not in d.setdefault("provenance", []):
            d["provenance"].append(line)
        f.write_text(dump_set(d))
        n += 1
    print(n, "sets changed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
