#!/usr/bin/env python3
"""Coverage: what we hold of each contest, one record per contest, worked out in one place.

Every page of the site, the validator and any report read coverage through `Coverage.record()`,
so a number means the same thing wherever it is shown (DEFINITIONS.md, Coverage).

    cov = Coverage(series_docs, sets, held=..., web_held=..., placed=...)
    r = cov.record(contest)

A record:

    results        the level we HOLD a copy of: scoreboard > standings > rankings > winners > teams > none
    results_known  the level any source gives, held or not
    fetch          results_known when it is better than `results` (a copy is wanted), else ""
    frozen         "held" | "link only" | ""   a frozen scoreboard, beside the ladder, not on it
    partial        the held level is reached only through sources that cover a part of the contest
    set            the problem list: "listed" | "partly listed" | "count only" | "source only" | "missing"
    problems       {statement, data, solutions, package, editorial: all | some | link only | not held | not recorded}
    pmeta          {names, letters, short_names, uuids: all | some | missing}
    website        "held" | "no copy" | "no address" | "none"
    meta           {name, date, location, cms: have | missing | none}
    ladder         {results, problems, website, data: {held, known, partly}}   the four measures of progress, each
                   one level on a line of levels (LADDERS)
    want           {results, problems, website, data: [words]}   the next thing wanted on each ladder, in words
                   ([] = complete): "a scoreboard", "test data", "the venue"

"Held" always means we hold a copy (ruling of 2026-11-15): a source we only know the address of
is `link only` / `no copy` / `fetch`, never counted as held. The words of the answers (ruling of
2026-11-24): "none" always means there is none to have (grey, not wanted); a hole is "not held" for
material and "missing" for metadata (white, wanted); "wanted" is everything short of the best answer.
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalogue import RESULT_LADDER, archived, by_role, set_id_of, set_letters, sources  # noqa: E402
from resources import norm_key  # noqa: E402

LEVELS = RESULT_LADDER + ("none",)
LEVEL_LABEL = {"scoreboard": "scoreboard", "standings": "standings", "rankings": "rankings", "winners": "winners", "teams": "team list", "none": "not held"}
# (key, mark, plural label): the kinds of problem material. They are independent, except that a
# complete package implies statement, data and solutions.
COMPONENTS = (("statement", "St", "statements"), ("data", "D", "test data"), ("solutions", "So", "solutions"),
              ("package", "P", "packages"), ("editorial", "E", "editorial"))
IN_PACKAGE = ("statement", "data", "solutions")
STATES = ("all", "some", "link only", "not held", "not recorded")
PMETA = (("names", "names"), ("letters", "letters"), ("short_names", "short names"), ("uuids", "UUIDs"))
# Contest metadata that can be missing. What a contest advances to and the editions before and after it
# are not here (ruling of 2026-11-15): "none" is a valid answer for them, so they are never missing,
# only possibly wrong, and that is for fact-checking (review mode), not for coverage.
META = (("name", "name"), ("date", "full date"), ("location", "location"), ("cms", "CMS id"))
WEBSITE = ("held", "no copy", "no address", "none")

# ---- ladders: progress as four measures, each a line of levels, best first (2026-12-10, rulings of 2026-12-11) ----
# A contest is at ONE level of each ladder: the highest it reaches in full. Counting "this level or better"
# gives one number per level; the top one is the default everywhere.
#   (key, label, ((level key, label, colour), ...))    colours: a dark green (complete), b green, c light green,
#   d yellow, e orange, f red, g light red; below every ladder is NOTHING (white: a hole).
# results   the results ladder as it is; a complete frozen scoreboard with nothing else counts as a team list
# problems  package > statement, data, solutions > statement, data > statement > names > count only
#           (a simplification: statement and solutions without data counts as statement)
# website   website > report; a contest that had no website stops at report: there is nothing more to get,
#           but it is not at the top (ruling of 2026-12-14)
# data      what, when, where — the official name, the day, the place:
#             name, day, venue    all three, every site placed at its venue (an institution) or the contest ran online
#             day and city        the day, and every site placed at least to its city (the name does not matter here)
#             day and country     the day, and some site placed only to a country or state
#             day or place        one without the other
#           a day or place marked `unconfirmed` (chosen by rule, or announced) never reaches the top level
#           (a place with no day shares a level with a day with no place: the simplification of this ladder)
NOTHING = "nothing"
LADDERS = (
    ("results", "results", (("scoreboard", "scoreboard", "a"), ("standings", "standings", "b"), ("rankings", "rankings", "d"),
                            ("winners", "winners", "e"), ("teams", "team list", "f"))),
    ("problems", "problems", (("package", "package", "a"), ("material", "statement, data, solutions", "b"), ("data", "statement, data", "c"),
                              ("statement", "statement", "d"), ("names", "names", "f"), ("count", "count only", "g"))),
    ("website", "website", (("website", "website", "a"), ("report", "report", "d"))),
    ("data", "contest data", (("complete", "name, day, venue", "a"), ("city", "day and city", "b"), ("country", "day and country", "d"),
                              ("half", "day or place", "f"))),
)
LADDER = {k: (lab, levels) for k, lab, levels in LADDERS}
# what a contest at each level of the problems ladder wants next
PROBLEM_WANT = {NOTHING: "the problem set", "count": "problem names", "names": "statements", "statement": "test data",
                "data": "solutions", "material": "packages"}
PLACE_WANT = ("the place", "the city", "the venue")   # by how precisely the place is known: not at all, a country, a city


def level_keys(key: str) -> tuple:
    """The levels of a ladder, best first, with NOTHING at the bottom."""
    return tuple(k for k, *_ in LADDER[key][1]) + (NOTHING,)


def level_label(key: str, level: str) -> str:
    return next((lab for k, lab, _q in LADDER[key][1] if k == level), NOTHING)


def season_year(c: dict) -> int:
    """The season (end year) of a contest; the id year stands in where none is recorded."""
    return c.get("season") or int(c["id"].rsplit("-", 1)[1])
SET_STATES = ("listed", "partly listed", "count only", "source only", "missing")
DIVISION = re.compile(r"(?i)^\s*div(ision)?\.?\s*\w+\s*$")


def set_counts(doc: dict) -> tuple[int | None, int]:
    """(how many problems the contest had, when known; how many are listed by name)."""
    listed = len(doc.get("problems") or [])
    return doc.get("count") or (listed if listed and doc.get("complete") is not False else None), listed


def set_list_state(doc: dict) -> str:
    """'complete' | 'partial' | 'none' — is the set's problem list there?"""
    total, listed = set_counts(doc)
    if not listed:
        return "none"
    if doc.get("count") and listed >= doc["count"]:
        return "complete"   # as many listed as the contest had: complete, whatever a stale `complete: false` says
    return "partial" if doc.get("complete") is False or (total and listed < total) else "complete"


