#!/usr/bin/env python3
"""Third batch of Usenet sources: the sweep of 77 more newsgroups (university and department groups,
_hunt/usenet-mine-2026-12-08). Same rules and steps as tools/add_usenet_messages_2026_12_08.py.

  python3 tools/add_usenet_messages_2026_12_08c.py [--archived]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import add_usenet_messages_2026_12_08 as a  # noqa: E402

a.M.clear()
a.M.update({
    "<911222439.7332@news.Colorado.EDU>": ("cu.cs.grads", "acm programming contest -- we won, 16 Nov 1998"),
    "<848642650.17724@news.Colorado.EDU>": ("cu.cs.grads", "acm regional programming contest, 21 Nov 1996"),
})
a.S[:] = [
    ("rmc-1998", "<911222439.7332@news.Colorado.EDU>", "report", None, None),
    ("rmc-1996", "<848642650.17724@news.Colorado.EDU>", "report", None, None),
]
if __name__ == "__main__":
    raise SystemExit(a.main())
