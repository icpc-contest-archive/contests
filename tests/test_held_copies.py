import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

spec = importlib.util.spec_from_file_location("drop", ROOT / "tools" / "drop_empty_judge_lists_2026_12_06.py")
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)

NOISE = (b"\x1f\x8b\x08", b"\x28\xb5\x2f\xfd", b"\x89PNG\r\n", b"PK\x03\x04", b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", b"%!PS", b"\xff\xd8\xff\xe0")


@unittest.skipUnless((ARCH / "index.json").exists(), "the archive repo is not beside this one")
class HeldProblemListTests(unittest.TestCase):
    """A held copy of a judge's problem list holds the list (2026-12-06: 71 Kattis source pages said
    "No data found", and Aizu and CodeChef copies were the page's frame with no list in it). A copy
    that does not is marked in the archive (content_caveat), and then it is not counted as held."""

    @classmethod
    def setUpClass(cls):
        cls.caps = {}
        for c in json.loads((ARCH / "index.json").read_text())["captures"]:
            if (c.get("artifact") or "").startswith("judge-") and not c.get("content_caveat") \
                    and (c.get("content_type") or "text/html").startswith("text/html"):
                cls.caps.setdefault((c["contest"], c.get("url")), []).append(c)

    def test_no_empty_list_is_held_as_a_copy(self):
        n, bad = 0, []
        for c in cat.load_contests().values():
            for s in cat.by_role(c, "problemset"):
                u = s["url"]
                if not (D.KATTIS in u or "onlinejudge.u-aizu.ac.jp/challenges/sources/" in u or "www.codechef.com/" in u):
                    continue
                for x in self.caps.get((c["id"], u), []):
                    f = ARCH / x["path"]
                    if not f.exists():
                        continue
                    n += 1
                    t = D.body(f)
                    if (D.KATTIS in u and D.kattis_empty(t)) or D.shell(u, t):
                        bad.append(x["path"])
        self.assertGreater(n, 0)
        self.assertEqual(bad, [], f"{len(bad)} held copies list no problems")


class PublishedPageTests(unittest.TestCase):
    """A published page is a page: not a compressed body and not a picture or an office file with a
    banner around it (2026-12-06: 375 pages and 47 files were published as binary noise)."""

    def test_no_binary_noise(self):
        idx = json.loads((ROOT / "data" / "replay-index.json").read_text())
        n, bad = 0, []
        for p in idx["pages"]:
            if p.get("at") or not p["path"].endswith((".html", ".htm")):
                continue
            f = ROOT.parent / p["repo"] / p["path"]
            if not f.exists():
                continue
            n += 1
            with f.open("rb") as fh:
                head = fh.read(6000)
            if any(m in head for m in NOISE):
                bad.append(p["path"])
        if not n:
            self.skipTest("the replay shards are not beside this repository")
        self.assertEqual(bad, [], f"{len(bad)} published pages are not pages")


if __name__ == "__main__":
    unittest.main()
