#!/usr/bin/env python3
"""socal-2025 (Fredrik, 2026-12-08): its problems are listed, and the 2024 problem set leaves its folder.

1. Problems. The official problem set of the 2025 contest is held (file_socal_2025_problem_set_2026_12_08.py).
   Its thirteen problems, numbered 1 to 13 as the statement numbers them, become the set socal-2025, with
   the statement's titles (read 2026-12-08 from the held file).
2. Two copies of the 2024 problem set (SCICPC-2024-2025-ProblemSet.pdf, the address without "www") were
   filed under socal-2025 when that file was thought to be the 2025 set. They are copies of socal-2024's
   document, byte for byte the ones held there: they move to ../archive/socal/socal-2024/problemset/
   (folder moved, manifest and index.json say socal-2024).
Idempotent. Run build_resources.py afterwards.

Usage: python3 tools/apply_socal_2025_2026_12_08.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from mine_judge_links import dump_set, pid  # noqa: E402

TOOL = "apply_socal_2025_2026_12_08.py"
SID = "socal-2025"
HELD = "socal/socal-2025/problemset/20261208-live-253e727e/SCICPC-ProblemSet-2025-2026.pdf"
TITLES = ["GPA Computation", "Rubik’s Cube", "Snakes and Ladders", "Alumni Connections", "Pair Linked Mokepon",
          "Fractal Painting", "Child’s Play", "Pair Sums", "Penniless in America", "San Francisco Distances",
          "Farthest City", "TV Remotes", "Two-For-One Crosswords"]
MOVE = ["20241205-wayback-3850d1c2", "20261101-live-49ec7a62"]


def main() -> int:
    # 1 ------------------------------------------------------------------------------------------
    f = ROOT / "problemsets" / f"{SID}.yaml"
    if not f.exists():
        probs, letters = [], {}
        for n, name in enumerate(TITLES, 1):
            p = {"id": pid(None, SID, str(n), name), "name": name}
            probs.append(p)
            letters[str(n)] = p["id"]
        assert len({p["id"] for p in probs}) == len(probs)
        doc = {"id": SID, "count": len(probs), "contests": [{"contest": SID, "letters": letters}], "problems": probs,
               "provenance": [f"problem names read from the published statement "
                              f"https://socalcontest.org/history/2025/SCICPC-ProblemSet-2025-2026.pdf (capture {HELD}) "
                              f"({TOOL}, 2026-12-08)"]}
        f.write_text(dump_set(doc))
        print(f"{SID}: {len(probs)} problems listed")
    series = cat.load_series()
    doc = series["socal"]
    for c in doc["contests"]:
        if c["id"] == SID and (c.get("problems") or {}).get("set") != SID:
            c["problems"] = {"set": SID}
            cat.dump_series("socal", doc, TOOL)
            print(f"{SID}: uses the set {SID}")
    # 2 ------------------------------------------------------------------------------------------
    ip = ARCH / "index.json"
    idx = json.loads(ip.read_text())
    moved = 0
    for d in MOVE:
        old, new = ARCH / "socal/socal-2025/problemset" / d, ARCH / "socal/socal-2024/problemset" / d
        if old.exists() and not new.exists():
            old.rename(new)
        if new.exists():
            mf = new / "manifest.json"
            m = json.loads(mf.read_text())
            if m.get("contest") != "socal-2024":
                m["contest"] = "socal-2024"
                m["moved_from"] = f"socal/socal-2025/problemset/{d} (2026-12-08: the 2024 problem set, filed under 2025)"
                mf.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
        for cap in idx["captures"]:
            if cap["path"].startswith(f"socal/socal-2025/problemset/{d}/"):
                cap["path"] = cap["path"].replace("socal/socal-2025/", "socal/socal-2024/", 1)
                cap["contest"] = "socal-2024"
                moved += 1
    if moved:
        ip.write_text(json.dumps(idx, indent=1, ensure_ascii=False))
        print(f"{moved} copies of the 2024 problem set moved to socal-2024")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
