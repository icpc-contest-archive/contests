#!/usr/bin/env python3
"""Pin the Luogu and NowCoder contest pages to their rendered copies of 2026-12-05 (Luogu: the view of its
problem-list tab, #problems) (capture_browser.py
--screenshot: the page as the browser drew it, with a full-page picture). Idempotent."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from resources import norm_key  # noqa: E402


def main() -> int:
    caps = {}
    for c in json.loads((ROOT.parent / "archive" / "index.json").read_text())["captures"]:
        u = c.get("url") or ""
        if ("luogu.com.cn/contest/" in u or "nowcoder.com/acm/contest/" in u) \
                and str(c.get("fetched", "")).startswith("2026-12-05"):
            k = norm_key(u)
            old = caps.get(k)
            # Luogu: the problem list is a tab (#problems); its view is the copy the source means
            if old is None or ("#problems" in u and "#problems" not in old["url"]) or \
                    (("#problems" in u) == ("#problems" in old["url"]) and c["fetched"] > old["fetched"]):
                caps[k] = c
    series = cat.load_series()
    touched, n = set(), 0
    for sid, doc in series.items():
        for c in doc["contests"]:
            for s in c.get("sources") or []:
                cap = caps.get(norm_key(s["url"]))
                if not cap:
                    continue
                ts = "".join(ch for ch in cap["fetched"][:19] if ch.isdigit())
                today = [p for p in s.get("archived") or [] if "/20261205-" in p and p != cap["path"]]
                if s.get("as_of") != ts or cap["path"] not in (s.get("archived") or []) or today:
                    s["as_of"] = ts
                    s["archived"] = [p for p in s.get("archived") or [] if p not in today]   # one copy of the day: the one meant
                    cat.add_archived(s, cap["path"])
                    touched.add(sid)
                    n += 1
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], "apply_rendered_pins_2026_12_05.py")
    print(n, "sources pinned to their rendered copy;", len(caps), "rendered contest pages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