def contains(s: dict) -> set[str] | None:
    """What a problemset/problem source holds, with a package spelled out; None = not recorded."""
    if "contains" not in s:
        return None
    out = set(s["contains"] or [])
    if "package" in out:
        out.update(IN_PACKAGE)
    return out


def is_practice(s: dict) -> bool:
    """A source of the practice session's problems (`scope: practice session`), not the contest's: it never
    counts toward the contest's problems (ruling of 2026-12-08)."""
    return "practice" in str(s.get("scope") or "").lower()


def level_of(srcs: list[dict]) -> str:
    """The highest level of the results ladder among these sources."""
    for r in RESULT_LADDER:
        if any(r in s["roles"] for s in srcs):
            return r
    return "none"


def is_partial(srcs: list[dict], level: str) -> bool:
    """Do the sources at `level` cover only a part of the contest? Yes when every one carries a
    `scope`, unless the scopes are the divisions of the contest (two or more of them: together they
    are the whole)."""
    at = [s for s in srcs if level in s["roles"]]
    if not at or any(not s.get("scope") for s in at):
        return False
    scopes = {s["scope"] for s in at}
    return not (len(scopes) >= 2 and all(DIVISION.match(x) for x in scopes))


def whole_level(srcs: list[dict]) -> tuple[str, bool]:
    """(the highest level of the results ladder these sources give in full, is a part of a higher level there).
    A result that covers only a part of the contest (is_partial) counts as what it gives in full (ruling of
    2026-12-14): a partial scoreboard, standings or rankings names the winners, so it is `winners`; a partial team
    list is nothing. A winners source is whole whatever its scope says (the scope names which winners)."""
    best, part = len(RESULT_LADDER), len(RESULT_LADDER)
    for i, lv in enumerate(RESULT_LADDER):
        if not any(lv in s["roles"] for s in srcs):
            continue
        if lv == "winners" or not is_partial(srcs, lv):
            best = min(best, i)
        else:
            part = min(part, i)
            if lv != "teams":
                best = min(best, RESULT_LADDER.index("winners"))
    return (RESULT_LADDER[best] if best < len(RESULT_LADDER) else "none"), part < best


