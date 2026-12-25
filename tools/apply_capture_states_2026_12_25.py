#!/usr/bin/env python3
"""Five verdicts of the capture run of 2026-12-25 corrected after reading the copies (run after tools/apply_url_states.py).

- ime-usp-2004, -2005, -2006: "replaced" because www.ime.usp.br now forwards to users.ime.usp.br; the live copy and the
  Wayback copy of the time are the same bytes.
- ime-usp-2003 and brazil-2020 (BrasilScore.html): "changed" because the page never names its year; it is the contest's
  board (teams and problems read), the same bytes as the copy fetched for the problem repo.
A second run changes nothing.
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402

LIVE = {
    "ime-usp-2003": "https://users.ime.usp.br/~cef/VIImaratona/result/resultado.html",
    "ime-usp-2004": "http://www.ime.usp.br/~cef/VIIImaratona/result/score.html",
    "ime-usp-2005": "https://www.ime.usp.br/~cef/IXmaratona/result/score.html",
    "ime-usp-2006": "https://www.ime.usp.br/~cef/Xmaratona/results/report/score.php.html",
}
reg = ROOT / "registry" / "non-mainline.yaml"
t, n = reg.read_text(), 0
for cid, url in LIVE.items():
    i = t.index(f"  - url: {url}\n", t.index(f"\n- id: {cid}\n"))
    j = t.index("    url_state: ", i)
    k = t.index("\n", j)
    assert "\n  - url:" not in t[i + 1:j] and t[j:k].split()[-1] in ("replaced", "changed", "live"), cid
    if not t[j:k].endswith("live"):
        t, n = t[:j] + "    url_state: live" + t[k:], n + 1
yaml.safe_load(t)
reg.write_text(t)
sid = "brazil"
doc = load_series()[sid]
s = next(s for c in doc["contests"] if c["id"] == "brazil-2020" for s in c["sources"] if s["url"].endswith("/reportsbr/BrasilScore.html"))
if s["url_state"] != "live":
    s["url_state"], n = "live", n + 1
    dump_series(sid, doc, Path(__file__).name)
print(n, "states corrected")
