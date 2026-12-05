#!/usr/bin/env python3
"""Queue for a rendered capture of Luogu and NowCoder pages (ruling of 2026-12-05: capture what these
judges serve). Their pages are built by scripts: a plain fetch or a Wayback snapshot holds an empty
shell, the data sits in the page as JSON. capture_browser.py --screenshot saves each page as the
browser drew it, with a full-page picture.

  contest pages   every source on luogu.com.cn/contest/ or ac.nowcoder.com/acm/contest/
  problem pages   every judge link on luogu.com.cn/problem/ or nowcoder.com in problemsets/*.yaml
Writes ../archive/topup-replays-2026-12-05.json.
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

HOSTS = ("luogu.com.cn", "nowcoder.com")


def kind(u):
    return "judge-luogu" if "luogu" in u else "judge-nowcoder"


def main() -> int:
    q, seen = [], set()
    for doc in cat.load_series().values():
        for c in doc["contests"]:
            for s in c.get("sources") or []:
                u = s["url"]
                if any(h in u for h in HOSTS) and ("/contest/" in u) and u not in seen:
                    seen.add(u)
                    q.append({"contest": c["id"], "kind": kind(u), "roles": list(s["roles"]), "url": u, "raw_url": u,
                              "pivot": str(c.get("date") or "").replace("-", "")})
    n_contest = len(q)
    for f in sorted((ROOT / "problemsets").glob("*.yaml")):
        d = yaml.safe_load(f.read_text())
        users = [e["contest"] for e in d.get("contests") or []]
        for p in d.get("problems") or []:
            for j in p.get("judges") or []:
                u = j.get("url") or ""
                if any(h in u for h in HOSTS) and u not in seen and users:
                    seen.add(u)
                    who = next((e["contest"] for e in d["contests"]
                                if p["id"] in (e.get("letters") or {}).values()), users[0])
                    q.append({"contest": who, "kind": kind(u), "roles": ["problem"], "url": u, "raw_url": u, "pivot": ""})
    out = ROOT.parent / "archive" / "topup-replays-2026-12-05.json"
    out.write_text(json.dumps({"generated": "2026-12-05", "queue": q}, indent=1, ensure_ascii=False) + "\n")
    print(f"{n_contest} contest pages, {len(q) - n_contest} problem pages -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
