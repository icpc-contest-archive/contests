#!/usr/bin/env python3
"""The Centroamérica rules for 2026/27 (Reglamento2026.pdf), captured live on 2026-12-10, become the held copy of
the `report` source of gran-premio-centroamerica-2026 and central-america-2026. Idempotent.

    python3 tools/apply_reglamento_copies_2026_12_10.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402

URL = "http://icpccentroamerica.org/wp-content/uploads/2026/04/Reglamento2026.pdf"
COPY = "{s}/{c}/report/20261210-live-c16f92ae/Reglamento2026.pdf"
series = load_series()
for s, c in (("gran-premio-centroamerica", "gran-premio-centroamerica-2026"), ("central-america", "central-america-2026")):
    entry = next(x for x in series[s]["contests"] if x["id"] == c)
    src = next(x for x in entry["sources"] if x["url"] == URL)
    path = COPY.format(s=s, c=c)
    if path in (src.get("archived") or []):
        continue
    src["archived"] = [path] + list(src.get("archived") or [])
    src["note"] = src["note"].replace("; read 2026-12-09, no copy held yet", "; read 2026-12-09, captured live 2026-12-10")
    dump_series(s, series[s], "apply_reglamento_copies_2026_12_10.py")
    print(c, path)
