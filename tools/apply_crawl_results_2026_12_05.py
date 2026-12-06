#!/usr/bin/env python3
"""Ruling of 2026-12-05: every held result is published.

A results page, report or team list held only as a page inside a website crawl cannot be baked
(crawls are not published, decision 6 of 2026-11-24). This copies each such page out of the crawl
into a capture of its own (same bytes; a manifest like capture_urls'), adds it to the source's
`archived` list, and so lets replay/tools/bake.py publish it. The crawl nearest the source's `as_of`
is used, the contest's own crawl first. Idempotent. Run from the contests repo root; then
regenerate archive/index.json and validate.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from content_check_pack import norm_key  # noqa: E402

TOOL = "apply_crawl_results_2026_12_05.py"
PUBLIC = ("scoreboard", "frozen_scoreboard", "standings", "rankings", "winners", "teams", "report", "editorial")  # editorials: 2026-12-06
ARTIFACT = {"scoreboard": "scoreboard", "frozen_scoreboard": "scoreboard", "standings": "standings",
            "rankings": "standings", "winners": "standings", "teams": "teams", "report": "report", "editorial": "editorial"}
EXT = {"text/html": "html", "application/pdf": "pdf", "text/plain": "txt", "application/vnd.ms-excel": "xls"}


ALSO: set = set()


def ts_of(x):
    return int(str(x or "0").ljust(14, "0")[:14])


def main() -> int:
    write = "--write" in sys.argv
    global ALSO
    if "--also" in sys.argv:   # a JSON list of [contest, url]: sources whose only copy of their own time is in a crawl
        ALSO = {(cid, norm_key(u)) for cid, u in json.loads(Path(sys.argv[sys.argv.index("--also") + 1]).read_text())}
    res = {norm_key(L["url"]): L for L in json.loads((ROOT / "data" / "resources.json").read_text())["locators"].values()}
    pages: dict = {}
    for e in json.loads((ROOT / "data" / "website-index.json").read_text())["sites"]:
        if e.get("empty"):
            continue
        try:
            m = json.loads((ARCH / e["dir"] / "site-manifest.json").read_text())
        except (OSError, ValueError):
            continue
        for u, p in (m.get("pages") or {}).items():
            if p.get("status") == 200 and p.get("file") and (p.get("size") or 0) > 0:
                pages.setdefault(norm_key(u), []).append((e, u, p))
    series = cat.load_series()
    touched, rows, skipped = set(), [], []
    for sid, doc in series.items():
        for c in doc["contests"]:
            for s in c.get("sources") or []:
                roles = [r for r in PUBLIC if r in (s.get("roles") or [])]
                if not roles:
                    continue
                L = res.get(norm_key(s["url"])) or {}
                caps = [x for r in (L.get("resources") or {}).values() for x in r.get("captures") or []]
                # a good capture of the address counts, unless it is another contest's (another time of a
                # page that changed; build_site picks a contest's copy by its season): --also lists those
                if any(not x.get("caveat") for x in caps) and (c["id"], norm_key(s["url"])) not in ALSO:
                    continue
                cands = pages.get(norm_key(s["url"])) or []
                if not cands:
                    continue
                w = ts_of(s.get("as_of"))
                cands.sort(key=lambda t: (t[0]["contest"] != c["id"],
                                          abs(ts_of(t[2].get("wayback_timestamp") or t[0]["fetched"][:10].replace("-", "")) - w) if w else 0))
                e, u, p = cands[0]
                wts = p.get("wayback_timestamp")
                from urllib.parse import urlsplit
                y = int(c["id"].rsplit("-", 1)[1]) if c["id"][-4:].isdigit() else 0
                when = int((wts or e["fetched"][:4])[:4])
                if urlsplit(u).path in ("", "/"):
                    skipped.append((c["id"], s["url"], "a site's front page: which edition it shows depends on the day"))
                    continue
                if s.get("as_of") and abs(when - int(str(s["as_of"])[:4])) > 1:
                    skipped.append((c["id"], s["url"], f"the crawl's copy is from {when}; the source means {str(s['as_of'])[:4]}"))
                    continue
                if y and when < y and not s.get("as_of"):
                    skipped.append((c["id"], s["url"], f"the crawl's copy is from {when}, before the contest"))
                    continue
                body = (ARCH / e["dir"] / "files" / p["file"]).read_bytes()
                ctype = (p.get("ctype") or "text/html").split(";")[0].strip()
                ext = EXT.get(ctype) or (p["file"].rsplit(".", 1)[-1] if "." in p["file"] else "bin")
                art = ARTIFACT[roles[0]]
                key = ("wayback:" + f"https://web.archive.org/web/{wts}id_/{u}") if wts else ("live:" + u + ":" + e["fetched"])
                h8 = hashlib.sha256(key.encode()).hexdigest()[:8]
                day = wts[:8] if wts else e["fetched"][:10].replace("-", "")
                rel = f"{c['id'].rsplit('-', 1)[0]}/{c['id']}/{art}/{day}-{'wayback' if wts else 'live'}-{h8}"
                fname = f"page.{ext}"
                old = ARCH / rel / "manifest.json"
                if old.exists():
                    # this very snapshot is captured already: its file name is the manifest's, and a copy
                    # marked as not the document stays unpublished, whichever folder it came from (2026-12-06)
                    om = json.loads(old.read_text())
                    if om.get("content_caveat"):
                        skipped.append((c["id"], s["url"], "our copy of that snapshot is marked: " + om["content_caveat"][:90]))
                        continue
                    fname = om.get("content_file") or fname
                rows.append((c["id"], s["url"], roles, e["dir"], rel))
                if not write:
                    continue
                dest = ARCH / rel
                if not (dest / "manifest.json").exists():
                    dest.mkdir(parents=True, exist_ok=True)
                    (dest / fname).write_bytes(body)
                    (dest / "manifest.json").write_text(json.dumps({
                        "schema_version": 1, "contest": c["id"], "artifact": art, "url": u,
                        "fetch_url": f"https://web.archive.org/web/{wts}id_/{u}" if wts else u,
                        "final_url": f"https://web.archive.org/web/{wts}id_/{u}" if wts else u,
                        "source": "wayback" if wts else "live", "fetched": e["fetched"], "http_status": 200,
                        "content_file": fname, "content_type": ctype, "size": len(body),
                        "sha256": hashlib.sha256(body).hexdigest(), "tool": TOOL, "content_caveat": None,
                        "wayback_url": p.get("wayback_url"), "wayback_timestamp": wts,
                        "copied_from": f"{e['dir']}/files/{p['file']}", "assets": []}, indent=1, ensure_ascii=False) + "\n")
                cat.add_archived(s, f"{rel}/{fname}")
                if not s.get("as_of") and wts:
                    s["as_of"] = wts
                touched.add(sid)
    for r in rows:
        print(*r, sep=" | ")
    for r in skipped:
        print("left alone:", *r, sep=" | ")
    print(len(rows), "result pages held only inside a crawl", "(written)" if write else "(dry run)", "; left alone:", len(skipped))
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], TOOL)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
