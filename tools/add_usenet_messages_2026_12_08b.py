#!/usr/bin/env python3
"""Second batch of Usenet sources from the newsgroup mine (the messages of the first pass that had
not been read one by one). Same rules and steps as tools/add_usenet_messages_2026_12_08.py.

  python3 tools/add_usenet_messages_2026_12_08b.py [--archived]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import add_usenet_messages_2026_12_08 as a  # noqa: E402

F92 = "<92339.195355IO11412@MAINE.MAINE.EDU>"
a.M.clear()
a.M.update({
    F92: ("comp.org.acm", "ACM programming contest, 4 Dec 1992"),
    "<domjan-3107951102080001@cs-mac5.inf.ethz.ch>": ("comp.org.acm", "ACM Programming Contest (call for participation, Southwestern Europe), 31 Jul 1995"),
    "<domjan-1208961711000001@cs-mac5.inf.ethz.ch>": ("comp.org.acm", "ACM Programming Contest -- Call for Participation (Southwestern Europe), 12 Aug 1996"),
    "<DFMG31.8vJ.0.-s@cs.vu.nl>": ("comp.programming.contests", "Programming Contest (call for participation, Northwestern Europe), 28 Sep 1995"),
    "<3a7man$h9i@wega.rz.uni-ulm.de>": ("comp.org.acm", "SWERC programming contest... the baddies., 14 Nov 1994"),
    "<1993Oct3.172400.4413@oswego.Oswego.EDU>": ("comp.org.acm", "ACM Programming Contest (Oswego preliminary round), 3 Oct 1993"),
})
a.S[:] = [
    # the regionals of 1992: the teams known to advance, three weeks before the official list
    ("pacnw-1992", F92, "teams", a.ADV + ", marked unconfirmed by the author", None),
    ("nena-1992", F92, "teams", a.ADV, None), ("ecna-1992", F92, "teams", a.ADV, None),
    ("werc-1992", F92, "teams", a.ADV, None), ("mausa-1992", F92, "teams", a.ADV, None),
    ("swerc-1995", "<domjan-3107951102080001@cs-mac5.inf.ethz.ch>", "report", None, None),
    ("swerc-1996", "<domjan-1208961711000001@cs-mac5.inf.ethz.ch>", "report", None, None),
    ("nwerc-1995", "<DFMG31.8vJ.0.-s@cs.vu.nl>", "report", None, None),
    ("swerc-1994", "<3a7man$h9i@wega.rz.uni-ulm.de>", "report", None, None),
    ("nena-1993", "<1993Oct3.172400.4413@oswego.Oswego.EDU>", "report", "a preliminary round, at Oswego", None),
]
if __name__ == "__main__":
    raise SystemExit(a.main())
