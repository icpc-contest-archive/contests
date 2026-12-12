#!/usr/bin/env python3
"""Note on both candidates that RIT_1998.pdf's contest is a best guess (ruling 2026-12-12: say it where the file is
filed and where it could belong). Run once from the contests repo root."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
NOTE_1997 = ("  provenance:\n"
             "  - 'this final''s problem set could be RIT_1998.pdf (\"RIT Contest Questions 1998\"), filed on nena-west-1998 as a best\n"
             "    guess. RIT''s author named the 1998 final''s set \"RIT Contest Questions 1999\", by the season, and by that naming\n"
             "    RIT_1998.pdf would be a set of this season; its sample dates (May 1998) favour the 1998 preliminary (2026-12-12)'\n")
NOTE_SET = ("- 'which contest this is, is a best guess. By the naming of RIT_1999.pdf (\"RIT Contest Questions 1999\" for the 1998\n"
            "  final, by the season) the file could be a set of the fall 1997 season, possibly the 1997 final (nena-1997); named by\n"
            "  calendar year, as RIT''s files from 2000 on are, it is this preliminary''s. The sample dates (May 1998) favour 1998\n"
            "  (2026-12-12)'\n")
p = ROOT / "series" / "nena.yaml"
t = p.read_text()
a = t.index("- id: nena-1997\n"); b = t.index("\n- id: nena-1998\n", a) + 1
blk = t[a:b]
assert "provenance:" not in blk
p.write_text(t[:a] + blk + NOTE_1997 + t[b:])
p = ROOT / "problemsets" / "nena-west-1998.yaml"
t = p.read_text()
assert t.endswith("\n") and "best guess" not in t
anchor = "  nena-1998 and is held as icpc-problem-archive/statement-only/nena-west-1998 (2026-12-12)\n"
assert anchor in t
p.write_text(t.replace(anchor, anchor + NOTE_SET, 1))
print("notes added to nena-1997 and problem set nena-west-1998")
