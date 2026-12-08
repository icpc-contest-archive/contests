#!/usr/bin/env python3
"""socal-2025: the official problem set, fetched by hand.

https://socalcontest.org/history/2025/SCICPC-ProblemSet-2025-2026.pdf was called dead because the server
presents a self-signed certificate, which the capture tools refuse; the Wayback Machine has no snapshot.
The server does serve the file. Fredrik fetched it on 2026-12-08 past the certificate warning and saved it
as ../SCICPC-ProblemSet-2025-2026.pdf. It is the document (cover: "The 2025 ICPC North America Southern
California Regional Contest, Official Problem Set", 30 pages; read 2026-12-08).

Files it in the archive as a live copy (manifest and index.json entry, tool named as below) and marks the
source live. Idempotent; the file in the project root is moved, not copied.

Usage: python3 tools/file_socal_2025_problem_set_2026_12_08.py
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "file_socal_2025_problem_set_2026_12_08.py"
URL = "https://socalcontest.org/history/2025/SCICPC-ProblemSet-2025-2026.pdf"
NAME = "SCICPC-ProblemSet-2025-2026.pdf"
FETCHED = "2026-12-08T13:03:00+00:00"
HOW = ("fetched by hand on 2026-12-08: the server presents a self-signed certificate, which the capture tools "
       "refuse; the certificate check was skipped for this one fetch")


def main() -> int:
    h8 = hashlib.sha256(("live:" + URL).encode()).hexdigest()[:8]
    rel = f"socal/socal-2025/problemset/20261208-live-{h8}"
    dest = ARCH / rel
    src = ROOT.parent / NAME
    if not (dest / NAME).exists():
        if not src.exists():
            raise SystemExit(f"{src} is not there")
        body = src.read_bytes()
        if body[:5] != b"%PDF-":
            raise SystemExit("not a PDF")
        dest.mkdir(parents=True, exist_ok=True)
        (dest / NAME).write_bytes(body)
        src.unlink()
    body = (dest / NAME).read_bytes()
    sha = hashlib.sha256(body).hexdigest()
    man = {"schema_version": 1, "contest": "socal-2025", "artifact": "problemset", "url": URL, "fetch_url": URL,
           "final_url": URL, "source": "live", "fetched": FETCHED, "http_status": 200, "content_file": NAME,
           "content_type": "application/pdf", "size": len(body), "sha256": sha,
           "tool": f"manual fetch ({TOOL})", "content_caveat": None, "note": HOW}
    (dest / "manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    ip = ARCH / "index.json"
    idx = json.loads(ip.read_text())
    path = f"{rel}/{NAME}"
    if not any(c["path"] == path for c in idx["captures"]):
        idx["captures"].append({"contest": "socal-2025", "artifact": "problemset", "path": path, "url": URL,
                                "final_url": URL, "source": "live", "fetched": FETCHED, "sha256": sha,
                                "size": len(body), "content_type": "application/pdf"})
        ip.write_text(json.dumps(idx, indent=1, ensure_ascii=False))
        print("index.json: capture added")
    series = cat.load_series()
    doc = series["socal"]
    for c in doc["contests"]:
        if c["id"] != "socal-2025":
            continue
        for s in c.get("sources") or []:
            if s["url"] == URL and (s.get("url_state") != "live" or "self-signed" not in (s.get("note") or "")):
                s["url_state"], s["url_checked"] = "live", "2026-12-08"
                s["contains"] = ["statement"]
                s["note"] = ("Official 2025/2026 Southern California Regional problem set. The server presents a self-signed "
                             "certificate, so a browser warns and our link check cannot reach it; the held copy was " + HOW.split(":")[0] + ".")
                cat.dump_series("socal", doc, TOOL)
                print("socal-2025: source marked live")
    print(f"held at archive/{path} ({len(body)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
