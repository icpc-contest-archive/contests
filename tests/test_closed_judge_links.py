import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import build_site as B  # noqa: E402


class ClosedJudgeLinkTests(unittest.TestCase):
    """A closed judge's problem link opens a dated Wayback snapshot or is no link at all: never the
    Wayback search for an address, which says "has not archived that URL" when nobody saved it (2026-12-04)."""

    @classmethod
    def setUpClass(cls):
        B.load_problem_sets()

    def test_no_wayback_search_links(self):
        n = 0
        for doc in B.SETS.values():
            for p in doc.get("problems") or []:
                for j in p.get("judges") or []:
                    if (B.JUDGES.get(j["judge"]) or {}).get("status") != "closed":
                        continue
                    href, _note = B.closed_judge_target(j)
                    n += 1
                    if href is not None:
                        self.assertRegex(href, r"^https://web\.archive\.org/web/\d{4,14}/", f"{p['id']}: {href}")
        self.assertGreater(n, 0)

    def test_batter_up_opens_the_category_page(self):
        href, note = B.closed_judge_target({"judge": "livearchive", "id": "8100",
                                            "url": "https://icpcarchive.ecs.baylor.edu/index.php?option=com_onlinejudge&Itemid=8&page=show_problem&problem=6122"})
        self.assertIn("category=", href)
        self.assertIn("lists it", note)


if __name__ == "__main__":
    unittest.main()
