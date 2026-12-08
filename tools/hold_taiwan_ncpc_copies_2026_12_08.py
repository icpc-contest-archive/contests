#!/usr/bin/env python3
"""The six statement files the Taiwan NCPC problem bank lists under 2006 and 2007 (file/95/95A-C.pdf,
file/96/96A-C.pdf) are the 2005 documents (the contests' provenance says so since 2026-11-25) and were
taken off those contests then; their copies stayed in the contests' folders. They move to
../archive/_uncited/ like the other copies that no contest cites (ruling 2026-12-08). Idempotent."""
import json
from pathlib import Path

ARCH = Path(__file__).resolve().parent.parent.parent / "archive"
ip, hp = ARCH / "index.json", ARCH / "_uncited" / "index.json"
idx, hdoc = json.loads(ip.read_text()), json.loads(hp.read_text())
n = 0
for c in list(idx["captures"]):
    if c["contest"] in ("taiwan-ncpc-2006", "taiwan-ncpc-2007") and "/file/9" in (c.get("url") or "") and c["url"].endswith(".pdf"):
        parts = Path(c["path"]).parts
        old, new = ARCH.joinpath(*parts[:4]), ARCH / "_uncited" / Path(*parts[:4])
        if old.exists() and not new.exists():
            new.parent.mkdir(parents=True, exist_ok=True)
            old.rename(new)
        idx["captures"].remove(c)
        hdoc["copies"].append({"was": c["path"], "now": "_uncited/" + c["path"], "filed_under": c["contest"], "url": c["url"],
                               "source": c.get("source"), "wayback_timestamp": c.get("wayback_timestamp"),
                               "fetched": c.get("fetched"), "sha256": c["sha256"], "size": c.get("size"),
                               "why": "the 2005 document at an address of this year's row in the organisers' problem bank; "
                                      "taiwan-ncpc-2005 holds it (moved here 2026-12-08)"})
        n += 1
ip.write_text(json.dumps(idx, indent=1, ensure_ascii=False))
hp.write_text(json.dumps(hdoc, indent=1, ensure_ascii=False) + "\n")
print(n, "copies moved to _uncited/")
