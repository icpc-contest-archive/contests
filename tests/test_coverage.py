import unittest

from tools import coverage as CV


def src(url, roles, held=False, **kw):
    s = {"url": url, "roles": roles, **kw}
    if held:
        s["archived"] = ["x/" + url]
    return s


def cov(contests, sets=None):
    return CV.Coverage({"s": {"series": {"id": "s"}, "contests": contests}}, sets or {})


class ResultsTests(unittest.TestCase):
    def rec(self, sources, **kw):
        c = {"id": "s-2001", "sources": sources, **kw}
        return cov([c]).record(c)

    def test_only_the_highest_level_counts(self):
        r = self.rec([src("a", ["rankings"], True), src("b", ["scoreboard"], True), src("c", ["standings"], True)])
        self.assertEqual((r["results"], r["results_known"], r["fetch"]), ("scoreboard", "scoreboard", ""))

    def test_have_means_a_copy_is_held(self):
        r = self.rec([src("a", ["scoreboard"]), src("b", ["standings"], True)])
        self.assertEqual((r["results"], r["results_known"], r["fetch"]), ("standings", "scoreboard", "scoreboard"))

    def test_team_list_is_the_lowest_level(self):
        self.assertEqual(self.rec([src("a", ["teams"], True)])["results"], "teams")
        self.assertEqual(self.rec([src("a", ["teams"], True), src("b", ["rankings"], True)])["results"], "rankings")

    def test_frozen_scoreboard_is_not_on_the_ladder(self):
        r = self.rec([src("a", ["frozen_scoreboard"], True)])
        self.assertEqual((r["results"], r["frozen"]), ("none", "held"))
        r = self.rec([src("a", ["frozen_scoreboard"]), src("b", ["standings"], True)])
        self.assertEqual((r["results"], r["frozen"]), ("standings", "link only"))

    def test_partial(self):
        self.assertTrue(self.rec([src("a", ["scoreboard"], True, scope="top 10")])["partial"])
        self.assertFalse(self.rec([src("a", ["scoreboard"], True, scope="top 10"), src("b", ["scoreboard"], True)])["partial"])
        # a lower level that is whole does not make a partial higher level whole
        self.assertTrue(self.rec([src("a", ["scoreboard"], True, scope="Division 1"), src("b", ["standings"], True)])["partial"])
        # the divisions together are the whole contest
        self.assertFalse(self.rec([src("a", ["scoreboard"], True, scope="Division 1"),
                                   src("b", ["scoreboard"], True, scope="Division 2")])["partial"])


