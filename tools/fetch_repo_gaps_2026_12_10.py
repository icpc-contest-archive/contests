#!/usr/bin/env python3
"""Fetch the files the problem repos lack (data/repo-gap-fetch-2026-12-10.json) into
../fetched-2026-12-10/<repo>/<file name>, for sorting into the repos afterwards. Run on Fredrik's Mac.

Each file: the live address first, resuming a cut transfer with Range requests while it makes progress
(neerc.ifmo.ru and sp.urfu.ru close connections after a few kB); else the latest 200 snapshot in the Wayback
Machine (`id_` address, so the original bytes). An HTML answer for a non-HTML file counts as a failure. A file
already fetched is skipped. Writes ../fetched-2026-12-10/fetched.json (address, where it came from, size, sha256).
Usage: cd ~/Claude/icpc-contests && python3 contests/tools/fetch_repo_gaps_2026_12_10.py"""
import hashlib, json, sys, time, urllib.parse, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT.parent / "fetched-2026-12-10"
UA = {"User-Agent": "icpc-contest-archive fetch (decision 56)"}


def get(url, start=0, timeout=60):
    h = dict(UA)
    if start:
        h["Range"] = f"bytes={start}-"
    r = urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout)
    return r.status, r.headers, r


def live(url, dest):
    part = dest.with_suffix(dest.suffix + ".part")
    have = part.stat().st_size if part.exists() else 0
    total, stall = None, 0
    while stall < 5:
        try:
            st, hd, r = get(url, have)
            if have and st != 206:
                have = 0; part.unlink(missing_ok=True)
            if total is None:
                cr = hd.get("Content-Range")
                total = int(cr.rsplit("/", 1)[1]) if cr and "/" in cr else (int(hd.get("Content-Length") or 0) + have or None)
            if "html" in (hd.get("Content-Type") or "") and not url.endswith((".html", ".htm")):
                return None
            with open(part, "ab") as f:
                while True:
                    try:
                        b = r.read(65536)
                    except Exception:
                        break
                    if not b:
                        break
                    f.write(b)
            now = part.stat().st_size
            stall = 0 if now > have else stall + 1
            have = now
            if total and have >= total:
                break
            if not total:
                break
        except urllib.error.HTTPError as e:
            if e.code in (403, 404, 410):
                return None
            stall += 1; time.sleep(3)
        except Exception:
            stall += 1; time.sleep(3)
    if have and (not total or have >= total):
        part.rename(dest)
        return "live"
    return None


def wayback(url, dest):
    q = ("https://web.archive.org/cdx/search/cdx?url=" + urllib.parse.quote(url, safe="")
         + "&output=json&filter=statuscode:200&fl=timestamp&limit=-1")
    try:
        rows = json.loads(urllib.request.urlopen(urllib.request.Request(q, headers=UA), timeout=90).read() or b"[]")
    except Exception as e:
        print("   cdx failed:", e); return None
    if len(rows) < 2:
        return None
    ts = rows[-1][0]
    try:
        r = urllib.request.urlopen(urllib.request.Request(f"https://web.archive.org/web/{ts}id_/{url}", headers=UA), timeout=180)
        b = r.read()
    except Exception as e:
        print("   wayback fetch failed:", e); return None
    if "html" in (r.headers.get("Content-Type") or "") and not url.endswith((".html", ".htm")):
        return None
    dest.write_bytes(b)
    return "wayback " + ts


def main():
    items = json.loads((ROOT / "data" / "repo-gap-fetch-2026-12-10.json").read_text())["items"]
    log_p = OUT / "fetched.json"
    log = json.loads(log_p.read_text()) if log_p.exists() else {}
    for it in items:
        url = it["url"]
        dest = OUT / it["repo"] / urllib.parse.unquote(url.rsplit("/", 1)[1])
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() and url in log:
            continue
        how = live(url, dest) or wayback(url, dest)
        if how:
            b = dest.read_bytes()
            log[url] = {"repo": it["repo"], "file": str(dest.relative_to(OUT)), "from": how, "size": len(b),
                        "sha256": hashlib.sha256(b).hexdigest(), "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            print(f"ok   {how:22} {it['repo']:20} {url}")
        else:
            print(f"FAIL {'':22} {it['repo']:20} {url}")
        log_p.write_text(json.dumps(log, indent=1))
    print(len(log), "of", len(items), "fetched ->", log_p)


if __name__ == "__main__":
    sys.exit(main())