def whole_set(srcs: list[dict]) -> bool:
    """Do these set-level sources give the whole set? Yes when one has no `scope`, or their scopes are the
    divisions of the contest (two or more); a file marked as a part of the set does not (ruling of 2026-12-14)."""
    scopes = {str(s.get("scope") or "") for s in srcs}
    return bool(srcs) and ("" in scopes or (len(scopes) >= 2 and all(DIVISION.match(x) for x in scopes)))


def _share(n: int, total: int) -> str:
    return "missing" if not n else "all" if n >= total else "some"


class Coverage:
    def __init__(self, series_docs: dict, sets: dict, held=None, web_held=None, placed=None, lost=None, where=None):
        """`held(contest, source)`: do we hold a copy that is the document (default: any capture reference);
        `web_held(contest)`: do we hold the website (default: a held `web` source);
        `placed(contest)`: is it in the location tree (default: it has `sites`);
        `lost(contest, source)`: is the source gone for good (default: never) — a lost source is not a copy we could fetch;
        `where(contest)`: how precisely the place is known, by its least precisely placed site: 3 every site at its venue,
        or the contest ran online; 2 a city; 1 a country or state; 0 no place (default: 3 when placed or online — the
        catalogue alone does not know what kind of node a site points at; the site builder passes the real answer)."""
        self.sets = sets
        self.held = held or (lambda c, s: bool(archived(s)))
        self.web_held = web_held or (lambda c: any(self.held(c, s) and self.web_kind(c, s) == "own" for s in by_role(c, "web")))
        self._web = None
        self.placed = placed or (lambda c: bool(c.get("sites")))
        self.lost = lost or (lambda c, s: False)
        self.where = where or (lambda c: 3 if self.placed(c) or any(s.get("type") == "online" for s in c.get("sites") or []) else 0)
        self._reach: dict = {}
        self.contests: dict = {c["id"]: c for doc in series_docs.values() for c in doc["contests"]}
        self._rec: dict = {}
        self._set: dict = {}
        self._per: dict = {}
        self._addr: dict = {}

    # ---- results ----
    def results(self, c: dict) -> dict:
        srcs = sources(c)
        mine = [s for s in srcs if self.held(c, s)]
        held, known = level_of(mine), level_of(srcs)
        frozen = by_role(c, "frozen_scoreboard")
        return {"results": held, "results_known": known,
                "fetch": known if LEVELS.index(known) < LEVELS.index(held) else "",
                "frozen": "held" if any(self.held(c, s) for s in frozen) else "link only" if frozen else "",
                "partial": held != "none" and is_partial(mine, held)}

    # ---- problems ----
    @staticmethod
    def _counts(s: dict) -> bool:
        """Does a held copy of this source give its material? Not when it is a problem set on an online
        judge: that copy is the judge's list page. A problem's own page or statement file on a judge
        does (ruled 2026-11-22/23: where the material comes from does not matter), and so does the set's
        statement file kept there."""
        if not s.get("judge") or "problemset" not in s["roles"]:
            return True
        # the set's statement file kept on a judge (a Codeforces gym's attached PDF) is the material itself (2026-11-27)
        return bool(re.search(r"\.(pdf|ps|zip|docx?|tgz|tar\.gz)$", urlsplit(s["url"]).path, re.I))

    def _problem_of(self, doc: dict, c: dict, s: dict):
        """The problem a per-problem source is about: by its address (one of the problem's judge links),
        else by its letter in that contest, else the source itself."""
        k = id(doc)
        if k not in self._addr:
            self._addr[k] = {norm_key(u): p["id"] for p in doc.get("problems") or [] for j in p.get("judges") or []
                             for u in (j.get("statement_url"), j.get("url")) if u}
        return (self._addr[k].get(norm_key(s["url"])) or set_letters(doc, c["id"]).get(str(s.get("problem")))
                or (c["id"], s.get("problem") or s["url"]))

    def statements_held(self, doc: dict) -> set:
        """The problems of a set whose statement we hold as a file or page of its own."""
        k = id(doc)
        if k not in self._per:
            members = [self.contests[m["contest"]] for m in doc.get("contests") or [] if m["contest"] in self.contests]
            self._per[k] = {self._problem_of(doc, c, s) for c in members for s in sources(c)
                            if "problem" in s["roles"] and "problemset" not in s["roles"] and "statement" in (contains(s) or ())
                            and not is_practice(s) and self.held(c, s)}
        return self._per[k]

    def _material(self, doc: dict, members: list[dict], reach: set | None = None) -> dict:
        """{component: state} for a set (or, with doc {}, for one contest that has no set). `reach` collects the
        kinds a source we hold no copy of would give, lost sources left out (the known level of the ladder)."""
        srcs = [(c, s) for c in members for s in sources(c)]
        psrc = [(c, s) for c, s in srcs if {"problemset", "problem"} & set(s["roles"]) and not is_practice(s)]
        unknown = any(contains(s) is None for _c, s in psrc)
        total = set_counts(doc)[0]
        out = {}
        for key in ("statement", "data", "solutions", "package"):
            arch = doc.get(key)
            if key in IN_PACKAGE and doc.get("package") in ("full", "partial") and arch != "full":
                arch = doc["package"]   # a complete package holds its statement, data and solutions
            giving = [(c, s) for c, s in psrc if key in (contains(s) or ())]
            mine = [(c, s) for c, s in giving if self._counts(s) and self.held(c, s)]
            singles = [(c, s) for c, s in mine if "problemset" not in s["roles"]]
            # per problem: files or pages of their own; the set is complete when every problem has one
            per = len({self._problem_of(doc, c, s) for c, s in singles})
            if arch == "full" or whole_set([s for _c, s in mine if "problemset" in s["roles"]]) or (total and per >= total):
                out[key] = "all"
            elif arch == "partial" or mine:
                out[key] = "some"
            elif giving:
                out[key] = "link only"
            else:
                out[key] = "not recorded" if unknown else "not held"
            if reach is not None and out[key] != "all":
                # the component is within reach when fetching every source we could still fetch would complete it, by the
                # same rule as above (a copy of some problems' files does not complete the set)
                could = [(c, s) for c, s in giving if self._counts(s) and (self.held(c, s) or not self.lost(c, s))]
                if len(could) > len(mine) and (whole_set([s for _c, s in could if "problemset" in s["roles"]]) or (
                        total and len({self._problem_of(doc, c, s) for c, s in could if "problemset" not in s["roles"]}) >= total)):
                    reach.add(key)
        eds = [(c, s) for c, s in srcs if "editorial" in s["roles"]]
        out["editorial"] = "all" if any(self.held(c, s) for c, s in eds) else "link only" if eds else "not held"
        return out

    def set_record(self, sid: str) -> dict:
        """{component: state} for a problem set: what the problem archive holds, or what a source
        of any contest that used the set holds."""
        if sid not in self._set:
            doc = self.sets.get(sid) or {}
            members = [self.contests[m["contest"]] for m in doc.get("contests") or [] if m["contest"] in self.contests]
            self._reach[sid] = set()
            self._set[sid] = self._material(doc, members, self._reach[sid])
        return self._set[sid]

    def problems(self, c: dict) -> dict:
        sid = set_id_of(c)
        doc = self.sets.get(sid) if sid else None
        if doc is None:
            has = any({"problemset", "problem"} & set(s["roles"]) and not is_practice(s) for s in sources(c))
            self._reach[c["id"]] = set()
            return {"set": "source only" if has else "missing", "problems": self._material({}, [c], self._reach[c["id"]]),
                    "pmeta": {k: "missing" for k, _l in PMETA}, "reach": self._reach[c["id"]]}
        probs = doc.get("problems") or []
        n = len(probs)
        letters = set(set_letters(doc, c["id"]).values())
        labels = next((m.get("labels") for m in doc.get("contests") or [] if m.get("contest") == c["id"]), None) or []
        state = set_list_state(doc)
        pmeta = {"names": {"complete": "all", "partial": "some", "none": "missing"}[state],
                 # the letters alone (`labels`, read off a scoreboard) count when the problems are not listed
                 "letters": ("all" if state == "complete" and all(p["id"] in letters for p in probs) else "some") if letters
                 else ("all" if not probs and len(labels) == (doc.get("count") or len(labels)) else "some") if labels else "missing",
                 "short_names": _share(sum(1 for p in probs if p.get("short_name")), n) if state == "complete" or not n
                 else ("some" if any(p.get("short_name") for p in probs) else "missing"),
                 "uuids": _share(sum(1 for p in probs if p.get("uuid")), n) if state == "complete" or not n
                 else ("some" if any(p.get("uuid") for p in probs) else "missing")}
        return {"set": {"complete": "listed", "partial": "partly listed", "none": "count only"}[state],
                "problems": self.set_record(sid), "pmeta": pmeta, "reach": self._reach[sid]}

    def wants(self, c: dict, r: dict) -> dict:
        """{ladder: [words]}: the next thing wanted of a contest on each ladder; [] when it is at the top."""
        L = r["ladder"]
        res = L["results"]["held"]
        web = L["website"]
        w = self.where(c)
        unc = set(c.get("unconfirmed") or [])
        doc = self.sets.get(set_id_of(c) or "") or {}
        uncounted = set_counts(doc)[0] is None and any(r["problems"][k] == "all" for k in ("statement", "data", "solutions", "package"))
        return {"results": [] if res == "scoreboard" else ["any result"] if res == NOTHING else ["a scoreboard"],
                # a set of reused problems only (ruling of 2026-12-14) wants nothing: its problems are other contests'
                "problems": [] if (self.sets.get(set_id_of(c) or "") or {}).get("reused") else
                ([PROBLEM_WANT[L["problems"]["held"]]] if L["problems"]["held"] in PROBLEM_WANT else [])
                + (["the problem count"] if uncounted else []),
                "website": [] if web["held"] == "website" else ([] if web["held"] == "report" else ["a report"]) if web.get("no_site")
                else ["a copy of the website"] if r["website"] == "no copy" else ["the website's address"],
                "data": ([] if c.get("name") else ["the official name"]) + ([] if r["meta"]["date"] == "have" else ["the day"])
                + ([PLACE_WANT[w]] if w < 3 else [])
                + (["the day, confirmed"] if "date" in unc and r["meta"]["date"] == "have" else [])
                + (["the place, confirmed"] if "place" in unc and w else [])}

    # ---- website, metadata ----
    def website(self, c: dict) -> str:
        if self.web_held(c):
            return "held"
        if any(self.web_kind(c, s) == "own" for s in by_role(c, "web")):
            return "no copy"
        # "none" only where somebody looked and marked it; the year alone says nothing (ruling of 2026-12-14)
        return "none" if "web" in (c.get("none") or []) else "no address"

    def web_kind(self, c: dict, s: dict) -> str:
        """What a `web` source is to this contest (ruling of 2026-12-14): "own" the contest's website; "hub" an address
        three or more contests of the same season cite (a season's page over many contests: it counts as a report);
        "unpinned" a series site cited by contests of three or more seasons with no snapshot of this contest's season
        (`as_of` in the season's years; the current season keeps today's page): it does not count for this edition."""
        if self._web is None:
            self._web = {}
            for x in self.contests.values():
                for w in by_role(x, "web"):
                    self._web.setdefault(w["url"], Counter())[season_year(x)] += 1
        seasons, y = self._web.get(s["url"]) or {}, season_year(c)
        if seasons.get(y, 0) >= 3:
            return "hub"
        if len(seasons) >= 3:
            a = str(s.get("as_of") or "")[:4]
            return "own" if (int(a) in (y - 1, y) if a.isdigit() else y >= date.today().year) else "unpinned"
        return "own"

    def meta(self, c: dict) -> dict:
        return {"name": "have" if c.get("name") else "missing",
                "date": "have" if len(str(c.get("date") or "")) == 10 else "missing",
                "location": "have" if self.placed(c) else "missing",
                # a value = have; [] = looked, the CMS has no entry for it; absent = not researched
                "cms": "have" if c.get("cms_ids") else "none" if "cms_ids" in c else "missing"}

    def record(self, c: dict) -> dict:
        cid = c["id"]
        if cid not in self._rec:
            r = {**self.results(c), **self.problems(c), "website": self.website(c), "meta": self.meta(c)}
            r["ladder"] = self.ladders(c, r)
            r["want"] = self.wants(c, r)
            self._rec[cid] = r
        return self._rec[cid]

    # ---- ladders ----
    @staticmethod
    def _problem_level(st: dict, names: str, listed: bool) -> str:
        full = lambda k: st[k] == "all"
        if full("package"):
            return "package"
        if full("statement") and full("data") and full("solutions"):
            return "material"
        if full("statement") and full("data"):
            return "data"
        if full("statement"):
            return "statement"
        return "names" if names == "all" else "count" if listed else NOTHING

    def ladders(self, c: dict, r: dict) -> dict:
        """{ladder: {held, known, partly}}: the level we hold in full, the level we would hold with a copy of every
        source we know of (lost ones left out; equal to `held` when there is nothing to fetch), and `partly`: a part
        of a higher level is held."""
        out = {}
        # results: the ladder; a complete frozen scoreboard alone is a team list (it lists the teams)
        srcs = sources(c)
        frozen = [s for s in srcs if "frozen_scoreboard" in s["roles"] and not s.get("scope")]
        held, partly = whole_level([s for s in srcs if self.held(c, s)])
        if held == "none":
            held = "teams" if any(self.held(c, s) for s in frozen) else NOTHING
        known = whole_level([s for s in srcs if self.held(c, s) or not self.lost(c, s)])[0]
        if known == "none":
            known = "teams" if any(self.held(c, s) or not self.lost(c, s) for s in frozen) else NOTHING
        out["results"] = {"held": held, "known": known, "partly": partly}
        # problems
        st, pm = r["problems"], r["pmeta"]
        listed = r["set"] in ("count only", "partly listed", "listed") or pm["letters"] != "missing"
        held = self._problem_level(st, pm["names"], listed)
        would = {k: "all" if st[k] == "all" or k in r["reach"] else st[k] for k in ("statement", "data", "solutions", "package")}
        if "package" in r["reach"]:
            would.update({k: "all" for k in IN_PACKAGE})
        known = self._problem_level(would, pm["names"], listed)
        partly = any(st[k] == "some" for k in ("statement", "data", "solutions", "package")) or (held in ("count", NOTHING) and pm["names"] == "some")
        out["problems"] = {"held": held, "known": known, "partly": partly}
        # website: website > report; where the contest had no website, a report is all there is to hold, and it counts
        # as a report, not as complete (ruling of 2026-12-14)
        no_site = r["website"] == "none"
        webs = by_role(c, "web")
        reports = by_role(c, "report") + [s for s in webs if self.web_kind(c, s) == "hub"]   # a season's hub page is a report
        rep_held = any(self.held(c, s) for s in reports)
        rep_known = rep_held or any(not self.lost(c, s) for s in reports)
        top = lambda has: "report" if has else NOTHING
        held = "website" if r["website"] == "held" else top(rep_held)
        web_known = r["website"] == "held" or any(not self.lost(c, s) for s in webs if self.web_kind(c, s) == "own")
        out["website"] = {"held": held, "known": "website" if web_known else top(rep_known), "partly": False, "no_site": no_site}
        # contest data: what, when, where
        n, d, w = bool(c.get("name")), r["meta"]["date"] == "have", self.where(c)
        unc = set(c.get("unconfirmed") or [])   # a day or place we chose or took from an announcement: never the top level
        held = "complete" if n and d and w == 3 and not unc else "city" if d and w >= 2 else "country" if d and w == 1 else "half" if d or w else NOTHING
        out["data"] = {"held": held, "known": held, "partly": False}
        for key, L in out.items():   # the known level is never below the held one
            ks = level_keys(key)
            if ks.index(L["known"]) > ks.index(L["held"]):
                L["known"] = L["held"]
        return out