class ProblemTests(unittest.TestCase):
    def rec(self, sources, doc=None, cid="s-2001"):
        c = {"id": cid, "sources": sources}
        sets = {}
        if doc is not None:
            c["problems"] = {"set": "set1"}
            sets["set1"] = {"id": "set1", "contests": [{"contest": cid, **doc.pop("_member", {})}], **doc}
        return cov([c], sets).record(c)

    def test_no_set_no_source(self):
        r = self.rec([])
        self.assertEqual(r["set"], "missing")
        self.assertEqual(set(r["problems"].values()), {"not held"})

    def test_archive_holdings(self):
        r = self.rec([], {"count": 10, "statement": "full", "data": "partial", "solutions": "none", "package": "none"})
        p = r["problems"]
        self.assertEqual((p["statement"], p["data"], p["solutions"], p["package"]), ("all", "some", "not held", "not held"))
        self.assertEqual(r["set"], "count only")

    def test_a_package_implies_statement_data_solutions_not_editorial(self):
        p = self.rec([], {"count": 10, "package": "full"})["problems"]
        self.assertEqual((p["statement"], p["data"], p["solutions"], p["package"], p["editorial"]), ("all", "all", "all", "all", "not held"))
        p = self.rec([src("a", ["problemset"], True, contains=["package"])])["problems"]
        self.assertEqual((p["statement"], p["data"], p["solutions"], p["package"]), ("all", "all", "all", "all"))

    def test_a_held_source_counts_wherever_it_comes_from(self):
        p = self.rec([src("a", ["problemset"], True, contains=["statement"])], {"count": 10, "statement": "none"})["problems"]
        self.assertEqual((p["statement"], p["data"]), ("all", "not held"))

    def test_link_only_and_not_recorded(self):
        p = self.rec([src("a", ["problemset"], False, contains=["statement", "data"])])["problems"]
        self.assertEqual((p["statement"], p["data"], p["solutions"]), ("link only", "link only", "not held"))
        p = self.rec([src("a", ["problemset"], True)])["problems"]   # held, but nobody recorded what it holds
        self.assertEqual(p["statement"], "not recorded")

    def test_a_judge_copy_is_the_list_not_the_material(self):
        p = self.rec([src("a", ["problemset"], True, contains=["statement"], judge="kattis")])["problems"]
        self.assertEqual(p["statement"], "link only")

    def test_single_problems_give_some(self):
        p = self.rec([src("a", ["problem"], True, contains=["statement"])], {"count": 3})["problems"]
        self.assertEqual(p["statement"], "some")
        p = self.rec([src(x, ["problem"], True, contains=["statement"]) for x in "abc"], {"count": 3})["problems"]
        self.assertEqual(p["statement"], "all")

    def test_editorial(self):
        self.assertEqual(self.rec([src("a", ["editorial"], True)])["problems"]["editorial"], "all")
        self.assertEqual(self.rec([src("a", ["editorial"])])["problems"]["editorial"], "link only")

    def test_problem_metadata(self):
        probs = [{"id": "p1", "name": "A", "uuid": "u"}, {"id": "p2", "name": "B", "short_name": "b"}]
        r = self.rec([], {"count": 2, "problems": probs, "_member": {"letters": {"A": "p1"}}})
        self.assertEqual(r["set"], "listed")
        self.assertEqual(r["pmeta"], {"names": "all", "letters": "some", "short_names": "some", "uuids": "some"})

    def test_a_shared_set_reads_every_members_sources(self):
        a = {"id": "s-2001", "problems": {"set": "x"}, "sources": []}
        b = {"id": "s-2002", "problems": {"set": "x"}, "sources": [src("a", ["problemset"], True, contains=["data"])]}
        sets = {"x": {"id": "x", "count": 5, "contests": [{"contest": "s-2001"}, {"contest": "s-2002"}]}}
        self.assertEqual(cov([a, b], sets).record(a)["problems"]["data"], "all")


class WebsiteAndMetadataTests(unittest.TestCase):
    def test_website(self):
        def w(c):
            return cov([c]).record(c)["website"]
        self.assertEqual(w({"id": "s-2001", "sources": [src("a", ["web"], True)]}), "held")
        self.assertEqual(w({"id": "s-2001", "sources": [src("a", ["web"])]}), "no copy")
        self.assertEqual(w({"id": "s-2001"}), "no address")
        self.assertEqual(w({"id": "s-2001", "none": ["web"]}), "none")

    def test_metadata(self):
        a = {"id": "s-2001", "name": "First", "date": "2001-11-03", "cms_ids": [], "parent": None, "next": "s-2002", "sites": [{"location": "se"}]}
        b = {"id": "s-2002", "date": "2002", "next": "s-2004"}
        c = {"id": "s-2003"}
        d = {"id": "s-2004", "cms_ids": [7], "parent": "wf-2005"}
        k = cov([a, b, c, d])
        # what a contest advances to and its neighbouring editions are not coverage: "none" is a valid answer, so they are never missing
        self.assertEqual(k.record(a)["meta"], {"name": "have", "date": "have", "location": "have", "cms": "none"})
        self.assertEqual(k.record(b)["meta"]["date"], "missing")                    # a year is not a full date
        self.assertEqual(k.record(c)["meta"], {"name": "missing", "date": "missing", "location": "missing", "cms": "missing"})
        self.assertEqual(k.record(d)["meta"]["cms"], "have")


