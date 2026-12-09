#!/usr/bin/env python3
"""The Vitória site's extra contest of 2022 is a contest of its own (ruling of 2026-12-09, "Agreed").

The first phase of the Maratona ran on 8 October 2022. For the Vitória site the organisers then held a
new contest on 19 November 2022, online, with twelve problems reused from the Maratona de Programação da
Escola Regional de Informática do Rio de Janeiro (ERI-RJ) of 2011, and gave its champion a place in the
final (https://maratona.sbc.org.br/hist/2022/primfase22/). Another date, another problem set and a
scoreboard of its own: a round with its own set is a contest (rulings 2026-11-24, 2026-12-06), so:
  - the contest brazil-first-phase-vitoria-2022 enters the catalogue (new series brazil-first-phase-vitoria),
    parent brazil-2022;
  - its scoreboard, filed under brazil-first-phase-2022, moves there with its copy and its description;
  - its twelve problems become the set brazil-first-phase-vitoria-2022, with the titles of the published
    problem set (vitoria2022-report/extramaratona.pdf, read 2026-12-09).
Idempotent. Run build_resources.py afterwards.
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from content_check_pack import norm_key  # noqa: E402
from describe_apply import Lit, _Dumper  # noqa: E402
from mine_judge_links import dump_set, pid  # noqa: E402

TOOL = "add_brazil_first_phase_vitoria_2022_2026_12_09.py"
OLD, NEW, SER, OSER = "brazil-first-phase-2022", "brazil-first-phase-vitoria-2022", "brazil-first-phase-vitoria", "brazil-first-phase"
PAGE = "https://maratona.sbc.org.br/hist/2022/primfase22/"
URL = PAGE + "vitoria2022-report/Score.html"
CAP = "20261023-live-b8c37d4f"
TITLES = ["Pique Esconde", "Concatenação de Strings", "Cada um no seu quadrado", "Os últimos serão os primeiros",
          "Hora do rush", "Caminho de Bêbado", "Arquipélago", "O Jogo", "Soma de números consecutivos",
          "Loteria Falha", "Centros de Distribuição Gêmeos", "Soma de quantidade prima de primos consecutivos"]


def main() -> int:
    series = cat.load_series()
    old = next(c for c in series[OSER]["contests"] if c["id"] == OLD)
    src = next((s for s in old.get("sources") or [] if norm_key(s["url"]) == norm_key(URL)), None)
    if SER not in series:
        if src is None:
            src = {"url": URL, "roles": ["scoreboard"]}
        src = {k: v for k, v in src.items() if k != "note"}
        if src.get("archived"):
            src["archived"] = [p.replace(f"{OSER}/{OLD}/", f"{SER}/{NEW}/", 1) for p in src["archived"]]
        src["note"] = (f"was filed under {OLD}; the page is headed 'Brazilian Sub-Regional 2022 - Extra Vitória Site' "
                       "(moved 2026-12-09)")
        page = {"url": PAGE, "roles": ["web"], "scope": "the section on the extra contest in Vitória",
                "note": "the first phase's page; it says when and why the extra contest was held and links its documents"}
        doc = {"series": {"id": SER, "name": "ICPC Brazil Sub-Regional (Primeira Fase), extra contest of the Vitória site",
                          "tier": "subregional", "region": "Latin America", "naming": "season-start"},
               "contests": [{
                   "id": NEW, "season": 2023, "name": "Brazilian Sub-Regional 2022 - Extra Vitória Site",
                   "date": "2022-11-19", "location": "Vitória, ES, Brazil (online)",
                   "sites": [{"location": "br-vitoria", "name": "ES, Vitória", "type": "online"}],
                   "parent": "brazil-2022", "sources": [page, src],
                   "problems": {"set": NEW},
                   "provenance": [
                       "ran: its final scoreboard is held, headed 'Brazilian Sub-Regional 2022 - Extra Vitória Site', "
                       f"12 teams ({URL})",
                       "date, medium and purpose from the first phase's page: 'A primeira fase em Vitória, ES ocorreu em "
                       "19 de novembro, online', a new contest giving 'uma vaga para o campeão da sede', with the problems "
                       f"of the ERI-RJ contest of 2011 ({PAGE}); the problem set's cover reads 'Prova extra – Vitória, "
                       "Espírito Santo, 19 de Novembro de 2022'; no CMS record",
                       "a contest of its own by Fredrik's ruling of 2026-12-09 (another date and another problem set "
                       f"than {OLD})",
                   ]}]}
        cat.dump_series(SER, doc, TOOL)
        print(f"{NEW} added in the new series {SER}")
    if any(norm_key(s["url"]) == norm_key(URL) for s in old.get("sources") or []):
        old["sources"] = [s for s in old["sources"] if norm_key(s["url"]) != norm_key(URL)]
        old.setdefault("provenance", []).append(
            f"{URL} is no longer a source (2026-12-09): it is the scoreboard of the Vitória site's extra contest of "
            f"19 November 2022, now {NEW}")
        cat.dump_series(OSER, series[OSER], TOOL)
        rp = ROOT / "data" / "removed-sources.json"
        r = json.loads(rp.read_text())
        r.setdefault(OLD, [])
        if URL not in r[OLD]:
            r[OLD].append(URL)
        rp.write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n")
        print(f"{OLD}: the source left")
    f = ROOT / "problemsets" / f"{NEW}.yaml"
    if not f.exists():
        probs, letters = [], {}
        for n, name in enumerate(TITLES):
            L = "ABCDEFGHIJKL"[n]
            p = {"id": pid(None, NEW, L, name), "name": name}
            probs.append(p)
            letters[L] = p["id"]
        f.write_text(dump_set({"id": NEW, "repo": f"icpc-problem-archive/{NEW}", "count": 12, "statement": "full",
                               "data": "full", "solutions": "none", "package": "none",
                               "contests": [{"contest": NEW, "letters": letters}], "problems": probs,
                               "provenance": [f"problem names read from the published problem set {PAGE}vitoria2022-report/"
                                              f"extramaratona.pdf; the problems are those of the ERI-RJ contest of 2011, "
                                              f"adapted, as the first phase's page says ({TOOL}, 2026-12-09)"]}))
        print(f"{NEW}: 12 problems listed")
    # the copy
    ip = ARCH / "index.json"
    od, nd = ARCH / OSER / OLD / "scoreboard" / CAP, ARCH / SER / NEW / "scoreboard" / CAP
    if od.exists() and not nd.exists():
        idx = json.loads(ip.read_text())
        nd.parent.mkdir(parents=True, exist_ok=True)
        od.rename(nd)
        mf = nd / "manifest.json"
        if mf.exists():
            m = json.loads(mf.read_text())
            m["contest"] = NEW
            m["moved_from"] = f"{OSER}/{OLD}/scoreboard/{CAP} (2026-12-09: the Vitória extra contest's scoreboard)"
            mf.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
        for c in idx["captures"]:
            if c["path"].startswith(f"{OSER}/{OLD}/scoreboard/{CAP}/"):
                c["path"] = c["path"].replace(f"{OSER}/{OLD}/", f"{SER}/{NEW}/", 1)
                c["contest"] = NEW
        ip.write_text(json.dumps(idx, indent=1, ensure_ascii=False))
        print("copy moved")
    # its description
    D = ROOT / "data" / "source-descriptions"
    of, nf = D / OSER / f"{OLD}.yaml", D / SER / f"{NEW}.yaml"
    if of.exists() and not nf.exists():
        d = yaml.safe_load(of.read_text())
        mine = [e for e in d["sources"] if norm_key(e["url"]) == norm_key(URL)]
        if mine:
            head = of.read_text().split("\n", 1)[0] + "\n"
            for e in mine:
                e["copy"] = e["copy"].replace(f"{OSER}/{OLD}/", f"{SER}/{NEW}/", 1)
            d["sources"] = [e for e in d["sources"] if e not in mine]
            for doc, path in ((d, of), ({"contest": NEW, "sources": mine}, nf)):
                for e in doc["sources"]:
                    e["description"] = Lit(e["description"])
                path.parent.mkdir(exist_ok=True)
                path.write_text(head + yaml.dump(doc, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=10000))
            print("description moved")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