# ---- facets: every coverage question in one list ----
# A FACET is one question about a contest with a few answers, best first. Every view (the bars, the
# matrices, the grid) is drawn from this list, so they all mean the same thing.
#   key      the facet's name in page addresses
#   label    what it is called on a page
#   group    the kind of content it belongs to
#   states   its answers, best first
#   good     how many of the first answers count as held (the headline share of the facet)
THREE = ("all", "some", "missing")
HAVE = ("have", "missing", "none")
# Four kinds of content: results, problems, website, contest metadata. Problems come in two groups:
# what the catalogue records about them (problem metadata) and the material we hold.
FACETS = (
    ("results", "results", "Results", tuple(LEVEL_LABEL[k] for k in LEVELS), 1),
    ("list", "problem list", "Problem metadata", SET_STATES, 1),
    *((k, lab, "Problem metadata", THREE, 1) for k, lab in PMETA),
    *((k, lab, "Problems", STATES, 1) for k, _m, lab in COMPONENTS),
    ("website", "website", "Website", WEBSITE, 1),
    *((k, lab, "Contest metadata", HAVE, 1) for k, lab in META),
)
FACET = {f[0]: f for f in FACETS}
_COMP = {k for k, *_ in COMPONENTS}
_PMETA = {k for k, _l in PMETA}
_META = {k for k, _l in META}