class FacetTests(unittest.TestCase):
    def test_every_record_answers_every_facet_with_one_of_its_answers(self):
        c = {"id": "s-2001", "sources": [src("a", ["standings"], True), src("b", ["problemset"], True, contains=["statement"])]}
        r = cov([c]).record(c)
        s = CV.states(r)
        self.assertEqual(list(s), [f[0] for f in CV.FACETS])
        for key, _label, _group, answers, _good in CV.FACETS:
            self.assertIn(s[key], answers)
        self.assertEqual((s["results"], s["statement"], s["website"], s["date"]), ("standings", "all", "no address", "missing"))

    def test_letters_read_off_a_scoreboard_count_without_a_problem_list(self):
        c = {"id": "s-2001", "problems": {"set": "s-2001"}, "sources": []}
        sets = {"s-2001": {"id": "s-2001", "count": 3, "contests": [{"contest": "s-2001", "labels": ["A", "B", "C"]}]}}
        r = cov([c], sets).record(c)
        self.assertEqual((r["set"], r["pmeta"]["letters"], r["pmeta"]["names"]), ("count only", "all", "missing"))

    def test_a_list_as_long_as_its_count_is_complete_whatever_the_flag_says(self):
        doc = {"id": "x", "count": 2, "complete": False, "problems": [{"id": "p-1", "name": "a"}, {"id": "p-2", "name": "b"}]}
        self.assertEqual(CV.set_list_state(doc), "complete")
        self.assertEqual(CV.set_list_state({**doc, "count": 3}), "partial")

    def test_code_is_one_digit_per_facet(self):
        c = {"id": "s-2001", "name": "X", "sources": [src("a", ["scoreboard"], True)]}
        code = CV.encode(cov([c]).record(c))
        self.assertEqual(len(code), len(CV.FACETS))
        self.assertEqual(code[0], "0")                                  # results: scoreboard, the best answer
        self.assertEqual(code[[f[0] for f in CV.FACETS].index("name")], "0")


