import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import build_site as B  # noqa: E402


class SiteGroupTests(unittest.TestCase):
    """A registration group among a contest's sites is not a place (ruling of 2026-12-31)."""

    def setUp(self):
        self.loc = dict(B.LOC)
        B.LOC.clear()
        B.LOC.update({"cz": {"type": "country"}, "cz-prague": {"type": "city", "parent": "cz"},
                      "cz-prague-ctu": {"type": "institution", "parent": "cz-prague"}})
        self.c = {"sites": [{"location": "cz-prague-ctu"}, {"location": "cz-prague", "name": "Unofficial site", "type": "group"}]}

    def tearDown(self):
        B.LOC.clear()
        B.LOC.update(self.loc)

    def test_counts_for_nothing(self):
        self.assertEqual(B.located_at(self.c), ["cz-prague-ctu"])
        self.assertEqual(B.where_known(self.c), 3)

    def test_not_published(self):
        self.assertEqual(B.public(self.c), {"sites": [{"location": "cz-prague-ctu"}]})


if __name__ == "__main__":
    unittest.main()
