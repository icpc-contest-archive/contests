#!/usr/bin/env python3
"""Fetch the files the problem repos lack (data/repo-gap-fetch-2026-12-10.json) into
../fetched-2026-12-10/<repo>/<file name>, for sorting into the repos afterwards. Run on Fredrik's Mac.

Each file: the live address first, resuming a cut transfer with Range requests while it makes progress
(neerc.ifmo.ru and sp.urfu.ru close connections after a few kB); else the latest 200 snapshot in the Wayback
Machine (`id_` address, so the original bytes). An HTML answer for a non-HTML file counts as a failure. A file
already fetched is skipped. Writes ../fetched-2026-12-10/fetched.json (address, where it came from, size, sha256).
A host that cannot be reached (no answer, unknown name) is tried once, and not again for its other files. The Wayback Machine is asked
once per folder (a prefix query, cached for the run) rather than once per file, with a pause between its requests
and a wait-and-retry when it answers 503 or 429 (rate limit).
Usage: cd ~/Claude/icpc-contests && python3 contests/tools/fetch_repo_gaps_2026_12_10.py"""
import hashlib, json, re, sys, time, urllib.error, urllib.parse, urllib.request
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


DEAD = set()  # hosts that never answered in this run


def live(url, dest):
    host = urllib.parse.urlsplit(url).netloc
    if host in DEAD:
        return None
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
        except Exception as e:
            if not have:  # never answered: the host is gone or unreachable, so no resuming to do
                print("   live failed:", str(e)[:100], "- not trying", host, "again"); DEAD.add(host); return None
            stall += 1; time.sleep(3)
    if have and (not total or have >= total):
        part.rename(dest)
        return "live"
    return None


CDX = {}  # folder -> {address without scheme: latest timestamp of a 200 capture}
LAST = [0.0]


def wb_open(u, timeout):
    """One Wayback request: at least 3 s after the previous one, waiting and retrying on 503/429."""
    for wait in (30, 60, 120, 240, None):
        time.sleep(max(0, LAST[0] + 3 - time.time()))
        LAST[0] = time.time()
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=timeout)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or wait is None:
                raise
            print(f"   wayback answered {e.code}; waiting {wait} s"); time.sleep(wait)


def key(u):
    return re.sub(r"^https?://(www\.)?", "", u).replace(":80/", "/").lower()


def wayback(url, dest):
    folder = url.rsplit("/", 1)[0] + "/"
    if folder not in CDX:
        q = ("https://web.archive.org/cdx/search/cdx?url=" + urllib.parse.quote(re.sub(r"^https?://", "", folder), safe="")
             + "&matchType=prefix&output=json&filter=statuscode:200&fl=original,timestamp")
        try:
            rows = json.loads(wb_open(q, 120).read() or b"[]")
        except Exception as e:
            print("   cdx failed:", e); return None
        seen = {}
        for orig, ts in rows[1:]:
            k = key(orig)
            if ts > seen.get(k, ""):
                seen[k] = ts
        CDX[folder] = seen
        print(f"   wayback holds {len(seen)} addresses under {folder}")
    ts = CDX[folder].get(key(url))
    if not ts:
        return None
    try:
        r = wb_open(f"https://web.archive.org/web/{ts}id_/{url}", 180)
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
