#!/usr/bin/env python3
"""Fredrik 2026-12-14 ("Agreed"): the Delft archive (ch.twi.tudelft.nl, chipcie.ch.tudelft.nl, chipcie.wisv.ch)
is the organisers' copy only for the NWERC editions Delft ran; for the others it is a mirror. Sources already
cited from it stay (mirrors are kept beside organisers' copies, ruling of 2026-12-10); this corrects the notes of
the census plans that called them "published on the contest's site". Idempotent.
Usage: python3 tools/delft_archive_mirror_notes_2026_12_14.py"""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "delft_archive_mirror_notes_2026_12_14.py"
OLD = "published on the contest's site"
NEW = "a copy in the Delft archive (CHipCie), a mirror for this edition, which Delft did not run (ruling of 2026-12-14)"


def main() -> int:
    series = cat.load_series()
    touched, n = set(), 0
    for sid in ("erc", "werc", "nwerc"):
        for c in series.get(sid, {"contests": []})["contests"]:
            if "Delft" in str(c.get("location")):
                continue
            for s in cat.sources(c):
                if re.search(r"chipcie|tudelft", s["url"]) and OLD in (s.get("note") or ""):
                    s["note"] = s["note"].replace(OLD, NEW); n += 1; touched.add(sid)
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], tool=TOOL)
    print(f"{n} notes corrected")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