def state(r: dict, key: str) -> str:
    """The answer of a coverage record to one facet."""
    if key == "results":
        return LEVEL_LABEL[r["results"]]
    if key == "list":
        return r["set"]
    if key == "website":
        return r["website"]
    if key in _COMP:
        return r["problems"][key]
    if key in _PMETA:
        return r["pmeta"][key]
    return r["meta"][key]


def states(r: dict) -> dict:
    """{facet key: answer} for every facet of a record."""
    return {f[0]: state(r, f[0]) for f in FACETS}


def encode(r: dict) -> str:
    """A record as one digit per facet (the index of its answer), in FACETS order."""
    return "".join(str(f[3].index(state(r, f[0]))) for f in FACETS)


def main() -> int:
    """Print the coverage of the catalogue as it stands (captures as the catalogue points at them;
    the site adds what the archive index knows about each copy)."""
    from collections import Counter
    from catalogue import load_series, load_sets
    series = load_series()
    cov = Coverage(series, load_sets())
    ran = [c for d in series.values() for c in d["contests"] if c.get("status") != "upcoming"]
    recs = [cov.record(c) for c in ran]
    print(f"{len(ran)} contests ran — counted as the catalogue points at copies (`archived:`); the site counts what the archive index "
          "says of each copy, so its numbers differ (build_site.py is the reference)")
    print("results held  ", dict(Counter(r["results"] for r in recs)))
    print("results known ", dict(Counter(r["results_known"] for r in recs)))
    print("frozen        ", dict(Counter(r["frozen"] or "-" for r in recs)), " partial", sum(r["partial"] for r in recs))
    for k, _m, lab in COMPONENTS:
        print(f"{lab:14}", dict(Counter(r["problems"][k] for r in recs)))
    for k, lab in PMETA:
        print(f"{lab:14}", dict(Counter(r["pmeta"][k] for r in recs)))
    print("website       ", dict(Counter(r["website"] for r in recs)))
    for k, lab in META:
        print(f"{lab:14}", dict(Counter(r["meta"][k] for r in recs)))
    for key, lab, _levels in LADDERS:
        cnt = Counter(r["ladder"][key]["held"] for r in recs)
        print(f"ladder {lab:13}", {level_label(key, k): cnt[k] for k in level_keys(key)},
              " can move up", sum(r["ladder"][key]["known"] != r["ladder"][key]["held"] for r in recs),
              " partly above", sum(r["ladder"][key]["partly"] for r in recs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
