#!/usr/bin/env python3
"""The capture run of 2026-12-30: verdicts corrected after comparing the copies, and full snapshot times (run after tools/apply_url_states.py).

- ime-usp-1998 (m-senior, m-junior) and ime-usp-1999 (m-stand): "replaced" because www.ime.usp.br now forwards to
  users.ime.usp.br; the page there is the one of the Wayback copies (m-senior differs only in a later edit).
- bapc-prelims-2009 scoreboard.png: "changed" because a picture never names its year; it is the DKP 2009 board.
- ime-usp-1998's home page is maratona.html; the folder address itself answers 403.
- sources with only a year or month in `as_of` get the time of the snapshot that was captured.
A second run changes nothing.
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402

IME = "http://www.ime.usp.br/~cef/"
LIVE = {IME + "IImaratona/m-senior.html", IME + "IImaratona/m-junior.html", IME + "IIImaratona/m-stand.html",
        "https://chipcie.wisv.ch/archive/2009/dkp/scoreboard.png"}
rep = json.loads((ROOT.parent / "archive" / "reports" / "url-states-2026-12-30.json").read_text())
snap = {(r["contest"], r["catalogue_url"]): r["wayback_timestamp"] for r in rep if r.get("wayback_timestamp")}


def fix(cid: str, s: dict) -> int:
    n = 0
    if (cid, s["url"]) in {(r["contest"], r["catalogue_url"]) for r in rep}:
        ts, a = snap.get((cid, s["url"])), str(s.get("as_of") or "")
        if s["url"] in LIVE and s.get("url_state") in ("replaced", "changed"):
            s["url_state"] = "live"
            n += 1
        if ts and a and len(a) < 14 and a != ts:
            s["as_of"] = ts
            n += 1
    if cid == "ime-usp-1998" and s["url"] == IME + "IImaratona/":
        s["url"] += "maratona.html"
        for k in ("url_state", "url_checked"):
            s.pop(k, None)
        n += 1
    return n


total = 0
for sid, doc in load_series().items():
    n = sum(fix(c["id"], s) for c in doc["contests"] for s in c.get("sources") or [])
    if n:
        dump_series(sid, doc, Path(__file__).name)
        total += n
reg = ROOT / "registry" / "non-mainline.yaml"
raw = reg.read_text()
for c in yaml.safe_load(raw)["non_mainline_contests"]:
    for s in c.get("sources") or []:
        old = dict(s)
        n = fix(c["id"], s)
        if not n:
            continue
        i = raw.index(f"  - url: {old['url']}\n", raw.index(f"\n- id: {c['id']}\n"))
        j = min(x for x in (raw.find("\n  - url: ", i + 5), raw.find("\n- id: ", i + 5), len(raw)) if x > 0)
        b = raw[i:j]
        for k in ("url", "url_state", "as_of", "url_checked"):
            if k in old and old.get(k) != s.get(k):
                q = "'" if k in ("as_of", "url_checked") else ""
                line = f"{k}: {q}{old[k]}{q}\n" if k != "url" else f"url: {old[k]}\n"
                assert (b + "\n").count(line) == 1, (c["id"], k)
                b = (b + "\n").replace("    " + line if k not in s else line, "" if k not in s else f"{k}: {q}{s[k]}{q}\n")[:-1]
        raw = raw[:i] + b + raw[j:]
        total += n
yaml.safe_load(raw)
reg.write_text(raw)
print(total, "corrections")
