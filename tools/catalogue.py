#!/usr/bin/env python3
"""Catalogue access helpers: the `sources:` model (DEFINITIONS.md, Resources).

A contest's addresses live in one list, `sources:`, each entry one URL with the
roles it serves:

    sources:
    - url: http://www.cs.colorado.edu/users/kena/acmpc/results.html
      roles: [scoreboard, problemset]
      contains: [statement, data]  # problemset/problem sources: what the document holds (CONTAINS)
      as_of: '20040117'            # optional: the content meant is what the address served then
      judge: baekjoon              # the source is on this online judge (judges.yaml)
      archived: [rmc/rmc-2000/scoreboard/2026-09-07-.../page.html]   # every capture of this address
      url_state: dead              # health of the address at url_checked
      url_checked: '2026-11-02'
      note: ...
    none: [teams]                  # roles confirmed to have no source

Absence of a role in both `sources` and `none` means "not yet researched".
Every tool reads the catalogue through these helpers so the shape lives in one place.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from resources import norm_key  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

ROLES = ("web", "scoreboard", "frozen_scoreboard", "standings", "rankings", "winners",
         "teams", "problemset", "problem", "editorial", "report")
RESULT_ROLES = ("scoreboard", "frozen_scoreboard", "standings", "rankings", "winners")
# The results ladder (2026-11-15): what we know of how a contest ended, best first. A contest has
# ONE level, the highest it reaches. A frozen scoreboard is not on it: it says how things stood at
# the freeze, not how they ended, so it is kept beside the level, not as one.
RESULT_LADDER = ("scoreboard", "standings", "rankings", "winners", "teams")
# What a `problemset` or `problem` source holds (`contains:`). `package` implies statement, data
# and solutions; `names` is the list of problem names and nothing more.
CONTAINS = ("names", "statement", "data", "solutions", "package")
# a standings page of the ICPC CMS. It has no role of its own: it is a standings, rankings or
# teams source like any other, and that it is the CMS is read off its address.
CMS_STANDINGS = re.compile(r"^https?://icpc\.global/regionals/finder/[^/?#]+/standings/?$", re.I)
RANK = {r: i for i, r in enumerate(ROLES)}
HEADER = "# Maintained in-repo; last bulk edit: tools/{tool}.\n"


class Dumper(yaml.SafeDumper):
    pass


Dumper.add_representer(type(None), lambda d, v: d.represent_scalar("tag:yaml.org,2002:null", "null"))


def load_series() -> dict[str, dict]:
    """{series id: document} for every series/*.yaml, sorted by id."""
    return {f.stem: yaml.safe_load(f.read_text()) for f in sorted((ROOT / "series").glob("*.yaml"))}


def load_contests() -> dict[str, dict]:
    """{contest id: entry}; each entry gets `_series` set to its series id."""
    out = {}
    for sid, doc in load_series().items():
        for c in doc["contests"]:
            c["_series"] = sid
            out[c["id"]] = c
    return out


def load_sets() -> dict[str, dict]:
    """{set id: document} for every problemsets/<set-id>.yaml (DEFINITIONS.md, Problems)."""
    pdir = ROOT / "problemsets"
    if not pdir.exists():
        return {}
    return {f.stem: yaml.safe_load(f.read_text()) for f in sorted(pdir.glob("*.yaml"))}


def load_judges() -> dict[str, dict]:
    """{judge id: entry} from judges.yaml, the registry of online judges."""
    p = ROOT / "judges.yaml"
    if not p.exists():
        return {}
    return {j["id"]: j for j in (yaml.safe_load(p.read_text()) or {}).get("judges") or []}


def load_locations() -> dict[str, dict]:
    """{node id: node} from locations.yaml, the one location tree (DEFINITIONS.md, Locations)."""
    p = ROOT / "locations.yaml"
    if not p.exists():
        return {}
    return {n["id"]: n for n in (yaml.safe_load(p.read_text()) or {}).get("locations") or []}


def location_chain(nodes: dict[str, dict], lid: str) -> list[dict]:
    """[node, its parent, ..., country] for a location id; [] when the id is unknown."""
    out, seen = [], set()
    while lid and lid in nodes and lid not in seen:
        seen.add(lid)
        out.append(nodes[lid])
        lid = nodes[lid].get("parent")
    return out


def load_non_mainline() -> list[dict]:
    """The registry of real contests outside the hierarchy (registry/non-mainline.yaml)."""
    p = ROOT / "registry" / "non-mainline.yaml"
    if not p.exists():
        return []
    return (yaml.safe_load(p.read_text()) or {}).get("non_mainline_contests") or []


def set_kind_count(doc: dict, kind: str) -> int:
    """How many problems of a set have material of `kind` (statement/data/solutions/package):
    the set's count for `full`, the recorded number for `partial`, 0 otherwise."""
    st = doc.get(kind)
    cnt = doc.get("count") or len(doc.get("problems") or [])
    if st == "full":
        return cnt
    if st == "partial":
        return (doc.get("counts") or {}).get(kind) or 0
    return 0


def set_id_of(c: dict) -> str | None:
    """The id of the problem set a contest used (`problems: {set: ...}`), or None."""
    return (c.get("problems") or {}).get("set")


def set_of(c: dict, sets: dict[str, dict]) -> dict | None:
    """The problem-set document a contest used, looked up in `sets` (load_sets())."""
    sid = set_id_of(c)
    return sets.get(sid) if sid else None


def set_divisions(doc: dict, cid: str) -> dict[str, dict[str, str]]:
    """{division: {letter: problem id}} for a contest whose divisions had problem sets of their own
    ({} for a contest with one lettering)."""
    for m in doc.get("contests") or []:
        if m.get("contest") == cid:
            return m.get("divisions") or {}
    return {}


def division_labels(divs: dict[str, dict[str, str]]) -> dict[str, str]:
    """One label per problem of a contest with divisions: its letter in each division, in the
    divisions' order, "A/N"; "–" where the problem was not in that division. One division: its letter."""
    key = lambda t: (len(t[0]), t[0])  # noqa: E731
    invs = [{pid: L for L, pid in lm.items()} for lm in divs.values()]
    pids: list[str] = []
    for lm in divs.values():
        pids += [pid for _L, pid in sorted(lm.items(), key=key) if pid not in pids]
    return {"/".join(inv.get(pid, "–") for inv in invs): pid for pid in pids}


def set_letters(doc: dict, cid: str) -> dict[str, str]:
    """{letter: problem id} as used by contest `cid` in set `doc` ({} when unknown). For a contest
    with divisions the "letter" is the label of division_labels()."""
    for m in doc.get("contests") or []:
        if m.get("contest") == cid:
            return division_labels(m["divisions"]) if m.get("divisions") else (m.get("letters") or {})
    return {}


def dump_series(sid: str, doc: dict, tool: str) -> None:
    body = yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100)
    (ROOT / "series" / f"{sid}.yaml").write_text(HEADER.format(tool=tool) + body)


def sources(c: dict) -> list[dict]:
    return c.get("sources") or []


def by_role(c: dict, role: str) -> list[dict]:
    return [s for s in sources(c) if role in s["roles"]]


def has_role(c: dict, role: str) -> bool:
    return any(role in s["roles"] for s in sources(c))


def is_usenet(url: str) -> bool:
    """Is this address a Usenet message, named by its Message-ID (news:<id>)? It has no web address:
    nothing fetches it, the Wayback Machine has no snapshot of it; the copy we hold comes from a
    newsgroup archive (archive/tools/usenet_from_mbox.py). Ruling of 2026-12-08."""
    return (url or "").lower().startswith("news:")


def is_cms(s: dict) -> bool:
    """Is this source a standings page of the ICPC CMS?"""
    return bool(CMS_STANDINGS.match(s["url"]))


def cms_sources(c: dict) -> list[dict]:
    return [s for s in sources(c) if is_cms(s)]


def judge_sources(c: dict) -> list[dict]:
    """The sources of `c` that are on an online judge (`judge: <id>`)."""
    return [s for s in sources(c) if s.get("judge")]


def source_kind(s: dict) -> str:
    """The archive's artifact kind for a source: its primary role, or `judge-<judge>` for a
    problem set or problem that is on an online judge."""
    r = primary_role(s)
    return f"judge-{s['judge']}" if r in ("problemset", "problem") and s.get("judge") else r


def researched(c: dict, role: str) -> bool:
    """A role is researched when it has a source or is listed under `none`."""
    return has_role(c, role) or role in (c.get("none") or [])


def primary_role(s: dict) -> str:
    return min(s["roles"], key=lambda r: RANK[r])


def best_result(c: dict) -> tuple[str, list[dict]] | None:
    """(level, sources) for the highest level of the results ladder present, else None."""
    for role in RESULT_LADDER:
        lst = by_role(c, role)
        if lst:
            return role, lst
    return None


def find_source(c: dict, url: str, as_of: str | None = None) -> dict | None:
    """The contest's source at `url`; with `as_of`, the one meant at that time (a contest may cite one
    address at two times, ruling of 2026-12-05), else the first."""
    k = norm_key(url)
    hits = [s for s in sources(c) if norm_key(s["url"]) == k]
    if as_of:
        return next((s for s in hits if str(s.get("as_of")) == str(as_of)), None)
    return hits[0] if hits else None


def add_source(c: dict, url: str, role: str, **fields) -> tuple[dict, bool]:
    """Add `role` at `url`, merging into an existing source of the same address.
    Returns (source, changed). Extra fields (as_of, note, judge, ...) are set only
    when the source does not already carry them."""
    s = find_source(c, url)
    changed = False
    if s is None:
        s = {"url": url, "roles": [role]}
        for k, v in fields.items():
            if v not in (None, "", []):
                s[k] = v
        c.setdefault("sources", []).append(s)
        sort_sources(c)
        changed = True
    else:
        if role not in s["roles"]:
            s["roles"].append(role)
            s["roles"].sort(key=lambda r: RANK[r])
            changed = True
        for k, v in fields.items():
            if k not in s and v not in (None, "", []):
                s[k] = v
                changed = True
    none = c.get("none")
    if none and role in none:
        none.remove(role)
        if not none:
            del c["none"]
        changed = True
    return s, changed


def archived(s: dict) -> list[str]:
    """Capture references of a source (always a list; tolerates a legacy scalar)."""
    a = s.get("archived")
    return [] if not a else (a if isinstance(a, list) else [a])


def add_archived(s: dict, path: str) -> bool:
    lst = archived(s)
    if path in lst:
        return False
    s["archived"] = lst + [path]
    return True


def sort_sources(c: dict) -> None:
    """Stable order: by the primary role's rank, then by original position."""
    lst = c.get("sources")
    if lst:
        lst.sort(key=lambda s: RANK[primary_role(s)])


_MOVED: dict[str, str] | None = None


def moved_hosts() -> dict[str, str]:
    """hosts.yaml: host -> the host its site moved to (ruling of 2026-12-02). The catalogue keeps the
    address a contest published; this is the one table the tools read the present host from
    (archive/tools/capture_urls.py reads the same file)."""
    global _MOVED
    if _MOVED is None:
        p = ROOT / "hosts.yaml"
        _MOVED = {m["from"].lower(): m["to"].lower() for m in (yaml.safe_load(p.read_text()) or {}).get("moved") or []} if p.exists() else {}
    return _MOVED


def now_at(url: str) -> str | None:
    """The address on the host its site moved to, or None when the host has not moved."""
    m = re.match(r"(?i)^(https?://)(www\.)?([^/:?#]+)(.*)$", url)
    to = moved_hosts().get(m.group(3).lower()) if m else None
    return f"https://{to}{m.group(4)}" if to else None


def normalise_source(s: dict) -> dict:
    """Canonical key order for a source mapping."""
    order = ("url", "roles", "problem", "scope", "field", "contains", "judge", "as_of", "archived", "fetched",
             "held_in", "url_state", "url_checked", "lost", "note")
    out = {k: s[k] for k in order if k in s}
    for k in s:
        if k not in out:
            out[k] = s[k]
    return out


CONTEST_KEY_ORDER = ("id", "status", "season", "name", "date", "location", "venue", "cms_ids",
                     "sites", "parent", "next", "subset_of", "sources", "none", "problems",
                     "provenance", "notes", "reason")


def normalise_contest(c: dict) -> dict:
    out = {k: c[k] for k in CONTEST_KEY_ORDER if k in c}
    for k in c:
        if k not in out and not k.startswith("_"):
            out[k] = c[k]
    if "sources" in out:
        out["sources"] = [normalise_source(s) for s in out["sources"]]
    return out