class LadderTests(unittest.TestCase):
    """Progress as four ladders: one level per contest and ladder (trial of 2026-12-10)."""
    def lad(self, c, sets=None, lost=None):
        k = CV.Coverage({"s": {"series": {"id": "s"}, "contests": [c]}}, sets or {}, lost=lost)
        return k.record(c)["ladder"]

    def test_results_held_and_known(self):
        L = self.lad({"id": "s-2001", "sources": [src("a", ["scoreboard"]), src("b", ["standings"], True)]})["results"]
        self.assertEqual((L["held"], L["known"]), ("standings", "scoreboard"))

    def test_a_lost_source_is_not_a_level_we_could_reach(self):
        c = {"id": "s-2001", "sources": [src("a", ["scoreboard"]), src("b", ["standings"], True)]}
        L = self.lad(c, lost=lambda c, s: s["url"] == "a")["results"]
        self.assertEqual((L["held"], L["known"]), ("standings", "standings"))

    def test_a_complete_frozen_scoreboard_alone_is_a_team_list(self):
        self.assertEqual(self.lad({"id": "s-2001", "sources": [src("a", ["frozen_scoreboard"], True)]})["results"]["held"], "teams")
        self.assertEqual(self.lad({"id": "s-2001", "sources": [src("a", ["frozen_scoreboard"], True, scope="top 10")]})["results"]["held"], CV.NOTHING)

    def test_problems_level_is_the_highest_held_in_full(self):
        def level(**doc):
            c = {"id": "s-2001", "problems": {"set": "x"}, "sources": []}
            return self.lad(c, {"x": {"id": "x", "count": 3, "contests": [{"contest": "s-2001"}], **doc}})["problems"]
        self.assertEqual(level(package="full")["held"], "package")
        self.assertEqual(level(statement="full", data="full", solutions="full")["held"], "material")
        self.assertEqual(level(statement="full", data="full")["held"], "data")
        self.assertEqual(level(statement="full", solutions="full")["held"], "statement")   # the simplification of the ladder
        self.assertEqual(level(statement="full", data="partial"), {"held": "statement", "known": "statement", "partly": True})
        self.assertEqual(level()["held"], "count")

    def test_website_then_report_and_a_contest_from_before_websites(self):
        w = lambda c: self.lad(c)["website"]["held"]
        self.assertEqual(w({"id": "s-2001", "sources": [src("a", ["web"], True), src("b", ["report"], True)]}), "website")
        self.assertEqual(w({"id": "s-2001", "sources": [src("b", ["report"], True)]}), "report")
        self.assertEqual(w({"id": "s-2001", "sources": [src("a", ["web"])]}), CV.NOTHING)
        self.assertEqual(w({"id": "s-1985", "none": ["web"], "sources": [src("b", ["report"], True)]}), "report")   # no website to have, but a report is a report, not complete
        self.assertEqual(w({"id": "s-1985", "none": ["web"], "sources": []}), CV.NOTHING)
        c = {"id": "s-1985", "sources": []}
        self.assertEqual(cov([c]).record(c)["website"], "no address")   # the year alone does not say there was none

    def test_a_season_hub_is_a_report_and_a_series_site_needs_its_season(self):
        hub = lambda i: {"id": f"h{i}-2005", "sources": [src("hub", ["web"], True)]}
        cs = [hub(1), hub(2), hub(3)]
        self.assertEqual(cov(cs).record(cs[0])["ladder"]["website"]["held"], "report")
        ser = [{"id": f"s-{y}", "sources": [{**src("site", ["web"], True), **({"as_of": "20031101000000"} if y == 2003 else {})}]} for y in (2003, 2004, 2005)]
        k = cov(ser)
        self.assertEqual([k.record(c)["ladder"]["website"]["held"] for c in ser], ["website", CV.NOTHING, CV.NOTHING])

    def test_a_partial_result_counts_as_winners(self):
        r = lambda *s: self.lad({"id": "s-2001", "sources": list(s)})["results"]
        self.assertEqual(r(src("a", ["scoreboard"], True, scope="top 10")), {"held": "winners", "known": "winners", "partly": True})
        self.assertEqual(r(src("a", ["scoreboard"], True, scope="top 10"), src("b", ["standings"], True))["held"], "standings")
        self.assertEqual(r(src("a", ["teams"], True, scope="teams advancing"))["held"], CV.NOTHING)
        self.assertEqual(r(src("a", ["winners"], True, scope="champion")), {"held": "winners", "known": "winners", "partly": False})

    def test_an_unconfirmed_day_or_place_is_never_the_top(self):
        c = {"id": "s-2001", "name": "First", "date": "2001-11-03", "sites": [{"location": "x"}], "unconfirmed": ["date"]}
        r = cov([c]).record(c)
        self.assertEqual((r["ladder"]["data"]["held"], r["want"]["data"]), ("city", ["the day, confirmed"]))

    def test_contest_data_is_what_when_where(self):
        def d(c, where=None):
            k = CV.Coverage({"s": {"series": {"id": "s"}, "contests": [c]}}, {}, where=where)
            return k.record(c)["ladder"]["data"]["held"], k.record(c)["want"]["data"]
        full = {"id": "s-2001", "name": "First", "date": "2001-11-03", "sites": [{"location": "se-kth"}]}
        self.assertEqual(d(full, lambda c: 3), ("complete", []))
        self.assertEqual(d(full, lambda c: 2), ("city", ["the venue"]))                       # every site decides: one short of its venue
        self.assertEqual(d({**full, "name": None}, lambda c: 3), ("city", ["the official name"]))   # the name only matters at the top
        self.assertEqual(d(full, lambda c: 1), ("country", ["the city"]))
        self.assertEqual(d(full, lambda c: 0), ("half", ["the place"]))
        self.assertEqual(d({"id": "s-2001", "name": "First", "date": "2001"}, lambda c: 2), ("half", ["the day", "the venue"]))
        self.assertEqual(d({"id": "s-2001"}), (CV.NOTHING, ["the official name", "the day", "the place"]))
        online = {"id": "s-2020", "name": "Online", "date": "2020-11-03", "sites": [{"type": "online"}]}
        self.assertEqual(d(online), ("complete", []))                                         # online is a complete where

    def test_wants_name_the_next_step(self):
        c = {"id": "s-2001", "sources": [src("a", ["standings"], True), src("w", ["web"])], "problems": {"set": "x"}}
        k = CV.Coverage({"s": {"series": {"id": "s"}, "contests": [c]}}, {"x": {"id": "x", "count": 3, "statement": "full", "contests": [{"contest": "s-2001"}]}})
        w = k.record(c)["want"]
        self.assertEqual((w["results"], w["problems"], w["website"]), (["a scoreboard"], ["test data"], ["a copy of the website"]))
        c2 = {"id": "s-1985", "none": ["web"]}
        self.assertEqual(cov([c2]).record(c2)["want"]["website"], ["a report"])               # it had no website
        c3 = {"id": "s-1985", "none": ["web"], "sources": [src("b", ["report"], True)]}
        self.assertEqual(cov([c3]).record(c3)["want"]["website"], [])                         # nothing more to get


if __name__ == "__main__":
    unittest.main()
