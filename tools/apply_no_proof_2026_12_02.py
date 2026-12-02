#!/usr/bin/env python3
"""The three contests held back from the "no proof it ran" move (decision 4), ruled on 2026-12-02.

romania-2020 stays (74 teams of 11 schools in the CMS, subregions that ran, Romanian teams at
seerc-2020) and says that no results are held. morocco-2023 (CMS 7612) and philippines-national-2019
(CMS 4178) go to registry/cms-triage.yaml as `cancelled`. The page cited on morocco-2023 reports the
2021 contest and moves to morocco-2021 as a report. The national contest Morocco did hold in those
two seasons, the MNPC, is entered in registry/non-mainline.yaml (2022 and 2023).
Run once from the contests repo root.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import add_source, dump_series, load_series, normalise_contest  # noqa: E402

TOOL = "apply_no_proof_2026_12_02.py"
UIR = "https://www.uir.ac.ma/en/actualite/mcpc-programming-competition"
series = load_series()


def contests(sid):
    return series[sid]["contests"]


def get(sid, cid):
    return next(c for c in contests(sid) if c["id"] == cid)


# --- romania-2020 stays
c = get("romania", "romania-2020")
c.setdefault("provenance", []).append(
    "kept by the ruling of 2026-12-02 although no results are held: the CMS record 4537 has the date "
    "8-9 May 2021 and 74 teams of 11 schools, and no standings; its subregions ran in December 2020 "
    "(romania-iasi-2020 has ICPC standings); Romanian teams are on the scoreboard of seerc-2020 "
    "(2021-05-23). No result, problem or report of the national contest itself was found")

# --- morocco-2023 leaves; its page goes to morocco-2021
m21 = get("morocco", "morocco-2021")
m23 = get("morocco", "morocco-2023")
assert [s["url"] for s in m23.get("sources", [])] == [UIR]
s, new = add_source(m21, UIR, "report")
assert new
m21.setdefault("provenance", []).append(
    f"report {UIR} moved here from morocco-2023 (ruling 2026-12-02): the page reports the contest "
    "of the weekend of 16 and 17 October 2021")
m21["next"] = m23["next"]
series["morocco"]["contests"] = [c for c in contests("morocco") if c["id"] != "morocco-2023"]
i = next(k for k, c in enumerate(contests("morocco")) if c["id"] == "morocco-2021")
contests("morocco")[i] = normalise_contest(m21)

# --- philippines-national-2019 leaves
p17 = get("philippines-national", "philippines-national-2017")
assert p17.get("next") == "philippines-national-2019"
p19 = get("philippines-national", "philippines-national-2019")
if p19.get("next"):
    p17["next"] = p19["next"]
else:
    p17.pop("next")
series["philippines-national"]["contests"] = [
    c for c in contests("philippines-national") if c["id"] != "philippines-national-2019"]

for sid in ("romania", "morocco", "philippines-national"):
    dump_series(sid, series[sid], TOOL)

(ROOT / "problemsets" / "morocco-2023.yaml").unlink()

# --- triage rows (text edit: the file is hand-formatted)
p = ROOT / "registry" / "cms-triage.yaml"
t = p.read_text()
old22 = ('  short_name: morocco-2022\n  name: "The 2022 ICPC Moroccan Collegiate Programming Contest"\n'
         '  reason_note: "ruling 2026-11-24: no proof it ran. 0 teams and no date in the CMS; no results or '
         'other trace found (data scan 2026-11-23, question 16)"\n')
assert t.count(old22) == 1
new22 = old22.replace(
    '(data scan 2026-11-23, question 16)"',
    '(data scan 2026-11-23, question 16). Found 2026-12-02: the national contest held that season was '
    'the MNPC of 15 October 2022 (registry/non-mainline.yaml, morocco-mnpc-2022); no Moroccan team is '
    'in the standings of acpc-2022"')
rows = (
    '- cms_id: 7612\n  reason: cancelled\n  short_name: morocco-2023\n'
    '  name: "The 2023 ICPC Moroccan Collegiate Programming Contest"\n'
    '  reason_note: "ruling 2026-12-02: no proof it ran. 0 teams and no date in the CMS; the one page '
    'cited reports the 2021 contest; no Moroccan team is in the standings of acpc-2023. The national '
    'contest held that season was the MNPC of 23-24 February 2024 (registry/non-mainline.yaml, '
    'morocco-mnpc-2023)"\n'
    '- cms_id: 4178\n  reason: cancelled\n  short_name: philippines-national-2019\n'
    '  name: "The 2019 ICPC Philippines National Programming Contest"\n  date: \'2020-01-25\'\n'
    '  reason_note: "ruling 2026-12-02: no proof it ran. 0 teams in the CMS (one site entry: online, '
    '2019-11-30, Ateneo de Manila); its website asks for a sign-in; no announcement, result or problem '
    'found. The Davao Region contest of 2020 (CMS 4297) is filed under it in the CMS"\n')
assert "cms_id: 7612\n" not in t and "cms_id: 4178\n" not in t
p.write_text(t.replace(old22, new22 + rows))

# --- the MNPC, outside the hierarchy
REASON = ("outside the advancement hierarchy (ruling 2026-12-02: the Moroccan National Programming "
          "Contest of the Moroccan Association for Computing Sciences, held in the two seasons whose "
          "MCPC records in the CMS are empty; no page read calls it an ICPC contest or says a team "
          "advances from it, and no Moroccan team is in the standings of {acpc})")
nm = ROOT / "registry" / "non-mainline.yaml"
t = nm.read_text()
assert "morocco-mnpc-" not in t and t.endswith("\n")
t += f"""- id: morocco-mnpc-2022
  name: 2022 Moroccan National Programming Contest
  date: '2022-10-15'
  cms_ids: []
  next: morocco-mnpc-2023
  sources:
  - url: https://www.youtube.com/watch?v=HPwIpXFM0GI
    roles:
    - report
    note: 'the host''s video of the contest (1337, uploaded 2022-10-16); its description gives the day,
      the place (the 1337 campus, Khouribga) and the first six teams; read 2026-12-02'
  reason: '{REASON.format(acpc="acpc-2022")}'
- id: morocco-mnpc-2023
  name: 2023 Moroccan National Programming Contest
  date: '2024-02-24'
  cms_ids: []
  next: null
  sources:
  - url: https://aui.ma/news/aui-students-winners-of-the-2024-moroccan-national-programming-contest
    roles:
    - report
    url_state: live
    url_checked: '2026-12-02'
    note: 'Al Akhawayn University''s news item of 2024-02-29: finals of 23 and 24 February 2024 at UM6P,
      Benguerir; 59 teams of 45 institutions in 21 cities; the first three teams with their solved
      counts (7, 7 and 6 of 12). The university calls it the 2024 contest, the organisers MNPC 2023'
  reason: '{REASON.format(acpc="acpc-2023")}'
"""
nm.write_text(t)
print("done")
