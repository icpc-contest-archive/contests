#!/usr/bin/env python3
"""Drop the CMS's administrative site entries from every contest; keep a place only where a document confirms it.

Rulings of Fredrik, 2026-12-12: "We store locations, we don't care about administrative sites at all." For the contests
whose only place information is administrative entries (option B): "keep the city as a physical site only where
something independent confirms it (a document we hold — a subregion page, a standings or statement header, a report —
or a reasoned check against neighbouring editions); drop the rest. Nothing unconfirmed survives as a fact."

`type: administrative` marked the CMS's bookkeeping groups ("Administrative Site Location", staff, guests, hidden teams,
registration groups) and CMS host groups typed administrative (DEFINITIONS.md, Locations). They go, all of them. A CMS
group is a clone of the previous edition's (central-russia-2019's said Rybinsk, it was held in Yaroslavl; every World
Finals 2019-2027 said Beijing), and the free-text `location` mostly repeats the CMS group names: neither is evidence.

What the tool does, per contest:
  * removes every `type: administrative` entry (the removed entries are kept verbatim in the record below);
  * for a contest whose only sites were administrative entries and at least one of them had a location, it reads the
    table CONFIRMED (every such contest was looked at, 2026-12-12): where a document confirms the place, the place
    becomes a physical site `{location: <node>}` (the institution when the document names it, else the city; every
    place the document names) — or `{type: online, location?}` where the document says the contest ran online — and
    the contest gets ONE provenance line "location <place> confirmed by <evidence> (administrative CMS groups dropped;
    Fredrik, 2026-12-12)". DROPPED lists the others with the reason the place is wanted. No CMS group name is kept on a
    confirmed site: every one of them names the contest, a division or a team group, nothing more than the node's name.
  * plain removals get no provenance line.
Evidence that counts (ruling): a document we hold for that contest naming the city or venue (a copy in the archive:
a website or subregion page, a standings or statement header, a report), or a reasoned check against neighbouring
editions of the same series (said so in the evidence). Seasons 2020 and 2021 (the pandemic): a header or announcement
naming the host city does not say that teams sat there, and many contests of those seasons ran online; such a contest
is kept only where a document says how it ran. Three NAC editions are confirmed by a post-contest news report found on
the web (2026-12-12); its address is added as a `report` source (ADD).

New location nodes: NEW (institution under its city; a new city with its GeoNames id; unique aliases; tree order as in
tools/apply_facts_run7_2026_12_11.py).

Record: data/administrative-sites-removed-2026-12-12.json — per contest the removed entries verbatim, its group, and for
the contests that had only administrative entries with a location whether the place was confirmed (and how) or dropped
("place wanted"). A second run merges into it and changes nothing.

Concurrency: a series file (or locations.yaml) with uncommitted changes (git status) is not written; its contests are
listed as skipped and a later run picks them up. Before writing, the sha256 of every file the run writes is recorded in
/tmp/admin-written.json ("before"; "after" is added once written).

Usage: python3 tools/drop_administrative_sites_2026_12_12.py [--write]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from catalogue import Dumper, add_source, dump_series, load_locations, load_series  # noqa: E402

TOOL = "drop_administrative_sites_2026_12_12.py"
RULING = "administrative CMS groups dropped; Fredrik, 2026-12-12"
RECORD = ROOT / "data" / "administrative-sites-removed-2026-12-12.json"
WRITTEN = Path("/tmp/admin-written.json")

NEW = [  # (id, name, type, parent, geonameid, aliases)
    ("ru-dolgoprudnyy", "Dolgoprudnyy", "city", "ru", 565614, ["Dolgoprudny", "Долгопрудный"]),
    ("ru-dolgoprudnyy-mipt", "Moscow Institute of Physics and Technology", "institution", "ru-dolgoprudnyy", None,
     ["MIPT", "Moscow IPT"]),
    ("ge-tbilisi-ibsu", "International Black Sea University", "institution", "ge-tbilisi", None, ["IBSU"]),
    ("cn-xian-nwpu", "Northwestern Polytechnical University", "institution", "cn-xian", None, ["NWPU"]),
]

# Copies of the Northern Eurasia subregion pages (neerc.ifmo.ru/subregions/<name>.html) the table cites:
# "<page>|<Wayback time>" -> (address, archive path). Each copy gives the subregion's host city and university and a
# sentence on the edition of its time ("took place in X on <day>" after it, "will take place" before it).
SUB = {
    "armenia|20081022204336": ("http://neerc.ifmo.ru/subregions/armenia.html", "armenia/armenia-2008/website/2026-12-04-wayback-4cddbae2/files/c64929fd7c8237ec.html"),
    "armenia|20100402045747": ("https://neerc.ifmo.ru/subregions/armenia.html", "armenia/armenia-2009/website/2026-12-04-wayback-978f135c/files/e3499f2cf140721a.html"),
    "armenia|20111114181330": ("https://neerc.ifmo.ru/subregions/armenia.html", "armenia/armenia-2011/website/2026-12-04-wayback-9a5aad91/files/e3499f2cf140721a.html"),
    "armenia|20140406203414": ("https://neerc.ifmo.ru/subregions/armenia.html", "armenia/armenia-2013/website/2026-12-04-wayback-1ed7a8e5/files/e3499f2cf140721a.html"),
    "armenia|20160318032356": ("https://neerc.ifmo.ru/subregions/armenia.html", "armenia/armenia-2015/website/2026-12-04-wayback-78a35b85/files/e3499f2cf140721a.html"),
    "armenia|20161109202706": ("https://neerc.ifmo.ru/subregions/armenia.html", "armenia/armenia-2016/website/2026-12-04-wayback-0bae6d07/files/e3499f2cf140721a.html"),
    "armenia|20181211191045": ("https://neerc.ifmo.ru/subregions/armenia.html", "armenia/armenia-2018/website/2026-12-04-wayback-a20fc465/files/e3499f2cf140721a.html"),
    "azerbaijan|20071124014752": ("http://neerc.ifmo.ru/subregions/azerbaijan.html", "azerbaijan/azerbaijan-2007/website/2026-12-04-wayback-fc426432/files/c6846250f1e7da4f.html"),
    "azerbaijan|20100402045807": ("https://neerc.ifmo.ru/subregions/azerbaijan.html", "azerbaijan/azerbaijan-2009/website/2026-12-04-wayback-002810f9/files/32c10e8c6a0d4d38.html"),
    "azerbaijan|20111114181335": ("https://neerc.ifmo.ru/subregions/azerbaijan.html", "azerbaijan/azerbaijan-2011/website/2026-12-04-wayback-eb5b2046/files/32c10e8c6a0d4d38.html"),
    "central|20100402045831": ("https://neerc.ifmo.ru/subregions/central.html", "central-russia/central-russia-2009/website/2026-12-04-wayback-e9260ecf/files/d14ee29a17103b6a.html"),
    "central|20111107230007": ("https://neerc.ifmo.ru/subregions/central.html", "central-russia/central-russia-2011/website/2026-12-04-wayback-49764ecb/files/d14ee29a17103b6a.html"),
    "central|20140406210905": ("https://neerc.ifmo.ru/subregions/central.html", "central-russia/central-russia-2013/website/2026-12-04-wayback-2560c96a/files/d14ee29a17103b6a.html"),
    "central|20141027213052": ("https://neerc.ifmo.ru/subregions/central.html", "central-russia/central-russia-2014/website/2026-12-04-wayback-dfcb7d86/files/d14ee29a17103b6a.html"),
    "central|20160318063718": ("https://neerc.ifmo.ru/subregions/central.html", "central-russia/central-russia-2015/website/2026-12-04-wayback-9d0dd063/files/d14ee29a17103b6a.html"),
    "central|20161029173953": ("https://neerc.ifmo.ru/subregions/central.html", "central-russia/central-russia-2016/website/2026-12-04-wayback-8b3042b1/files/d14ee29a17103b6a.html"),
    "central|20181211080444": ("http://neerc.ifmo.ru/subregions/central.html", "central-russia/central-russia-2018/website/2026-12-04-wayback-f322d1e2/files/71b210a438287c36.html"),
    "central|20230129195452": ("https://nerc.itmo.ru/subregions/central.html", "central-russia/central-russia-2022/website/2026-12-04-wayback-3d834efb/files/ed9e74f05e5edea1.html"),
    "far-eastern|20071123064916": ("https://neerc.ifmo.ru/subregions/far-eastern.html", "far-east-russia/far-east-russia-2007/website/2026-12-04-wayback-c1333d0a/files/af776481e54627bc.html"),
    "far-eastern|20090926050612": ("https://neerc.ifmo.ru/subregions/far-eastern.html", "far-east-russia/far-east-russia-2009/website/2026-12-04-wayback-42f7dc57/files/af776481e54627bc.html"),
    "far-eastern|20111107230017": ("https://neerc.ifmo.ru/subregions/far-eastern.html", "far-east-russia/far-east-russia-2011/website/2026-12-04-wayback-7d84b41c/files/af776481e54627bc.html"),
    "far-eastern|20140406204635": ("https://neerc.ifmo.ru/subregions/far-eastern.html", "far-east-russia/far-east-russia-2013/website/2026-12-04-wayback-e5055a27/files/af776481e54627bc.html"),
    "far-eastern|20160318003233": ("https://neerc.ifmo.ru/subregions/far-eastern.html", "far-east-russia/far-east-russia-2015/website/2026-12-04-wayback-46f183d4/files/af776481e54627bc.html"),
    "far-eastern|20170827122923": ("https://neerc.ifmo.ru/subregions/far-eastern.html", "far-east-russia/far-east-russia-2016/website/2026-12-04-wayback-e90be88a/files/af776481e54627bc.html"),
    "georgia|20071124014812": ("https://neerc.ifmo.ru/subregions/georgia.html", "georgia/georgia-2007/website/2026-12-04-wayback-ac4fcaa2/files/2e2e823f60bf9c59.html"),
    "georgia|20100402045302": ("https://neerc.ifmo.ru/subregions/georgia.html", "georgia/georgia-2009/website/2026-12-04-wayback-6823aebf/files/2e2e823f60bf9c59.html"),
    "georgia|20111114181345": ("https://neerc.ifmo.ru/subregions/georgia.html", "georgia/georgia-2011/website/2026-12-04-wayback-b54b0e4f/files/2e2e823f60bf9c59.html"),
    "georgia|20131211230523": ("https://neerc.ifmo.ru/subregions/georgia.html", "georgia/georgia-2013/website/2026-12-04-wayback-6d5e702a/files/2e2e823f60bf9c59.html"),
    "georgia|20141229115435": ("https://neerc.ifmo.ru/subregions/georgia.html", "georgia/georgia-2014/website/2026-12-04-wayback-d506a9ff/files/2e2e823f60bf9c59.html"),
    "georgia|20161109204644": ("https://neerc.ifmo.ru/subregions/georgia.html", "georgia/georgia-2016/website/2026-12-04-wayback-b4d519b7/files/2e2e823f60bf9c59.html"),
    "georgia|20191101193950": ("https://neerc.ifmo.ru/subregions/georgia.html", "georgia/georgia-2019/website/2026-12-04-wayback-37cdc041/files/2e2e823f60bf9c59.html"),
    "kazakhstan|20070121102259": ("https://neerc.ifmo.ru/subregions/kazakhstan.html", "kazakhstan/kazakhstan-2006/website/2026-12-08-wayback-249bc462/files/a1b030970ef4035e.html"),
    "kazakhstan|20100402045453": ("https://neerc.ifmo.ru/subregions/kazakhstan.html", "kazakhstan/kazakhstan-2009/website/2026-12-08-wayback-0b6c4aef/files/a1b030970ef4035e.html"),
    "kazakhstan|20111114181350": ("https://neerc.ifmo.ru/subregions/kazakhstan.html", "kazakhstan/kazakhstan-2011/website/2026-12-08-wayback-3d1ba256/files/a1b030970ef4035e.html"),
    "kazakhstan|20141229031618": ("https://neerc.ifmo.ru/subregions/kazakhstan.html", "kazakhstan/kazakhstan-2014/website/2026-12-08-wayback-4e75e2a1/files/a1b030970ef4035e.html"),
    "kazakhstan|20161109205645": ("https://neerc.ifmo.ru/subregions/kazakhstan.html", "kazakhstan/kazakhstan-2016/website/2026-12-08-wayback-a17ccb1b/files/a1b030970ef4035e.html"),
    "kazakhstan|20181216141208": ("https://neerc.ifmo.ru/subregions/kazakhstan.html", "kazakhstan/kazakhstan-2018/website/2026-12-08-wayback-be479044/files/a1b030970ef4035e.html"),
    "kazakhstan|20191025232113": ("https://neerc.ifmo.ru/subregions/kazakhstan.html", "kazakhstan/kazakhstan-2019/website/2026-12-08-wayback-a180fa42/files/a1b030970ef4035e.html"),
    "moscow|20100402045838": ("http://neerc.ifmo.ru/subregions/moscow.html", "moscow/moscow-2009/website/2026-12-12-wayback-bb505b16/files/13420a0bb1c2b3e0.html"),
    "moscow|20111107230022": ("https://neerc.ifmo.ru/subregions/moscow.html", "moscow/moscow-2011/website/2026-12-05-wayback-164a68a9/files/636d5b6d9ad0ad7f.html"),
    "moscow|20140406203056": ("https://neerc.ifmo.ru/subregions/moscow.html", "moscow/moscow-2013/website/2026-12-05-wayback-e955e7e7/files/636d5b6d9ad0ad7f.html"),
    "moscow|20160318002038": ("https://neerc.ifmo.ru/subregions/moscow.html", "moscow/moscow-2015/website/2026-12-05-wayback-f88fbbbe/files/636d5b6d9ad0ad7f.html"),
    "moscow|20161021135627": ("https://neerc.ifmo.ru/subregions/moscow.html", "moscow/moscow-2016/website/2026-12-05-wayback-682a275c/files/636d5b6d9ad0ad7f.html"),
    "moscow|20191022210822": ("https://neerc.ifmo.ru/subregions/moscow.html", "moscow/moscow-2019/website/2026-12-05-wayback-768655e8/files/636d5b6d9ad0ad7f.html"),
    "northern|20071123210533": ("https://neerc.ifmo.ru/subregions/northern.html", "north-russia/north-russia-2007/website/2026-12-05-wayback-60badb2e/files/4a1720b37b4f5f4c.html"),
    "northern|20111120173859": ("https://neerc.ifmo.ru/subregions/northern.html", "north-russia/north-russia-2011/website/2026-12-05-wayback-be6e8034/files/4a1720b37b4f5f4c.html"),
    "northern|20130615020904": ("https://neerc.ifmo.ru/subregions/northern.html", "north-russia/north-russia-2012/website/2026-12-05-wayback-13fce3aa/files/4a1720b37b4f5f4c.html"),
    "northern|20131211124112": ("https://neerc.ifmo.ru/subregions/northern.html", "north-russia/north-russia-2013/website/2026-12-05-wayback-0ea490c9/files/4a1720b37b4f5f4c.html"),
    "northern|20151029035319": ("http://neerc.ifmo.ru/subregions/northern.html", "north-russia/north-russia-2015/website/2026-12-05-wayback-5966a419/files/b00a80449ff559cc.html"),
    "northern|20161027044533": ("http://neerc.ifmo.ru/subregions/northern.html", "north-russia/north-russia-2016/website/2026-12-05-wayback-37ebd7e0/files/b00a80449ff559cc.html"),
    "northern|20171115101028": ("http://neerc.ifmo.ru/subregions/northern.html", "north-russia/north-russia-2017/website/2026-12-05-wayback-7431113c/files/b00a80449ff559cc.html"),
    "northern|20181206102552": ("https://neerc.ifmo.ru/subregions/northern.html", "north-russia/north-russia-2018/website/2026-12-05-wayback-9224c3f6/files/4a1720b37b4f5f4c.html"),
    "northern|20191118042040": ("http://nerc.itmo.ru/subregions/northern.html", "north-russia/north-russia-2019/website/2026-09-05-wayback-29b909c0/files/b5f511dbb1a0c9c1.html"),
    "southern|20090926025643": ("https://neerc.ifmo.ru/subregions/southern.html", "south-russia/south-russia-2009/website/2026-12-05-wayback-68e2dedb/files/654d893c2c22ee0f.html"),
    "southern|20140406211950": ("https://neerc.ifmo.ru/subregions/southern.html", "south-russia/south-russia-2013/website/2026-12-05-wayback-9dbf45bf/files/654d893c2c22ee0f.html"),
    "southern|20230129184655": ("https://nerc.itmo.ru/subregions/southern.html", "south-russia/south-russia-2022/website/2026-12-05-wayback-7f4eb2f6/files/8d43852b32cecce9.html"),
    "uzbekistan|20060924025145": ("http://neerc.ifmo.ru/subregions/uzbekistan.html", "neerc/neerc-2006/website/2026-11-27-wayback-e00b3fc0/files/7431b6133bc9548c.html"),
    "uzbekistan|20100402050023": ("https://neerc.ifmo.ru/subregions/uzbekistan.html", "uzbekistan/uzbekistan-2009/website/2026-12-05-wayback-f72328d9/files/0eb30994ac4fa43a.html"),
    "uzbekistan|20111114181400": ("https://neerc.ifmo.ru/subregions/uzbekistan.html", "uzbekistan/uzbekistan-2011/website/2026-12-05-wayback-a4d35ef4/files/0eb30994ac4fa43a.html"),
    "uzbekistan|20140406211754": ("https://neerc.ifmo.ru/subregions/uzbekistan.html", "uzbekistan/uzbekistan-2013/website/2026-12-05-wayback-27c999ac/files/0eb30994ac4fa43a.html"),
    "uzbekistan|20141229031750": ("https://neerc.ifmo.ru/subregions/uzbekistan.html", "uzbekistan/uzbekistan-2014/website/2026-12-05-wayback-edd95d1c/files/0eb30994ac4fa43a.html"),
    "uzbekistan|20161113191146": ("https://neerc.ifmo.ru/subregions/uzbekistan.html", "uzbekistan/uzbekistan-2016/website/2026-12-05-wayback-806acea9/files/0eb30994ac4fa43a.html"),
    "western|20090926025649": ("https://neerc.ifmo.ru/subregions/western.html", "west-neerc/west-neerc-2009/website/2026-12-05-wayback-a8cbfa3f/files/6cf4dd087ba2e0ce.html"),
    "western|20111107230032": ("https://neerc.ifmo.ru/subregions/western.html", "west-neerc/west-neerc-2011/website/2026-12-05-wayback-de572668/files/6cf4dd087ba2e0ce.html"),
    "western|20140406212109": ("https://neerc.ifmo.ru/subregions/western.html", "west-neerc/west-neerc-2013/website/2026-12-05-wayback-aab6ce79/files/6cf4dd087ba2e0ce.html"),
    "west-siberian|20071124014843": ("https://neerc.ifmo.ru/subregions/west-siberian.html", "west-siberia/west-siberia-2007/website/2026-12-05-wayback-4421a1cd/files/0d4455ac95d0c9fe.html"),
    "west-siberian|20091013120342": ("https://neerc.ifmo.ru/subregions/west-siberian.html", "west-siberia/west-siberia-2009/website/2026-12-05-wayback-ce26fd12/files/0d4455ac95d0c9fe.html"),
    "west-siberian|20111114181406": ("https://neerc.ifmo.ru/subregions/west-siberian.html", "west-siberia/west-siberia-2011/website/2026-12-05-wayback-8a4e0346/files/0d4455ac95d0c9fe.html"),
    "west-siberian|20131211230620": ("https://neerc.ifmo.ru/subregions/west-siberian.html", "west-siberia/west-siberia-2013/website/2026-12-05-wayback-e2a1c32a/files/0d4455ac95d0c9fe.html"),
}


def sp(key: str) -> str:
    """A subregion-page copy as an address: its URL, the day of our copy and the archive path."""
    url, path = SUB[key]
    ts = key.split("|")[1]
    return f"{url} (our copy of {ts[:4]}-{ts[4:6]}-{ts[6:8]}, {path})"


def held(url: str, path: str, day: str | None = None) -> str:
    """Any other copy we hold as an address."""
    return f"{url} (our copy{' of ' + day if day else ''}, {path})"


def page(name: str, key: str) -> str:
    ts = key.split("|")[1]
    return f"the {name} subregion page of the Northern Eurasia site (copy of {ts[:4]}-{ts[4:6]}-{ts[6:8]})"


def nb(*parts: str) -> str:
    """The evidence text of a reasoned check against neighbouring editions."""
    return ("a reasoned check against neighbouring editions (no document of its own names the place): "
            + "; ".join(parts) + "; nothing points elsewhere")


PANDEMIC = ("season 2020 or 2021: no document says where the teams sat, and many contests of these seasons ran online "
            "or distributed")

ARM, AZE, CEN, FEA, GEO, KAZ, MOS, NOR, SOU, UZB, WES, WSI = (
    "Armenia", "Azerbaijan", "Central", "Far Eastern", "Georgia", "Kazakhstan", "Moscow", "Northern", "Southern",
    "Uzbekistan", "Western", "West Siberian")
YSU, RSATU, SSU, NSTU, BSU_MINSK, MSU, ITMO, TUIT = (
    "am-yerevan-ysu", "ru-rybinsk-rsatu", "ru-saratov-ssu", "ru-novosibirsk-nstu", "by-minsk-bsu", "ru-moscow-msu",
    "ru-saint-petersburg-itmo", "uz-tashkent-tuit")
GEO_A = ("ge-tbilisi-sokhumi", "ge-batumi-bsu", "ge-tbilisi-sangu")       # hosts 2009-2014
GEO_B = ("ge-tbilisi-sokhumi", "ge-batumi-bsu", "ge-tbilisi-freeuni")     # hosts 2015-2016
GEO_C = ("ge-tbilisi-sokhumi", "ge-kutaisi-atsu", "ge-tbilisi-ibsu")      # hosts 2019-2022
MSU_NEWS = "moscow/moscow-2017/website/2026-10-20-wayback-61275349/files/"   # icpc.msu.ru, the Moscow quarterfinal's news by year
MSU_NEWS_URL = "http://icpc.msu.ru/index.cgi?data=newstape.dat&head=index&menu=index&qf=moscow&class=moscow{y}&year={y}&text=NEERC"
SGU = "south-russia/south-russia-{y}/website/2026-09-05-wayback-03098260/files/"  # contest.sgu.ru, Saratov State University

# contest: (node or nodes; "online" or "online:<node>" for an online contest, with the organiser's place when known,
#           evidence, address(es) of the evidence)
CONFIRMED = {
    # ---- Northern Eurasia subregionals (regional contests from 2019) ----
    "armenia-2008": (YSU, f"{page(ARM, 'armenia|20081022204336')}: host city Yerevan, host university Yerevan State "
                     "University, 'will take place in Yerevan on November 1, 2008'; the editions of 2007 and 2009 took place there",
                     sp("armenia|20081022204336")),
    "armenia-2009": (YSU, f"{page(ARM, 'armenia|20100402045747')}: 'took place in Yerevan on October 17, 2009', host "
                     "university Yerevan State University", sp("armenia|20100402045747")),
    "armenia-2010": ("am-yerevan", nb("the editions of 2009 and 2011 took place in Yerevan (subregion page, copies of "
                     "2010-04-02 and 2011-11-14)", "the page gives Yerevan and Yerevan State University as hosts in every "
                     "copy from 2004 to 2023"), f"{sp('armenia|20100402045747')}; {sp('armenia|20111114181330')}"),
    "armenia-2011": (YSU, f"{page(ARM, 'armenia|20111114181330')}: 'took place in Yerevan on October 29, 2011', host "
                     "university Yerevan State University", sp("armenia|20111114181330")),
    "armenia-2012": ("am-yerevan", nb("the editions of 2011 and 2013 took place in Yerevan (subregion page, copies of "
                     "2011-11-14 and 2014-04-06)", "the page gives Yerevan and Yerevan State University as hosts in every "
                     "copy from 2004 to 2023"), f"{sp('armenia|20111114181330')}; {sp('armenia|20140406203414')}"),
    "armenia-2013": (YSU, f"{page(ARM, 'armenia|20140406203414')}: 'took place in Yerevan on October 26, 2013', host "
                     "university Yerevan State University", sp("armenia|20140406203414")),
    "armenia-2014": ("am-yerevan", nb("the editions of 2013 and 2015 took place in Yerevan (subregion page, copies of "
                     "2014-04-06 and 2016-03-18)", "the page gives Yerevan and Yerevan State University as hosts in every "
                     "copy from 2004 to 2023"), f"{sp('armenia|20140406203414')}; {sp('armenia|20160318032356')}"),
    "armenia-2015": (YSU, f"{page(ARM, 'armenia|20160318032356')}: 'took place in Yerevan on October 24, 2015', host "
                     "university Yerevan State University", sp("armenia|20160318032356")),
    "armenia-2017": ("am-yerevan", nb("the editions of 2016 and 2018 took place in Yerevan (subregion page, copies of "
                     "2016-11-09 and 2018-12-11)", "the page gives Yerevan and Yerevan State University as hosts in every "
                     "copy from 2004 to 2023"), f"{sp('armenia|20161109202706')}; {sp('armenia|20181211191045')}"),
    "azerbaijan-2008": ("az-baku", nb("the 2007 edition was announced for Baku (subregion page, copy of 2007-11-24) and "
                        "the 2009 edition took place in Baku (copy of 2010-04-02)", "every copy from 2005 to 2011 gives "
                        "Baku and Baku State University as hosts (the host moved to Khirdalan in 2013)"),
                        f"{sp('azerbaijan|20071124014752')}; {sp('azerbaijan|20100402045807')}"),
    "azerbaijan-2009": ("az-baku-bsu", f"{page(AZE, 'azerbaijan|20100402045807')}: 'took place in Baku on October 25, "
                        "2009', host university Baku State University", sp("azerbaijan|20100402045807")),
    "azerbaijan-2010": ("az-baku", nb("the 2009 edition took place in Baku (subregion page, copy of 2010-04-02) and the "
                        "2011 edition was held there by the page of its time (copy of 2011-11-14)", "every copy from "
                        "2005 to 2011 gives Baku and Baku State University as hosts"),
                        f"{sp('azerbaijan|20100402045807')}; {sp('azerbaijan|20111114181335')}"),
    "azerbaijan-2011": ("az-baku-bsu", f"{page(AZE, 'azerbaijan|20111114181335')}, after the contest and never updated: "
                        "'will take place in Baku on November 6, 2011', host university Baku State University, with the "
                        "final standings linked; the 2009 edition took place there", sp("azerbaijan|20111114181335")),
    "central-russia-2008": (RSATU, "the host's website (Rybinsk State Academy of Aviation Technology, rgata.ru): the "
                            "information letters say the contest is held in Rybinsk on 14 to 16 October 2008, the contest "
                            "itself on the 16th, and the site holds its results",
                            held("http://rgata.ru", "central-russia/central-russia-2008/website/2026-09-05-wayback-4fc96845")),
    "central-russia-2009": (RSATU, f"{page(CEN, 'central|20100402045831')}: 'took place in Rybinsk on October 15, "
                            "2009', host university Rybinsk State Academy of Aviation Technology", sp("central|20100402045831")),
    "central-russia-2010": (RSATU, "the host's website (Rybinsk State Academy of Aviation Technology, rgata.ru): the "
                            "rules of the quarterfinal of the Central Region of Russia, 12 to 14 October 2010 in Rybinsk",
                            held("http://rgata.ru", "central-russia/central-russia-2010/website/2026-09-05-wayback-4fc96845")),
    "central-russia-2011": (RSATU, f"{page(CEN, 'central|20111107230007')}, after the contest: 'will take place in "
                            "Rybinsk on October 13, 2011', host university Rybinsk State Academy of Aviation Technology; "
                            "the editions of 2009 and 2012 were held there", sp("central|20111107230007")),
    "central-russia-2012": (RSATU, "the problem set's cover: 'Quarterfinal, Central region of Russia, Rybinsk, October "
                            "17-18-2012'; its last page names Rybinsk State Aviation Technical University",
                            held("http://neerc.ifmo.ru/archive/2012/central/problems.pdf",
                                 "central-russia/central-russia-2012/problemset/20261102-live-a229b5a8/problems.pdf")),
    "central-russia-2013": (RSATU, f"{page(CEN, 'central|20140406210905')}, after the contest and with its final "
                            "standings linked: 'will take place in Rybinsk on October 17, 2013', host university Rybinsk "
                            "State Academy of Aviation Technology", sp("central|20140406210905")),
    "central-russia-2014": (RSATU, f"{page(CEN, 'central|20141027213052')}, after the contest: 'will take place in "
                            "Rybinsk on October 16, 2014', host university Rybinsk State Academy of Aviation Technology; "
                            "the 2015 edition took place there", sp("central|20141027213052")),
    "central-russia-2015": (RSATU, f"{page(CEN, 'central|20160318063718')}: 'took place in Rybinsk on October 15, "
                            "2015', host university Rybinsk State Academy of Aviation Technology", sp("central|20160318063718")),
    "central-russia-2016": (RSATU, "the problem set's cover: 'Rybinsk, October 18-20-2016'; its last page names Rybinsk "
                            "State Aviation Technical University (RSATU); the subregion page of its time (copy of "
                            "2016-10-29) gives the same host",
                            held("https://codeforces.com/gym/101243/attachments/download/5090/20162017-acmicpc-neerc-central-subregional-contest-en.pdf",
                                 "central-russia/central-russia-2016/judge-codeforces/20261122-live-bc24eb13/20162017-acmicpc-neerc-central-subregional-contest-en.pdf")
                            + "; " + sp("central|20161029173953")),
    "central-russia-2018": ("ru-yaroslavl-ysu", f"{page(CEN, 'central|20181211080444')}: 'took place in Yaroslavl on "
                            "October 28, 2018', host university Yaroslavl State University (the CMS group said Rybinsk, "
                            "the host of the earlier editions)", sp("central|20181211080444")),
    "central-russia-2022": ("ru-yaroslavl-ysu", f"{page(CEN, 'central|20230129195452')}, after the contest: 'will take "
                            "place in Yaroslavl on October 1, 2022; October 22-23, 2022', host university Yaroslavl State "
                            "University", sp("central|20230129195452")),
    "central-russia-2023": ("ru-yaroslavl", nb("the 2022 edition was held in Yaroslavl by the subregion page of its time "
                            "(copy of 2023-01-29) and the 2024 edition by the host's website (acm.uniyar.ac.ru: the venue "
                            "at Yaroslavl State University)", "the subregion pages of 2023 and 2024 name Yaroslavl State "
                            "University as host"), sp("central|20230129195452") + "; " +
                            held("http://acm.uniyar.ac.ru", "central-russia/central-russia-2024/website/2026-09-05-wayback-84452735")),
    "central-russia-2024": ("ru-yaroslavl-ysu", "the host's website (acm.uniyar.ac.ru): the contest of 26-27 October "
                            "2024 at Yaroslavl, its timetable and the venue at Yaroslavl State University",
                            held("http://acm.uniyar.ac.ru", "central-russia/central-russia-2024/website/2026-09-05-wayback-84452735")),
    "east-siberia-2014": ("ru-krasnoyarsk-sfu", "the host's page (Institute of Space and Information Technologies, "
                          "Siberian Federal University): the East Siberian quarterfinal held at the institute in Krasnoyarsk "
                          "from 24 to 27 October 2014", held("https://ikit.sfu-kras.ru/olimp/acm/2014",
                          "east-siberia/east-siberia-2014/website/2026-09-03-wayback-086bc42c")),
    "east-siberia-2015": ("ru-krasnoyarsk-sfu", "the host's page (Institute of Space and Information Technologies, "
                          "Siberian Federal University): the quarterfinal at the institute in Krasnoyarsk on 24 and 25 "
                          "October 2015, with its results", held("https://ikit.sfu-kras.ru/olimp/acm/2015",
                          "east-siberia/east-siberia-2015/website/2026-09-04-wayback-18039bc4")),
    "east-siberia-2016": ("ru-krasnoyarsk-sfu", "the host's page (Institute of Space and Information Technologies, "
                          "Siberian Federal University): the quarterfinal at the institute in Krasnoyarsk from 29 to 31 "
                          "October 2016, with the teams that advanced", held("https://ikit.sfu-kras.ru/olimp/acm/2016",
                          "east-siberia/east-siberia-2016/website/2026-09-03-wayback-b5d53cfc")),
    "east-siberia-2021": ("online:ru-krasnoyarsk-sfu", "the host's page (Institute of Space and Information "
                          "Technologies, Siberian Federal University): 'under the special rules of the 2021-2022 season the "
                          "contest is held remotely' (в дистанционной форме), contest on 21 November 2021; it names "
                          "sponsors of the Krasnoyarsk site", held("https://ikit.sfu-kras.ru/olimp/icpc/2021",
                          "east-siberia/east-siberia-2021/website/2026-09-05-wayback-5514525c/files/13f0fae05d985886.html")),
    "far-east-russia-2008": ("ru-vladivostok", nb("the 2007 edition took place in Vladivostok (subregion page, copy of "
                             "2007-11-23) and the 2009 edition was announced there (copy of 2009-09-26)", "every copy from "
                             "2004 to 2023 gives Vladivostok as host city"),
                             f"{sp('far-eastern|20071123064916')}; {sp('far-eastern|20090926050612')}"),
    "far-east-russia-2009": ("ru-vladivostok", f"{page(FEA, 'far-eastern|20090926050612')}, before the contest: 'will "
                             "take place in Vladivostok on October 25, 2009'; the editions of 2007 and 2013 took place there",
                             sp("far-eastern|20090926050612")),
    "far-east-russia-2010": ("ru-vladivostok", nb("the editions of 2009 and 2011 were announced for Vladivostok (subregion "
                             "page, copies of 2009-09-26 and 2011-11-07)", "every copy from 2004 to 2023 gives Vladivostok "
                             "as host city"), f"{sp('far-eastern|20090926050612')}; {sp('far-eastern|20111107230017')}"),
    "far-east-russia-2011": ("ru-vladivostok", f"{page(FEA, 'far-eastern|20111107230017')}, after the contest: 'will take "
                             "place in Vladivostok on October 30, 2011'", sp("far-eastern|20111107230017")),
    "far-east-russia-2012": ("ru-vladivostok", nb("the 2011 edition was held in Vladivostok by the subregion page of its "
                             "time (copy of 2011-11-07) and the 2013 edition took place there (copy of 2014-04-06)", "every "
                             "copy from 2004 to 2023 gives Vladivostok as host city"),
                             f"{sp('far-eastern|20111107230017')}; {sp('far-eastern|20140406204635')}"),
    "far-east-russia-2013": ("ru-vladivostok", f"{page(FEA, 'far-eastern|20140406204635')}: 'took place in Vladivostok on "
                             "November 3, 2013'", sp("far-eastern|20140406204635")),
    "far-east-russia-2014": ("ru-vladivostok", nb("the editions of 2013 and 2015 took place in Vladivostok (subregion page, "
                             "copies of 2014-04-06 and 2016-03-18)", "every copy from 2004 to 2023 gives Vladivostok as host "
                             "city"), f"{sp('far-eastern|20140406204635')}; {sp('far-eastern|20160318003233')}"),
    "far-east-russia-2015": ("ru-vladivostok", f"{page(FEA, 'far-eastern|20160318003233')}: 'took place in Vladivostok on "
                             "October 31, 2015' (the day differs from the record's; the place does not)",
                             sp("far-eastern|20160318003233")),
    "far-east-russia-2016": ("ru-vladivostok", f"{page(FEA, 'far-eastern|20170827122923')}: 'took place in Vladivostok on "
                             "November 13, 2016'", sp("far-eastern|20170827122923")),
    "georgia-2008": ("ge-tbilisi", nb("the editions of 2007 and 2009 took place in Tbilisi and Batumi (subregion page, "
                     "copies of 2007-11-24 and 2010-04-02)", "every copy from 2004 to 2023 names Tbilisi as a host city; "
                     "only Tbilisi is confirmed this way"), f"{sp('georgia|20071124014812')}; {sp('georgia|20100402045302')}"),
    "georgia-2009": (GEO_A, f"{page(GEO, 'georgia|20100402045302')}: 'took place in Tbilisi, Batumi on October 17, 2009', "
                     "host universities Sokhumi State University, Shota Rustaveli Batumi State University and Saint Andrew "
                     "the First-Called Georgian University", sp("georgia|20100402045302")),
    "georgia-2010": ("ge-tbilisi", nb("the editions of 2009 and 2011 took place in Tbilisi and Batumi at the same three "
                     "universities (subregion page, copies of 2010-04-02 and 2011-11-14)", "only Tbilisi is confirmed this "
                     "way"), f"{sp('georgia|20100402045302')}; {sp('georgia|20111114181345')}"),
    "georgia-2011": (GEO_A, f"{page(GEO, 'georgia|20111114181345')}: 'took place in Tbilisi, Batumi on October 29, 2011', "
                     "host universities Sokhumi State University, Shota Rustaveli Batumi State University and Saint Andrew "
                     "the First-Called Georgian University", sp("georgia|20111114181345")),
    "georgia-2012": ("ge-tbilisi", nb("the 2011 edition took place in Tbilisi and Batumi (subregion page, copy of "
                     "2011-11-14), the 2013 edition was held there by the page of its time (copy of 2013-12-11) and the "
                     "2014 edition took place there (copy of 2014-12-29), all at the same three universities", "only "
                     "Tbilisi is confirmed this way"),
                     f"{sp('georgia|20111114181345')}; {sp('georgia|20131211230523')}; {sp('georgia|20141229115435')}"),
    "georgia-2013": (GEO_A, f"{page(GEO, 'georgia|20131211230523')}, after the contest and never updated: 'will take place "
                     "in Tbilisi, Batumi on October 26, 2013', host universities Sokhumi State University, Shota Rustaveli "
                     "Batumi State University and Saint Andrew the First-Called Georgian University; the editions of 2011 "
                     "and 2014 took place at the same three", f"{sp('georgia|20131211230523')}; {sp('georgia|20141229115435')}"),
    "georgia-2016": (GEO_B, f"{page(GEO, 'georgia|20161109204644')}, four days before the contest: 'will take place in "
                     "Tbilisi, Batumi on November 13, 2016', host universities Sokhumi State University, Shota Rustaveli "
                     "Batumi State University and Free University of Tbilisi, the hosts of 2015 (which took place there)",
                     sp("georgia|20161109204644")),
    "georgia-2019": (GEO_C, f"{page(GEO, 'georgia|20191101193950')}, nine days before the contest: 'will take place in "
                     "Tbilisi, Kutaisi on November 10, 2019', host universities Sokhumi State University, Akaki Tsereteli "
                     "State University (Kutaisi) and International Black Sea University (printed 'Blask'), the hosts of "
                     "2022 (which took place there)", sp("georgia|20191101193950")),
    "kazakhstan-2008": ("kz-almaty", nb("the editions of 2006 and 2009 took place in Almaty (subregion page, copies of "
                        "2007-01-21 and 2010-04-02)", "every copy from 2004 to 2011 gives Almaty and Kazakhstan National "
                        "University as hosts"), f"{sp('kazakhstan|20070121102259')}; {sp('kazakhstan|20100402045453')}"),
    "kazakhstan-2009": ("kz-almaty-kaznu", f"{page(KAZ, 'kazakhstan|20100402045453')}: 'took place in Almaty on October "
                        "17, 2009', host university Kazakhstan National University", sp("kazakhstan|20100402045453")),
    "kazakhstan-2010": ("kz-almaty", nb("the editions of 2009 and 2011 took place in Almaty (subregion page, copies of "
                        "2010-04-02 and 2011-11-14)", "every copy from 2004 to 2011 gives Almaty as host city"),
                        f"{sp('kazakhstan|20100402045453')}; {sp('kazakhstan|20111114181350')}"),
    "kazakhstan-2012": ("kz-almaty", nb("the 2011 edition took place in Almaty and the 2014 edition in Almaty and Astana "
                        "(subregion page, copies of 2011-11-14 and 2014-12-29)", "every copy names Almaty as a host city; "
                        "only Almaty is confirmed this way"),
                        f"{sp('kazakhstan|20111114181350')}; {sp('kazakhstan|20141229031618')}"),
    "kazakhstan-2013": ("kz-almaty", nb("the 2011 edition took place in Almaty and the 2014 edition in Almaty and Astana "
                        "(subregion page, copies of 2011-11-14 and 2014-12-29)", "every copy names Almaty as a host city; "
                        "only Almaty is confirmed this way"),
                        f"{sp('kazakhstan|20111114181350')}; {sp('kazakhstan|20141229031618')}"),
    "kazakhstan-2015": ("kz-almaty", nb("the editions of 2014 and 2016 took place in Almaty and Astana (subregion page, "
                        "copies of 2014-12-29 and 2016-11-09)", "only Almaty is confirmed this way"),
                        f"{sp('kazakhstan|20141229031618')}; {sp('kazakhstan|20161109205645')}"),
    "kazakhstan-2017": ("kz-almaty", nb("the editions of 2016 and 2018 took place in Almaty and Astana (subregion page, "
                        "copies of 2016-11-09 and 2018-12-16)", "only Almaty is confirmed this way"),
                        f"{sp('kazakhstan|20161109205645')}; {sp('kazakhstan|20181216141208')}"),
    "kazakhstan-2019": (("kz-almaty-kaznu", "kz-astana-nazarbayev"), f"{page(KAZ, 'kazakhstan|20191025232113')}, the day "
                        "before the contest: 'will take place in Almaty, Astana on October 26, 2019', host universities "
                        "Kazakhstan National University and Nazarbayev University, the hosts of 2018 (which took place there)",
                        sp("kazakhstan|20191025232113")),
    "kyrgyzstan-2018": ("kg-bishkek-krsu", "the Kyrgyzstan subregion page of the Northern Eurasia site as it stood four "
                        "days after the contest (copy of 2018-11-08): host city Bishkek, host university Kyrgyz-Russian "
                        "Slavic University (its announcement sentence has no date filled in)",
                        held("https://neerc.ifmo.ru/subregions/kyrgyzstan.html",
                             "kyrgyzstan/kyrgyzstan-2018/web-mirror/20181108-wayback-9e240d93/kyrgyzstan.html", "2018-11-08")),
    "moscow-2009": (MSU, f"{page(MOS, 'moscow|20100402045838')}: 'took place in Moscow on October 18, 2009', host "
                    "university Moscow State University; the quarterfinal's own news (icpc.msu.ru): 'В Москве завершился "
                    "четвертьфинал' (the quarterfinal ended in Moscow) on 18.10.2009", sp("moscow|20100402045838") + "; "
                    + held(MSU_NEWS_URL.format(y=2009), MSU_NEWS + "511e6ee3d6f21e05.cgi", "2017-10-07")),
    "moscow-2010": ("ru-moscow", "the quarterfinal's own news (icpc.msu.ru): '24.10.2010 ... В Москве завершился "
                    "четвертьфинал' (the quarterfinal ended in Moscow)",
                    held(MSU_NEWS_URL.format(y=2010), MSU_NEWS + "6b171086c5d00f59.cgi", "2017-10-07")),
    "moscow-2011": (MSU, "the quarterfinal's own news (icpc.msu.ru): '23.10.2011 ... В Москве завершился четвертьфинал' "
                    f"(the quarterfinal ended in Moscow); {page(MOS, 'moscow|20111107230022')}: host university Moscow "
                    "State University, 'will take place in Moscow on October 23, 2011'",
                    held(MSU_NEWS_URL.format(y=2011), MSU_NEWS + "5fbecd3da9492334.cgi", "2017-10-07") + "; "
                    + sp("moscow|20111107230022")),
    "moscow-2012": ("ru-moscow", "the quarterfinal's own news for 2012 (icpc.msu.ru): 'В Москве завершился четвертьфинал' "
                    "(the quarterfinal ended in Moscow), with its winners",
                    held(MSU_NEWS_URL.format(y=2012), MSU_NEWS + "f11688df0aaa2126.cgi", "2017-10-07")),
    "moscow-2013": (MSU, f"{page(MOS, 'moscow|20140406203056')}, after the contest and with its final standings linked: "
                    "'will take place in Moscow on October 20, 2013', host university Moscow State University",
                    sp("moscow|20140406203056")),
    "moscow-2014": ("ru-moscow", "the quarterfinal's own news (icpc.msu.ru): '26.10.2014 ... В Москве завершился "
                    "четвертьфинал' (the quarterfinal ended in Moscow)",
                    held(MSU_NEWS_URL.format(y=2014), MSU_NEWS + "d8818a6b078fa7b0.cgi", "2017-10-07")),
    "moscow-2015": (("ru-dolgoprudnyy", "ru-moscow"), "the quarterfinal's own news (icpc.msu.ru): '18.10.2015 ... В "
                    "Долгопрудном и Москве завершился четвертьфинал' (the quarterfinal ended in Dolgoprudny and Moscow); "
                    f"{page(MOS, 'moscow|20160318002038')} says it took place in Moscow on October 18, 2015",
                    held(MSU_NEWS_URL.format(y=2015), MSU_NEWS + "c5af32d198553970.cgi", "2017-10-07") + "; "
                    + sp("moscow|20160318002038")),
    "moscow-2016": (("ru-moscow", "ru-dolgoprudnyy"), "the quarterfinal's own news (icpc.msu.ru): '16.10.2016 в Москве и "
                    "Долгопрудном состоится четвертьфинал' (the quarterfinal takes place in Moscow and Dolgoprudny)",
                    held(MSU_NEWS_URL.format(y=2016), MSU_NEWS + "6f2a2706c2311aa0.cgi", "2017-10-07")),
    "moscow-2017": (("ru-dolgoprudnyy-mipt", MSU), "the quarterfinal's own website (icpc.msu.ru): the second stage "
                    "'пройдёт 22.10.2017 на площадках в Долгопрудном (МФТИ) и Москве (МГУ)' (on 22 October 2017 at sites "
                    "in Dolgoprudny, MIPT, and Moscow, MSU); the site congratulates the top three",
                    held("http://icpc.msu.ru/index.cgi?data=newstape&qf=moscow&class=moscow2017&year=2017",
                         MSU_NEWS + "434e2f63b3095888.cgi", "2017-10-07")),
    "moscow-2018": ("ru-moscow", "the quarterfinal's own website (icpc.msu.ru): the second stage 'пройдёт 20.10.2018 на "
                    "единой площадке в бизнес-парке Нагатино' (on 20 October 2018 at a single site in the Nagatino "
                    "business park, Moscow)", held("http://icpc.msu.ru/index.cgi",
                    "moscow/moscow-2018/website/2026-10-20-wayback-43017b4e/files/9cc96cdc8210f871.cgi", "2019-09-11")),
    "moscow-2019": ("ru-moscow", f"{page(MOS, 'moscow|20191022210822')}, four days before the contest: 'will take place "
                    "in Moscow on October 26, 2019'; the Codeforces gym of the contest gives Moscow as host city",
                    sp("moscow|20191022210822")),
    "moscow-2024": ("ru-moscow", "the contest's website (moscow.nerc.icpc.global): the on-site main round of 17 November "
                    "2024 'в московский офис ... компанию VK' (at the Moscow office of VK, the strategic partner)",
                    held("https://moscow.nerc.icpc.global",
                         "moscow/moscow-2024/website/2026-11-26-wayback-96fcd9d8/files/591e21782c96e141.html", "2025-07-19")),
    "north-russia-2008": ("ru-saint-petersburg", nb("the 2007 edition took place in St Petersburg (subregion page, copy "
                          "of 2007-11-23) and the 2009 problem set is headed 'St Petersburg, October 17, 2009'", "every copy "
                          "of the subregion page gives St Petersburg as host city"), sp("northern|20071123210533") + "; "
                          + held("http://neerc.ifmo.ru/archive/2009/northern/problems.pdf",
                                 "north-russia/north-russia-2009/problemset/20261102-live-3b08c967/problems.pdf")),
    "north-russia-2009": ("ru-saint-petersburg", "the problem set's running head: 'ACM ICPC 2009-2010, NEERC, Northern "
                          "Subregional Contest, St Petersburg, October 17, 2009'",
                          held("http://neerc.ifmo.ru/archive/2009/northern/problems.pdf",
                               "north-russia/north-russia-2009/problemset/20261102-live-3b08c967/problems.pdf")),
    "north-russia-2010": ("ru-saint-petersburg", "the problem set's running head: 'ACM ICPC 2010-2011, NEERC, Northern "
                          "Subregional Contest, St Petersburg, October 30, 2010'",
                          held("http://neerc.ifmo.ru/archive/2010/northern/problems.pdf",
                               "north-russia/north-russia-2010/problemset/20261102-live-c0aae8c8/problems.pdf")),
    "north-russia-2011": (ITMO, f"{page(NOR, 'northern|20111120173859')}: 'took place in St Petersburg on October 29, "
                          "2011', in the main building of the National Research University of Information Technologies, "
                          "Mechanics and Optics (ITMO)", sp("northern|20111120173859")),
    "north-russia-2012": (ITMO, f"{page(NOR, 'northern|20130615020904')}: 'took place in St Petersburg on November 3, "
                          "2012', in the main building of the National Research University of Information Technologies, "
                          "Mechanics and Optics (ITMO)", sp("northern|20130615020904")),
    "north-russia-2013": ("ru-saint-petersburg", "the problem set's running head: 'ACM ICPC 2013-2014, NEERC, Northern "
                          "Subregional Contest, St Petersburg, October 26, 2013'; the subregion page of its time "
                          "announces it there", held("http://neerc.ifmo.ru/archive/2013/northern/north-2013-statements.pdf",
                          "north-russia/north-russia-2013/problemset/20261102-live-81b61059/north-2013-statements.pdf")
                          + "; " + sp("northern|20131211124112")),
    "north-russia-2014": ("ru-saint-petersburg", "the problem set's running head: 'ACM ICPC 2014-2015, NEERC, Northern "
                          "Subregional Contest, St Petersburg, November 8, 2014'",
                          held("http://nerc.itmo.ru/archive/2014/northern/north-2014-statements.pdf",
                               "north-russia/north-russia-2014/problemset/20261102-live-87459da8/north-2014-statements.pdf")),
    "north-russia-2015": ("ru-saint-petersburg", "the problem set's running head: 'Regional Olympiad of Students, St "
                          "Petersburg, October 24, 2015'; the subregion page of its time announces the Northern subregional "
                          "there on that day", held("http://neerc.ifmo.ru/archive/2015/northern/north-2015-statements.pdf",
                          "north-russia/north-russia-2015/problemset/20261102-live-e6238e13/north-2015-statements.pdf")
                          + "; " + sp("northern|20151029035319")),
    "north-russia-2016": ("ru-saint-petersburg", f"{page(NOR, 'northern|20161027044533')}: 'took place in St Petersburg "
                          "on October 22, 2016'; the problem set's running head names St Petersburg and that day",
                          sp("northern|20161027044533")),
    "north-russia-2017": (ITMO, f"{page(NOR, 'northern|20171115101028')}: 'took place in St Petersburg on November 4, "
                          "2017', at ITMO University", sp("northern|20171115101028")),
    "north-russia-2018": (ITMO, f"{page(NOR, 'northern|20181206102552')}: 'took place in St Petersburg on October 27, "
                          "2018', at ITMO University", sp("northern|20181206102552")),
    "north-russia-2019": (ITMO, f"{page(NOR, 'northern|20191118042040')}: the contest of October 26, 2019 in St "
                          "Petersburg at ITMO University, with its schedule; the problem set's running head: 'Russia, St "
                          "Petersburg, October 26, 2019'", sp("northern|20191118042040")),
    "south-russia-2008": (SSU, "the host's website (contest.sgu.ru): information letter no. 1, 'XI четвертьфинальные "
                          "соревнования ... состоятся в г. Саратове на базе Саратовского государственного университета' "
                          "(the 11th quarterfinal takes place in Saratov at Saratov State University), and the news of 20 "
                          "October 2008 that it ended on the 17th", held("http://contest.sgu.ru:80/?id=10",
                          SGU.format(y=2008) + "e13222fc281fb268.html", "2009-08-29")),
    "south-russia-2009": (SSU, f"{page(SOU, 'southern|20090926025643')}, before the contest: 'will take place in Saratov "
                          "on October 9, 2009', host university Saratov State University; the editions of 2008 and 2010 "
                          "were held there", sp("southern|20090926025643")),
    "south-russia-2010": (SSU, "the host's website (contest.sgu.ru), as it stood after the contest: information letter "
                          "no. 1, 'XIII четвертьфинальные соревнования ... состоятся в г. Саратове на базе Саратовского "
                          "государственного университета' (the 13th quarterfinal takes place in Saratov at Saratov State "
                          "University)", held("http://contest.sgu.ru/?id=10",
                          "south-russia/south-russia-2010/website/2026-11-26-wayback-45b06b2c/files/dd330a4f23770723.html", "2010-10-27")),
    "south-russia-2011": (SSU, "the host's website (contest.sgu.ru): 'XIV четвертьфинальные соревнования ... состоятся в "
                          "г. Саратове на базе Саратовского государственного университета' (the 14th quarterfinal takes "
                          "place in Saratov at Saratov State University)", held("http://contest.sgu.ru:80/?id=1",
                          SGU.format(y=2010) + "1860faf4174531c0.html", "2011-09-22")),
    "south-russia-2012": ("ru-saratov", nb("the 2011 edition was held in Saratov by the host's website (copy of "
                          "2011-09-22) and the 2013 edition by the subregion page of its time (copy of 2014-04-06)", "the "
                          "subregion page gives Saratov and Saratov State University as hosts in every copy from 2004 to 2023"),
                          held("http://contest.sgu.ru:80/?id=1", SGU.format(y=2010) + "1860faf4174531c0.html", "2011-09-22")
                          + "; " + sp("southern|20140406211950")),
    "south-russia-2013": (SSU, f"{page(SOU, 'southern|20140406211950')}, after the contest and with its final standings "
                          "linked: 'will take place in Saratov on October 18, 2013', host university Saratov State University",
                          sp("southern|20140406211950")),
    "south-russia-2014": (SSU, "the host's website (contest.sgu.ru): 'Четвертьфинал в Южном подрегионе (Саратов) "
                          "состоится 20-22 октября 2014 г.' (the quarterfinal of the Southern subregion, Saratov, on 20-22 "
                          "October 2014), and its programme in building 12 (12 корпус) of the university",
                          held("http://contest.sgu.ru/?id=1", "south-russia/south-russia-2014/website/2026-11-26-wayback-7cb3d69a/files/db8e6180fd13138f.html", "2014-12-24")
                          + "; " + held("http://contest.sgu.ru/?id=5", "south-russia/south-russia-2014/website/2026-11-26-wayback-7cb3d69a/files/158d3a1852d33798.html", "2014-12-20")),
    "south-russia-2015": ("ru-saratov", nb("the editions of 2014 and 2016 were held in Saratov by the host's website "
                          "(copies of 2014-12-24 and 2016-10-21)", "the subregion page gives Saratov and Saratov State "
                          "University as hosts in every copy from 2004 to 2023"),
                          held("http://contest.sgu.ru/?id=1", "south-russia/south-russia-2014/website/2026-11-26-wayback-7cb3d69a/files/db8e6180fd13138f.html", "2014-12-24")
                          + "; " + held("http://contest.sgu.ru:80/?", SGU.format(y=2016) + "8f29310be1a34cb1.html", "2016-10-21")),
    "south-russia-2016": ("ru-saratov", "the host's website (contest.sgu.ru), news of 2016-09-06: 'Четвертьфинал в Южном "
                          "подрегионе (Саратов) состоится 17-19 октября 2016 г.' (the quarterfinal of the Southern "
                          "subregion, Saratov, on 17-19 October 2016)",
                          held("http://contest.sgu.ru:80/?", SGU.format(y=2016) + "8f29310be1a34cb1.html", "2016-10-21")),
    "south-russia-2017": (SSU, "the host's website (contest.sgu.ru), news of 2017-09-18: 'C 16 по 18 октября 2017 г. "
                          "Саратовский университет проводит XX Четвертьфинальные соревнования' (from 16 to 18 October 2017 "
                          "Saratov University holds the 20th quarterfinal)",
                          held("http://contest.sgu.ru/", SGU.format(y=2016) + "074777132d9f1de9.html", "2017-12-11")),
    "south-russia-2018": ("ru-saratov", "the Codeforces announcement of the online mirror (blog entry 62570): the Southern "
                          "Subregional Contest 2018 ended on October 16 with 72 teams onsite in Saratov",
                          held("https://codeforces.com/blog/entry/62570",
                               "south-russia/south-russia-2018/website/2026-12-05-wayback-a2d07367")),
    "south-russia-2019": ("ru-saratov", "the host's website (contest.sgu.ru): the best 40 teams of the qualification are "
                          "invited to the championship of the South and Volga region 'который состоится 14–16 октября в г. "
                          "Саратове' (held on 14-16 October in Saratov)",
                          held("https://contest.sgu.ru/", SGU.format(y=2010) + "670be76a295e434d.html", "2019-11-18")),
    "south-russia-2022": (SSU, "the Southern and Volga Russia page of the Northern Eurasia site (copy of 2023-01-29, after "
                          "the contest): 'will take place in Saratov on October 16, 2022; November 21, 2022', host university "
                          "Saratov State University", sp("southern|20230129184655")),
    "south-russia-2023": (SSU, "the host's website (contest.sgu.ru, Saratov State University): 'Чемпионат Юга и Поволжья "
                          "России состоится 31 октября - 1 ноября 2023 г.' and its programme, registration and opening on "
                          "31 October 2023 in the university's building 12 (12 корпус)",
                          held("https://contest.sgu.ru/?id=5", SGU.format(y=2023) + "36d663655b3ce6e2.html", "2023-12-08")
                          + "; " + held("https://contest.sgu.ru/?id=1", SGU.format(y=2023) + "573b0644b74ec9ae.html", "2024-06-19")),
    "south-russia-2024": (SSU, "the host's website (contest.sgu.ru, Saratov State University): 'Чемпионат Юга и Поволжья "
                          "России состоится 10-12 ноября 2024 г.' and its programme, registration on 11 November 2024 in the "
                          "university's building 12 (12 корпус)",
                          held("https://contest.sgu.ru/?id=5", SGU.format(y=2024) + "36d663655b3ce6e2.html", "2024-12-06")
                          + "; " + held("https://contest.sgu.ru/?id=1", SGU.format(y=2024) + "573b0644b74ec9ae.html", "2024-12-06")),
    "uzbekistan-2008": ("uz-tashkent", nb("the 2006 edition was announced for Tashkent (subregion page, copy of "
                        "2006-09-24) and the 2009 edition took place there (copy of 2010-04-02)", "every copy from 2004 to "
                        "2014 gives Tashkent and the Tashkent University of Information Technologies as hosts"),
                        f"{sp('uzbekistan|20060924025145')}; {sp('uzbekistan|20100402050023')}"),
    "uzbekistan-2009": (TUIT, f"{page(UZB, 'uzbekistan|20100402050023')}: 'took place in Tashkent on October 17, 2009', host "
                        "university Tashkent University of Information Technologies", sp("uzbekistan|20100402050023")),
    "uzbekistan-2010": ("uz-tashkent", nb("the editions of 2009 and 2011 took place in Tashkent (subregion page, copies "
                        "of 2010-04-02 and 2011-11-14)", "every copy from 2004 to 2014 gives Tashkent as host city"),
                        f"{sp('uzbekistan|20100402050023')}; {sp('uzbekistan|20111114181400')}"),
    "uzbekistan-2011": (TUIT, f"{page(UZB, 'uzbekistan|20111114181400')}: 'took place in Tashkent on October 29, 2011', host "
                        "university Tashkent University of Information Technologies", sp("uzbekistan|20111114181400")),
    "uzbekistan-2012": ("uz-tashkent", nb("the 2011 edition took place in Tashkent (subregion page, copy of 2011-11-14) "
                        "and the 2013 edition was held there by the page of its time (copy of 2014-04-06)", "every copy "
                        "from 2004 to 2014 gives Tashkent as host city"),
                        f"{sp('uzbekistan|20111114181400')}; {sp('uzbekistan|20140406211754')}"),
    "uzbekistan-2013": (TUIT, f"{page(UZB, 'uzbekistan|20140406211754')}, after the contest and with its final standings "
                        "linked: 'will take place in Tashkent on October 26, 2013', host university Tashkent University of "
                        "Information Technologies; the 2014 edition took place there", sp("uzbekistan|20140406211754")),
    "uzbekistan-2014": (TUIT, f"{page(UZB, 'uzbekistan|20141229031750')}: 'took place in Tashkent on November 8, 2014', "
                        "host university Tashkent University of Information Technologies", sp("uzbekistan|20141229031750")),
    "uzbekistan-2016": ("online:uz-tashkent", f"{page(UZB, 'uzbekistan|20161113191146')}, the day of the contest: in "
                        "Tashkent on November 13, 2016, 'held online': teams take part at their own universities under their "
                        "coaches' observation", sp("uzbekistan|20161113191146")),
    "west-neerc-2008": ("by-minsk", "the problem set's running head: 'ACM International Collegiate Programming Contest "
                        "2008/09, Minsk, October 24, 2008'", held("https://acm.bsu.by/contests/5/statements/statements.pdf",
                        "west-neerc/west-neerc-2008/problemset/20261114-live-f006e8ea/statements.pdf")),
    "west-neerc-2009": (BSU_MINSK, f"{page(WES, 'western|20090926025649')}, before the contest: 'will take place in Minsk "
                        "on October 14, 2009', host university Belarusian State University; the editions of 2008 and 2011 "
                        "were held there", sp("western|20090926025649")),
    "west-neerc-2010": ("by-minsk", nb("the editions of 2009 and 2011 were held in Minsk by the subregion page of their "
                        "time (copies of 2009-09-26 and 2011-11-07)", "every copy from 2004 to 2023 gives Minsk and "
                        "Belarusian State University as hosts"),
                        f"{sp('western|20090926025649')}; {sp('western|20111107230032')}"),
    "west-neerc-2011": (BSU_MINSK, f"{page(WES, 'western|20111107230032')}, after the contest: 'will take place in Minsk on "
                        "October 26, 2011', host university Belarusian State University", sp("western|20111107230032")),
    "west-neerc-2012": ("by-minsk", nb("the editions of 2011 and 2013 were held in Minsk by the subregion page of their "
                        "time (copies of 2011-11-07 and 2014-04-06)", "every copy from 2004 to 2023 gives Minsk and "
                        "Belarusian State University as hosts"),
                        f"{sp('western|20111107230032')}; {sp('western|20140406212109')}"),
    "west-neerc-2013": (BSU_MINSK, f"{page(WES, 'western|20140406212109')}, after the contest: 'will take place in Minsk on "
                        "October 23, 2013', host university Belarusian State University", sp("western|20140406212109")),
    "west-neerc-2016": ("by-minsk", "the organisers' page (Faculty of Applied Mathematics and Informatics, Belarusian State "
                        "University): the XIX Western Subregional Contest, 2-4 November 2016, held in Minsk, with its winners",
                        held("http://www.fpmi.bsu.by/ru/main.aspx?guid=24011",
                             "west-neerc/west-neerc-2016/website/2026-11-26-wayback-101e4957")),
    "west-neerc-2017": ("by-minsk", nb("the 2016 edition was held in Minsk (the organisers' page, Belarusian State "
                        "University) and the 2018 edition was organised by the same faculty (its page, copy of 2019-09-16)",
                        "the subregion page gives Minsk and Belarusian State University as hosts in every copy from 2004 to 2023"),
                        held("http://www.fpmi.bsu.by/ru/main.aspx?guid=24011", "west-neerc/west-neerc-2016/website/2026-11-26-wayback-101e4957")
                        + "; " + held("http://fpmi.bsu.by/ru/main.aspx?guid=24011",
                                      "west-neerc/west-neerc-2018/website/2026-12-10-page-3be9d9b4/files/e82aaefe9de95070.aspx", "2019-09-16")),
    "west-neerc-2018": ("by-minsk", "the organisers' page (Faculty of Applied Mathematics and Informatics, Belarusian State "
                        "University): the XXI Western Subregional Contest of 31 October - 2 November 2018, 'as always, more "
                        "than 150 students came', with its results; the 2016 edition was held in Minsk by the same page and "
                        "the subregion page gives Minsk as host city in every copy",
                        held("http://fpmi.bsu.by/ru/main.aspx?guid=24011",
                             "west-neerc/west-neerc-2018/website/2026-12-10-page-3be9d9b4/files/e82aaefe9de95070.aspx", "2019-09-16")),
    "west-neerc-2020": ("online:by-minsk", "the organisers' page (Faculty of Applied Mathematics and Informatics, "
                        "Belarusian State University): the Belarus and Baltics championship, the quarterfinal for Belarus, "
                        "Kaliningrad and Latvia, on 14 November 2020 at 10:00 (Minsk) 'online on the iRunner2 testing system'",
                        held("http://fpmi.bsu.by/ru/main.aspx?guid=24011", "west-neerc/west-neerc-2020/website/2026-11-26-wayback-a99679ff")),
    "west-siberia-2008": ("ru-novosibirsk", nb("the 2007 edition took place in Novosibirsk (subregion page, copy of "
                          "2007-11-24) and the 2009 edition was announced there (copy of 2009-10-13)", "every copy gives "
                          "Novosibirsk and Novosibirsk State Technical University as hosts"),
                          f"{sp('west-siberian|20071124014843')}; {sp('west-siberian|20091013120342')}"),
    "west-siberia-2009": (NSTU, f"{page(WSI, 'west-siberian|20091013120342')}, five days before the contest: 'will take "
                          "place in Novosibirsk on October 18, 2009', host university Novosibirsk State Technical University",
                          sp("west-siberian|20091013120342")),
    "west-siberia-2010": ("ru-novosibirsk", nb("the editions of 2009 (announced) and 2011 (took place) were in "
                          "Novosibirsk by the subregion page (copies of 2009-10-13 and 2011-11-14)", "the news of the "
                          "host's olympiad site (olymp.nstu.ru, 9 October 2010): 'Наш четвертьфинал ACM состоится 30 октября "
                          "2010 г.' (our ACM quarterfinal takes place on 30 October 2010)"),
                          f"{sp('west-siberian|20091013120342')}; {sp('west-siberian|20111114181406')}; "
                          + held("http://www.olymp.nstu.ru/main/news", "west-siberia/west-siberia-2010/website/2026-11-27-wayback-d81facd7/files/17dac8c6616f7e27.html", "2010-10-27")),
    "west-siberia-2011": (NSTU, f"{page(WSI, 'west-siberian|20111114181406')}: 'took place in Novosibirsk on October 29, "
                          "2011', host university Novosibirsk State Technical University", sp("west-siberian|20111114181406")),
    "west-siberia-2012": ("ru-novosibirsk", nb("the 2011 edition took place in Novosibirsk (subregion page, copy of "
                          "2011-11-14) and the 2013 edition was held there by the page of its time (copy of 2013-12-11)",
                          "every copy gives Novosibirsk and Novosibirsk State Technical University as hosts"),
                          f"{sp('west-siberian|20111114181406')}; {sp('west-siberian|20131211230620')}"),
    "west-siberia-2013": (NSTU, f"{page(WSI, 'west-siberian|20131211230620')}, after the contest: 'will take place in "
                          "Novosibirsk on October 26, 2013', host university Novosibirsk State Technical University",
                          sp("west-siberian|20131211230620")),
}
for _y, _n, _d in ((2014, 34, "November 8, 2014"), (2015, 39, "October 31, 2015"), (2016, 42, "October 29, 2016"),
                   (2017, 45, "October 28, 2017"), (2018, 48, "November 10, 2018")):
    _p = {2014: "354d858c", 2015: "25434e53", 2016: "d11c8756", 2017: "88a0ff41", 2018: "e4d9c67e"}[_y]
    CONFIRMED[f"west-siberia-{_y}"] = (NSTU, f"the problem set's running heads: 'ACM ICPC {_y}, West Siberian Subregional "
                                       f"Contest, Novosibirsk, {_d}' and 'Novosibirsk {_y}, NSTU'",
                                       held(f"https://olymp.nstu.ru/contests/downloadproblems/{_n}",
                                            f"west-siberia/west-siberia-{_y}/problemset/20261102-live-{_p}/page.pdf"))

MARATONA = "https://maratona.sbc.org.br/hist/{y}/index.html"
CONFIRMED.update({
    # ---- other series ----
    "aec-2017": ("cn-shanghai-university", "the host's contest website (icpc.shu.edu.cn, Shanghai University): the 2017 "
                 "EC-Final's participant list, registration, security-check and live-video notices, and the travel page to "
                 "its Baoshan campus", held("http://icpc.shu.edu.cn/", "aec/aec-2017/website/2026-10-20-wayback-7831b4b5")),
    "bapc-2008": ("nl-delft-university-technology", "the score table headed 'Benelux Algorithm Programming Contest 2008, "
                  "Delft (2008-10-25)', on the website of the contest run by CHipCie of the Delft University of Technology",
                  held("https://2008.bapc.eu/score.html", "bapc/bapc-2008/scoreboard/2026-09-01-live-a85a7125/score.html")),
    "bapc-2015": ("nl-leiden-university", "the contest's website: held in Leiden on Saturday 24 October, the venue a "
                  "building of the Leiden Faculty of Law; the solution slides' title page names Universiteit Leiden and 24 "
                  "October 2015", held("http://2015.bapc.eu/", "bapc/bapc-2015/website/2026-10-20-wayback-1d175189") + "; "
                  + held("http://2015.bapc.eu/problems/bapc2015-solutions.pdf",
                         "bapc/bapc-2015/editorial/20200929-wayback-9b127836/bapc2015-solutions.pdf")),
    "brazil-2008": ("br-vila-velha-centro-universitario", "the Maratona's page of 2008: the Brazilian final on 14 and 15 "
                    "November 2008 at the Centro Universitário de Vila Velha",
                    held(MARATONA.format(y=2008), "brazil/brazil-2008/website/2026-09-02-live-d86fded5")),
    "brazil-2009": ("br-campinas-unicamp", "the Maratona's page of 2009: the Brazilian final on 23 and 24 October 2009 at "
                    "the Instituto de Computação of Unicamp",
                    held(MARATONA.format(y=2009), "brazil/brazil-2009/website/2026-09-02-live-63608638")),
    "brazil-2010": ("br-joinville-udesc", "the Maratona's page of 2010: the Brazilian final on 22 and 23 October 2010 at "
                    "UDESC in Joinville", held(MARATONA.format(y=2010), "brazil/brazil-2010/website/2026-09-02-live-10c480c6")),
    "brazil-2011": ("br-goiania-ufg", "the Maratona's page of 2011: the Brazilian final on 4 and 5 November 2011 at UFG in "
                    "Goiânia", held(MARATONA.format(y=2011), "brazil/brazil-2011/website/2026-09-02-live-b26bdbcc")),
    "brazil-2012": ("br-londrina", "the Maratona's page of 2012: the Brazilian final on 9 and 10 November 2012 in "
                    "Londrina, at the Ney Braga events park (not at UEL, where the CMS group pointed)",
                    held(MARATONA.format(y=2012), "brazil/brazil-2012/website/2026-09-02-live-81922514")),
    "brazil-2013": ("br-uberlandia", "the Maratona's page of 2013: the Brazilian final on 8 and 9 November 2013 in "
                    "Uberlândia, Minas Gerais, at UniAlgar",
                    held(MARATONA.format(y=2013), "brazil/brazil-2013/website/2026-09-02-live-7610c0c5")),
    "brazil-2017": ("br-foz-do-iguacu", "the Maratona's page of 2017: 'A final brasileira de 2017 foi realizada em Foz do "
                    "Iguaçu, PR, com realização da UNILA, Unioeste e do Parque Tecnológico de Itaipu' (held in Foz do Iguaçu)",
                    held(MARATONA.format(y=2017), "brazil/brazil-2017/website/2026-12-04-live-01fcb025/files/82d8d08487400e84.html")),
    "brazil-2018": ("br-salvador-cimatec", "the website of the 2018 Brazilian final: held in Salvador, Bahia, on 9 and 10 "
                    "November 2018 at the SENAI CIMATEC events centre, organised with UFBA; the Maratona's results page says "
                    "the same", held("http://maratona.dcc.ufba.br/nacional2018/", "brazil/brazil-2018/website/2026-09-02-live-5c703334")),
    "brazil-2019": ("br-campina-grande-unifacisa", "the Maratona's results page of 2019: the Brazilian final held in Campina "
                    "Grande, Paraíba, hosted by Unifacisa",
                    held("http://maratona.ime.usp.br/result19.html", "brazil/brazil-2019/standings/20260901-live-c26c396f/result19.html")),
    "brazil-2023": ("br-chapeco-unoesc", "the Maratona's page of 2023: the Brazilian final held in Chapecó, Santa Catarina, "
                    "hosted by UNOESC", held("https://maratona.sbc.org.br/hist/2023/", "brazil/brazil-2023/website/2026-09-04-wayback-e3e106de")),
    "brazil-2026": ("br-uberlandia", "the Maratona's page on the final (copy after it): 'A final Brasileira em 2026 vai "
                    "acontecer em Uberlândia! Data: 5 a 8 de novembro de 2026'",
                    held("https://maratona.sbc.org.br/final.html", "brazil/brazil-2026/website/2026-12-04-live-97b66de5/files/62b74ab29dc74b05.html")),
    "caribbean-2011": ("cu-havana-uci", "the Caribbean Finals' website as it stood after the contest: 'Tercera edición el 4 "
                       "y 5 de noviembre de 2011 en la UCI' (third edition, 4 and 5 November 2011, at the UCI)",
                       held("http://finalcaribe.wordpress.com/", "caribbean/caribbean-2011/standings/20111128-wayback-44411b0f/page.html", "2011-11-28")),
    "central-america-2014": ("mx-guadalajara-iteso", "the blog of the ACM chapter of ITESO, host of the 2014 regional: the "
                             "agenda places the contest in Sala T120/121, ITESO",
                             held("http://blogs.iteso.mx/acm", "central-america/central-america-2014/website/2026-11-26-wayback-0270da9d")),
    "cerc-2008": ("pl-wroc-aw-university", "the CEPC'08 website (Institute of Computer Science, University of Wrocław): held "
                  "on 28-30 November 2008, with its venue page; the CEPC'09 site lists 'CEPC 2008 Uniwersytet Wrocławski'",
                  held("http://cepc08.ii.uni.wroc.pl/index.html", "cerc/cerc-2008/website/2026-09-03-wayback-2c372336") + "; "
                  + held("http://cepc09.ii.uni.wroc.pl/previous.html", "cerc/cerc-2009/website/2026-09-03-wayback-06c9ef6c/files/77e75452721b4909.html")),
    "cerc-2009": ("pl-wroc-aw", "the CEPC'09 website (Institute of Computer Science, University of Wrocław): every page "
                  "headed 'CEPC'09, November 6-8, 2009, Wrocław, Poland'",
                  held("http://cepc09.ii.uni.wroc.pl/index.html", "cerc/cerc-2009/website/2026-09-03-wayback-06c9ef6c")),
    "dhaka-2025": ("bd-dhaka-bubt", "the contest's website, hosted by Bangladesh University of Business and Technology (BUBT), "
                   "with the onsite contest on 20 December; the problem set's cover names BUBT as host",
                   held("http://icpc.bubt.edu.bd", "dhaka/dhaka-2025/website/2026-09-05-live-1b83995f") + "; "
                   + held("https://icpc.bubt.edu.bd/assets/files/problem_set_2025_dhaka_site.pdf",
                          "dhaka/dhaka-2025/problemset/20261101-live-fa3523a0/problem_set_2025_dhaka_site.pdf")),
    "hefei-2023": ("cn-hefei", "the problem set's running head: 'The 2023 ICPC Asia Hefei Regional Contest, Hefei, China, "
                   "26 November 2023'",
                   held("https://icpcarchive.github.io/Asia%20East%20Continent%20Contests/Hefei/2023%20Asia%20Hefei%20Regional%20Contest/problems.pdf",
                        "hefei/hefei-2023/problemset/20261101-live-233f8089/problems.pdf")),
    "japan-1999": ("jp-kyoto", "the problem set's running head: 'ACM International Collegiate Programming Contest, Asia "
                   "Regional Contest, Kyoto, 1999-12-04'",
                   held("http://icpc.baylor.edu/past/icpc2000/regionals/Kyoto99/problems.pdf",
                        "japan/japan-1999/problemset/20041117-wayback-a8b860d2/problems.pdf")),
    "kabul-2017": ("af-kabul-kateb", "the contest's website by its host, Kateb University: the schedule of 9 and 10 "
                   "November 2017 and the results page of the contest of 10 November",
                   held("http://kateb.edu.af/icpc_kabul_regional/", "kabul/kabul-2017/website/2026-10-20-wayback-41600ef9") + "; "
                   + held("http://kateb.edu.af/icpc_kabul_regional/result.php", "kabul/kabul-2017/standings/2026-09-01-wayback-28aaf754/page.html")),
    "kabul-2018": ("af-kabul-kateb", "the contest's website (July 2018, before the contest): the 2018 Asia-Kabul regional "
                   "hosted by Kateb University; the editions of 2017 and 2019 were held there",
                   held("http://icpc.kateb.edu.af/", "kabul/kabul-2018/website/2026-10-20-wayback-0bdbaeaa")),
    "kabul-2019": ("af-kabul-kateb", "the host's results page (Kateb University) with the standings of the 2019 Asia Kabul "
                   "regional, and the contest's website hosted by Kateb University",
                   held("https://kateb.edu.af/icpc/results/results2019.php", "kabul/kabul-2019/standings/2026-09-01-wayback-dcb65575/page.html")),
    "kharagpur-2012": ("in-kharagpur-indian", "the contest's website: IIT Kharagpur 'plays host to this year's contest'",
                       held("http://acm.iitkgp.ac.in/", "kharagpur/kharagpur-2012/website/2026-10-20-wayback-8d8ac652")),
    "korea-2024": ("kr-seoul-kintex", "the regional's page on icpckorea.org: the Seoul onsite contest of 22-23 November "
                   "2024, venue KINTEX", held("https://icpckorea.org/2024-seoul/regional", "korea/korea-2024/website/2026-09-04-live-8f811202")),
    "korea-2025": ("kr-busan-bexco", "the regional's page on icpckorea.org: the Seoul onsite contest of 21-22 November "
                   "2025, venue BEXCO Exhibition 2 Hall 5A, Busan",
                   held("https://icpckorea.org/2025-seoul/regional", "korea/korea-2025/website/2026-09-04-live-22dcceb0")),
    "manila-2011": ("ph-quezon-city-upittc", "the updated team ranking: 'ACM ICPC Asia Manila Onsite Contest, 1-2 December "
                    "2011, UPITTC, Quezon City, Philippines'",
                    held("http://www.math.admu.edu.ph/acm/teamrankingdec82011.pdf",
                         "manila/manila-2011/standings/2026-09-01-wayback-e5ae6d6f/teamrankingdec82011.pdf")),
    "manila-2025": ("ph-quezon-city-ateneo-manila", "the contest's website, hosted by the Ateneo de Manila University: the "
                    "schedule puts the contest proper of 10 December 2025 in The Loft, Areté, and the ceremonies in Leong "
                    "Hall", held("https://icpc.ateneo.edu/schedule.html", "manila/manila-2025/website/2026-09-04-live-dde33331/files/cb0d0c1ba3d1b4d4.html")),
    "nac-2020": ("us-atlanta-georgia", "a post-contest report (UT Austin news, 26 February 2020): the NAC 'in Atlanta, "
                 "Georgia, hosted by Georgia Tech' on 22 February 2020 (found on the web 2026-12-12; added as a report)",
                 "https://www.cs.utexas.edu/news/2020/ut-programming-team-competes-icpc-north-america-championship"),
    "nac-2021": ("online:us-orlando-ucf", "the NAC website's FAQ of 2021: 'The NAC 2021 will be online. The contest was "
                 "originally planned for Orlando, Florida hosted by the University of Central Florida'; its rules: 'held "
                 "online, ... hosted by the University of Central Florida'",
                 held("https://nac.icpc.global/history/year2021/faq/", "nac/nac-2021/website/2026-09-04-live-b9878add/files/489dcd00d1f7b324.html")
                 + "; " + held("https://nac.icpc.global/history/year2022/rules/", "nac/nac-2022/website/2026-09-04-live-ced59e08/files/d780bfe59b7f745b.html")),
    "nac-2022": ("us-orlando-ucf", "a post-contest report (UCF news, 31 May 2022): the championship 'at the University of "
                 "Central Florida over Memorial Day weekend', 'UCF hosted the event', on campus (found on the web "
                 "2026-12-12; added as a report)",
                 "https://www.ucf.edu/news/ucf-students-wins-bronze-at-2022-north-america-collegiate-programming-contest-advance-to-world-finals/"),
    "nac-2023": ("us-orlando-ucf", "the NAC website's page of 2023: the participants' official programme in the UCF Mobile "
                 "app with 'an interactive map of the UCF campus', team onsite registration times",
                 held("https://nac.icpc.global/history/year2023/", "nac/nac-2023/website/2026-09-04-live-97c016e5/files/b446ae04ec95a1d5.html")),
    "nac-2024": ("us-orlando-ucf", "the NAC website's page of 2024: 'May 23-28, 2024, Hosted by University of Central "
                 "Florida (UCF)', with its medallists",
                 held("https://nac.icpc.global/year2024/", "nac/nac-2024/website/2026-09-04-live-c0b7d09e/files/8de23a1d7a6447c7.html")),
    "nac-2025": ("us-orlando", "a post-contest report (Illinois Siebel School news, 29 May 2025): the North American "
                 "Championship 'in Orlando, FL' (found on the web 2026-12-12; added as a report); the NAC website's page of "
                 "2025 lists team onsite registration times",
                 "https://siebelschool.illinois.edu/news/ICPC-2025; "
                 + held("https://nac.icpc.global/year2025/", "nac/nac-2025/website/2026-09-04-live-4cafd4cb/files/c5b008bd69a2b849.html")),
    "nac-2026": ("us-orlando-ucf", "the NAC website as it stood after the 2026 contest: the team onsite registration "
                 "schedule and the 2026 results, and its sponsors page: '2026 ICPC NAC-NAPC HOST University of Central "
                 "Florida' (its College of Engineering and Computer Science in Orlando)",
                 held("https://nac.icpc.global/", "nac/nac-2026/website/2026-09-04-live-bb3716de/files/aded38a74e33aaa7.html")
                 + "; " + held("https://nac.icpc.global/history/year2022/sponsors/", "nac/nac-2022/website/2026-09-04-live-ced59e08/files/0d25b085b98bd9c3.html")),
    "naq-2012": ("online", "the qualifier's page: every registered team logs in to the Kattis contest system from its own "
                 "site ('pictures of the contest at your site'); the later editions call the qualifier an online "
                 "(distributed) contest",
                 held("http://cs.baylor.edu/~hamerly/icpc/qualifier_2012/", "naq/naq-2012/website/2026-09-04-live-8488ec5b/files/dd6ec955fdbb86c5.html")),
    "naq-2013": ("online", "the qualifier's page: an online contest held on October 5, 2013 on Kattis",
                 held("http://cs.baylor.edu/~hamerly/icpc/qualifier_2013/", "naq/naq-2013/website/2026-09-05-live-30c2aae3/files/57148bee6dd20ced.html")),
    "naq-2014": ("online", "the qualifier's page: 'The North America Qualifier is an online (distributed) programming "
                 "contest', held on September 27, 2014",
                 held("http://cs.baylor.edu/~hamerly/icpc/qualifier_2014", "naq/naq-2014/website/2026-09-04-live-ec86868a/files/f463d5022f1ff9ca.html")),
    "nena-atlantic-2009": ("ca-halifax-dalhousie", "the website of the APICS Conference 2009 at Dalhousie University, with "
                           "which the annual ACM programming contest was held",
                           held("http://sites.cs.dal.ca/apics/acm", "nena-atlantic/nena-atlantic-2009/website/2026-09-05-wayback-78475005")),
    "nena-atlantic-2012": ("ca-sackville-mount-allison", "the problem set's cover: Mount Allison University as host, "
                           "October 12, 2012",
                           held("https://scienceatlantic.ca/wp/site/wp-content/uploads/2014/07/Problems12.pdf",
                                "nena-atlantic/nena-atlantic-2012/problemset/20261102-live-ac8617c7/Problems12.pdf")),
    "nena-atlantic-2017": ("ca-fredericton-new-brunswick", "the website of the 2017 Atlantic Universities Mathematics, "
                           "Statistics and Computer Science Conference, at the University of New Brunswick, Fredericton, 13 "
                           "and 14 October 2017, with its CS contest",
                           held("http://www.cs.unb.ca/sa2017/#cs-contest", "nena-atlantic/nena-atlantic-2017/website/2026-09-05-live-0b107eb1")),
    "nena-atlantic-2018": ("ca-moncton-universite", "the problem set's heading: '2018 Atlantic Canadian Preliminary "
                           "Contest, Université de Moncton, October 12th, 2018'",
                           held("https://scienceatlantic.ca/wp-content/uploads/problems.pdf",
                                "nena-atlantic/nena-atlantic-2018/problemset/20261102-live-99fb7c63/problems.pdf")),
    "nena-atlantic-2019": ("ca-halifax-dalhousie", "the website of the 2019 Atlantic Universities Mathematics, Statistics "
                           "and Computer Science Conference, held at Dalhousie University, Halifax, 25-27 October 2019",
                           held("https://dpc.cs.dal.ca/sa2019", "nena-atlantic/nena-atlantic-2019/website/2026-09-04-live-88998145")),
    "nena-central-2011": ("us-springfield-ma-western-new-england", "the problem set's heading: 'Northeast Regional "
                          "Preliminary Competition ..., Western New England University Site, Springfield, MA, October 22, 2011'",
                          held("https://www.cs.rit.edu/~icpc/questions/2011/WNEC_2011.pdf",
                               "nena-central/nena-central-2011/problemset/20261102-live-561fff73/WNEC_2011.pdf")),
    "nena-central-2012": ("us-springfield-ma-western-new-england", "the problem set's heading: 'Northeast Regional "
                          "Preliminary Competition ..., Western New England University Site, Springfield, MA, October 20, 2012'",
                          held("https://www.cs.rit.edu/~icpc/questions/2012/WNEC_2012.pdf",
                               "nena-central/nena-central-2012/problemset/20261102-live-ce3ef750/WNEC_2012.pdf")),
    "nena-central-2013": ("us-springfield-ma-western-new-england", "the problem set's heading: 'Northeast Regional "
                          "Preliminary Competition ..., Western New England University Site, Springfield, MA, October 5, 2013'",
                          held("https://www.cs.rit.edu/~icpc/questions/2013/WNE_2013.pdf",
                               "nena-central/nena-central-2013/problemset/20261102-live-6c3c95d4/WNE_2013.pdf")),
    "nena-central-2015": ("us-springfield-ma-western-new-england", "the problem set's heading: 'Northeast Regional "
                          "Preliminary Competition ..., Western New England University Site, Springfield, MA, October 24, 2015'",
                          held("https://www.cs.rit.edu/~icpc/questions/2015/WNE_2015.pdf",
                               "nena-central/nena-central-2015/problemset/20261102-live-d73b3533/WNE_2015.pdf")),
    "nena-north-2015": ("us-potsdam-clarkson", "the problem set's cover: the 2015 ICPC Northeast North America Preliminary, "
                        "Saturday, October 17, 2015, Applied CS Labs, Science Center 334-336, Clarkson University",
                        held("https://www.cs.rit.edu/~icpc/questions/2015/Clarkson_2015.pdf",
                             "nena-north/nena-north-2015/problemset/20261115-live-a77d64c9/Clarkson_2015.pdf")),
    "nena-north-2016": ("us-potsdam", nb("the editions of 2015 (its problem set's cover) and 2018 (the host chapter's "
                        "page) were at Clarkson University, Potsdam", "the series is the Clarkson site of the Northeast "
                        "preliminaries"), held("https://www.cs.rit.edu/~icpc/questions/2015/Clarkson_2015.pdf",
                        "nena-north/nena-north-2015/problemset/20261115-live-a77d64c9/Clarkson_2015.pdf") + "; "
                        + held("http://people.clarkson.edu/clubs/acm/icpc2018.htm", "nena-north/nena-north-2018/website/2026-09-05-wayback-580acc19")),
    "nena-north-2017": ("us-potsdam", nb("the editions of 2015 (its problem set's cover) and 2018 (the host chapter's "
                        "page) were at Clarkson University, Potsdam", "the series is the Clarkson site of the Northeast "
                        "preliminaries"), held("https://www.cs.rit.edu/~icpc/questions/2015/Clarkson_2015.pdf",
                        "nena-north/nena-north-2015/problemset/20261115-live-a77d64c9/Clarkson_2015.pdf") + "; "
                        + held("http://people.clarkson.edu/clubs/acm/icpc2018.htm", "nena-north/nena-north-2018/website/2026-09-05-wayback-580acc19")),
    "nena-north-2018": ("us-potsdam-clarkson", "the page of the Clarkson ACM chapter for its preliminary contest: October "
                        "13, 2018, Applied Computing Labs, Science Center 334-336, Clarkson University",
                        held("http://people.clarkson.edu/clubs/acm/icpc2018.htm", "nena-north/nena-north-2018/website/2026-09-05-wayback-580acc19")),
    "shanghai-2011": ("cn-shanghai-fudan", "the UVa Online Judge's contest page: 'ACM ICPC 2011 Asia Shanghai Regional "
                      "Semilive hosted by Fudan University'; the onsite board of acmicpc.info is filed as fdu_onsite",
                      held("https://onlinejudge.org/contests/286-31a1dc35/", "shanghai/shanghai-2011/problemset/20261102-live-6067c9ca/page.html")),
    "south-pacific-2014": ("au-sydney-unsw", "the website of the 2014 South Pacific Region Finals in Sydney, 26-28 "
                           "September, hosted by UNSW: venue the K17 Building, UNSW Australia, Kensington; the results page "
                           "says the finalists met in Sydney on 26 September",
                           held("http://cgi.cse.unsw.edu.au/~elgindyh/SPRPC/", "south-pacific/south-pacific-2014/website/2026-11-22-wayback-87bda9a4")
                           + "; " + held("https://sppcontests.org/archive/2014-icpc-results/", "south-pacific/south-pacific-2014/scoreboard/2026-09-01-live-03d42d6c/page.html")),
    "south-pacific-2015": ("nz-auckland-aut", "the results page's account of the 2015 Regional Finals: in Auckland, "
                           "25-27 September, hosted by AUT University, at AUT's Tech Central",
                           held("https://sppcontests.org/archive/2015-icpc-results/", "south-pacific/south-pacific-2015/standings/20250709-wayback-36be9a70/page.html")),
    "thailand-2009": ("th-phuket-prince-songkla", "the problem set's cover: host Prince of Songkla University, Phuket "
                      "Campus, 4 November 2009",
                      held("http://www.acmicpc-thailand.org/asia/2009/ContestResult/acm-icpc-phuket-2009-contest-pb-final.pdf",
                           "thailand/thailand-2009/problemset/20110903-wayback-0063369b/acm-icpc-phuket-2009-contest-pb-final.pdf")),
    "vietnam-2019": ("vn-da-nang-da-nang-university-of-science-and-technology", "the organisers' website: the 2019 Asia "
                     "Danang regional on 5-6 December 2019 at the University of Danang - University of Science and "
                     "Technology, with its day programme",
                     held("http://acm-icpc.olp.vn/", "vietnam/vietnam-2019/website/2026-09-05-wayback-22d5c027")),
    "xian-2014": ("cn-xian-nwpu", "the Codeforces gym's About box: held on 25 and 26 October 2014, hosted by "
                  "Northwestern Polytechnical University in Xi'an; the onsite board of acmicpc.info is filed as nwpu_onsite",
                  held("https://codeforces.com/gym/100548", "xian/xian-2014/problemset/20150206-wayback-9036da81/page.html")),
})

# Post-contest reports found on the web for this check: added to the contest as `report` sources.
ADD = {
    "nac-2020": ["https://www.cs.utexas.edu/news/2020/ut-programming-team-competes-icpc-north-america-championship"],
    "nac-2022": ["https://www.ucf.edu/news/ucf-students-wins-bronze-at-2022-north-america-collegiate-programming-contest-advance-to-world-finals/"],
    "nac-2025": ["https://siebelschool.illinois.edu/news/ICPC-2025"],
}

NO_DOC = "no document we hold names the place"
CARIB_NAT = ("a multi-site contest (one national final per country); no document we hold names its sites, only the CMS "
             "groups and the results boards")
# contest: why the place is wanted (the CMS groups said what the record keeps in data/administrative-sites-removed-2026-12-12.json)
DROPPED = {
    "armenia-2020": PANDEMIC, "armenia-2021": PANDEMIC + " (the subregion page announced Yerevan; the shared statements "
                    "of the North-Western contest that day say Online)",
    "azerbaijan-2012": f"{NO_DOC}; the host moved between the editions around it (Baku, Baku State University, to 2011; "
                       "Khirdalan, Qafqaz University, from 2013)",
    "azerbaijan-2017": f"{NO_DOC}; the host moved between the editions around it (Khirdalan in 2016; Baku, Baku Engineering "
                       "University, in 2018)",
    "azerbaijan-2020": PANDEMIC,
    "caribbean-2010": f"{NO_DOC}: the Caribbean Finals' site places the third edition (2011) at the UCI, but says nothing of "
                      "this one",
    "central-russia-2017": f"{NO_DOC}; the host moved from Rybinsk (to 2016) to Yaroslavl (from 2018) around it",
    "central-russia-2020": PANDEMIC, "central-russia-2021": PANDEMIC,
    "cuba-2010": f"{NO_DOC} (only the CMS standings)",
    "dhaka-2026": "an upcoming contest; no copy of its website held",
    "georgia-2020": PANDEMIC, "georgia-2021": PANDEMIC + " (the subregion page announced Tbilisi and Kutaisi)",
    "kabul-2020": PANDEMIC + " (the website's countdown to 5 August 2021, ten days before Kabul fell)",
    "kabul-2023": f"{NO_DOC} (only the CMS standings)", "kabul-2024": f"{NO_DOC} (only the CMS standings)",
    "kazakhstan-2020": PANDEMIC, "kazakhstan-2021": PANDEMIC + " (the subregion page announced Almaty and Astana)",
    "kyrgyzstan-2020": PANDEMIC, "kyrgyzstan-2021": PANDEMIC,
    "lebanon-2009": f"{NO_DOC} (no source at all); the CMS group named only the country",
    "lebanon-2010": f"{NO_DOC}; the CMS group named only the country",
    "moscow-2020": PANDEMIC + " (the Codeforces gym's About box gives Moscow as host city)",
    "moscow-2021": PANDEMIC + " (the Codeforces gym's About box gives Moscow as host city)",
    "moscow-2022": "the contest's website puts the on-site main round at FizTekhPark and gives no city; FizTekhPark is the "
                   "MIPT technopark, not necessarily in Moscow (2015-2017 had a site in Dolgoprudny)",
    "moscow-2023": "the contest's website says the main round of 26 November 2023 was on site but names no venue",
    "nac-2027": "an upcoming contest",
    "nena-atlantic-2013": f"{NO_DOC}; the Atlantic preliminary moves between universities every year",
    "nena-atlantic-2015": f"{NO_DOC}; the Atlantic preliminary moves between universities every year",
    "north-russia-2020": PANDEMIC + " (the statements are headed St Petersburg; the CMS called the contest online)",
    "poland-2026": "an upcoming contest; the CMS group named only the country",
    "shanghai-2024": f"{NO_DOC}: the boards and the Beijing headquarters' notices name the regional 'Shanghai' (上海站, "
                     "Shànghǎi zhàn, 'Shanghai site'), which is the contest's name, not its venue",
    "south-pacific-2018": f"{NO_DOC}: the results page and the problem set name no venue; the Regional Finals moved between "
                          "Sydney and Auckland",
    "south-pacific-2019": f"{NO_DOC}: the results pages and the problem set name no venue; the Regional Finals moved between "
                          "Sydney and Auckland",
    "south-russia-2021": PANDEMIC + " (the subregion page of its time says Online for the season's first round)",
    "thailand-2025": f"{NO_DOC}: the contest report and the boards name the contest 'Asia Bangkok', its name, not its venue "
                     "(the Seoul regional of 2025 ran in Busan)",
    "ukraine-2026": "a contest of four regional sites; no document we hold names them",
    "uzbekistan-2015": f"{NO_DOC}; the 2016 edition ran online, so the editions around it do not settle it",
    "uzbekistan-2017": f"{NO_DOC}",
    "uzbekistan-2018": "the subregion page announced Tashkent (copy of 2018-11-14, never updated), but it also said 'in "
                       "Tashkent' of the 2016 edition, which ran online; the board holds 141 teams of Uzbekistan and Tajikistan",
    "uzbekistan-2019": NO_DOC, "uzbekistan-2020": PANDEMIC, "uzbekistan-2021": PANDEMIC,
    "uzbekistan-2022": NO_DOC, "uzbekistan-2023": NO_DOC, "uzbekistan-2024": NO_DOC,
    "vietnam-2020": PANDEMIC + " (the statements' banner names Can Tho University, 11 December 2020)",
    "vietnam-2026": "an upcoming contest; the CMS group named only the country",
    "west-siberia-2020": PANDEMIC + " (the statements are headed 'Novosibirsk, November 21, 2020', 'NSTU')",
    "west-siberia-2021": PANDEMIC + " (the statements are headed 'Novosibirsk, November 27, 2021', 'NSTU')",
}
for _y in range(2013, 2020):
    DROPPED[f"caribbean-national-{_y}"] = CARIB_NAT
for _y in (2008, 2009, 2010, 2011, 2012, 2014, 2015, 2016, 2017):
    DROPPED[f"kyrgyzstan-{_y}"] = (f"{NO_DOC}: our copies of the Kyrgyzstan subregion page are of 2004-2006, 2013 and "
                                   "2018-2019, none within two years on both sides of this edition")
for _y in (2022, 2023, 2024):
    DROPPED[f"kyrgyzstan-{_y}"] = f"{NO_DOC}: the KRSU judge's boards do not say where the teams sat"


def git_dirty() -> set[str] | None:
    """The paths under series/ and locations.yaml with uncommitted changes (one `git status` call); None when ROOT is
    not a git work tree (nothing to compare with: every file counts as clean)."""
    try:
        r = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--untracked-files=no", "--",
                            "series", "locations.yaml"], capture_output=True, text=True, timeout=170)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    return {line[3:].strip().split(" -> ")[-1] for line in r.stdout.splitlines() if line.strip()}


def as_nodes(nodes) -> tuple:
    return (nodes,) if isinstance(nodes, str) else tuple(nodes)


def site_entries(nodes) -> list[dict]:
    out = []
    for n in as_nodes(nodes):
        if n == "online":
            out.append({"type": "online"})
        elif n.startswith("online:"):
            out.append({"location": n.split(":", 1)[1], "type": "online"})
        else:
            out.append({"location": n})
    return out


def node_ids(nodes) -> list[str]:
    return [n.split(":", 1)[1] if n.startswith("online:") else n for n in as_nodes(nodes) if n != "online"]


def place_text(nodes, loc: dict, new: dict) -> str:
    def name(n):
        node = loc.get(n) or new[n]
        if node["type"] == "institution":
            city = loc.get(node["parent"]) or new[node["parent"]]
            return f"{node['name']} ({city['name']})"
        return node["name"]
    parts = []
    for n in as_nodes(nodes):
        if n == "online":
            parts.append("online")
        elif n.startswith("online:"):
            parts.append(f"online, organised from {name(n.split(':', 1)[1])}")
        else:
            parts.append(name(n))
    return "; ".join(parts)


def evidence_kind(nodes, text: str) -> str:
    if any(n == "online" or n.startswith("online:") for n in as_nodes(nodes)):
        return "a document says it ran online"
    if text.startswith("a reasoned check against neighbouring editions"):
        return "reasoned check against neighbouring editions"
    if "found on the web" in text:
        return "post-contest report found on the web (added as a report source)"
    if "subregion page" in text and not text.startswith("the problem set"):
        return "subregion page of the Northern Eurasia site"
    if "running head" in text or "cover" in text or "heading" in text or "team ranking" in text or "score table" in text:
        return "statement, standings or ranking header"
    return "website or report of the organisers"


def put(c: dict, key: str, value) -> None:
    """c[key] = value in place; a new key goes where the catalogue's key order has it (catalogue.CONTEST_KEY_ORDER)."""
    if key in c:
        c[key] = value
        return
    order = list(cat.CONTEST_KEY_ORDER)
    after = set(order[order.index(key) + 1:]) if key in order else set()
    items = list(c.items())
    at = next((i for i, (k, _v) in enumerate(items) if k in after), len(items))
    items.insert(at, (key, value))
    c.clear()
    c.update(items)


def add_line(c: dict, line: str) -> bool:
    prov = list(c.get("provenance") or [])
    if line in prov:
        return False
    put(c, "provenance", prov + [line])
    return True


def sha(p: Path) -> str | None:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def insert_nodes(doc: dict, new_nodes: list[tuple]) -> None:
    """NEW nodes into the tree in tree order: before the first later sibling, else after the parent's subtree."""
    L = doc["locations"]
    ids = {n["id"] for n in L}
    for nid, name, typ, parent, gid, aliases in new_nodes:
        if nid in ids:
            continue
        node = {"id": nid, "name": name, "type": typ, "parent": parent}
        if gid:
            node["geonameid"] = gid
        if aliases:
            node["aliases"] = aliases
        par = {n["id"]: n.get("parent") for n in L}

        def under(x, top):
            while x:
                if x == top:
                    return True
                x = par.get(x)
            return False
        pi = next(i for i, n in enumerate(L) if n["id"] == parent)
        end = pi + 1
        while end < len(L) and under(L[end]["id"], parent):
            end += 1
        at = next((i for i in range(pi + 1, end) if L[i].get("parent") == parent and L[i]["id"] > nid), end)
        L.insert(at, node)
        ids.add(nid)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="write the series files, locations.yaml and the record")
    a = ap.parse_args()

    LOC = load_locations()
    new_by_id = {n[0]: {"id": n[0], "name": n[1], "type": n[2], "parent": n[3]} for n in NEW}
    for nid, _n, _t, parent, _g, _a in NEW:
        assert parent in LOC or parent in new_by_id, (nid, parent)
    assert not set(CONFIRMED) & set(DROPPED), sorted(set(CONFIRMED) & set(DROPPED))
    for cid, (nodes, text, addr) in CONFIRMED.items():
        for n in node_ids(nodes):
            assert n in LOC or n in new_by_id, (cid, n)
        assert text and addr, cid
    for cid in ADD:
        assert cid in CONFIRMED, cid

    series = load_series()
    rows: dict[str, dict] = {}
    for sid, doc in series.items():
        for c in doc["contests"]:
            sites = c.get("sites") or []
            adm = [s for s in sites if s.get("type") == "administrative"]
            other = [s for s in sites if s.get("type") != "administrative"]
            if adm:
                group = ("with-other-sites" if other else
                         "admin-only-placed" if any(s.get("location") for s in adm) else "admin-only-unplaced")
            elif c["id"] in CONFIRMED and other == site_entries(CONFIRMED[c["id"]][0]):
                group = "done"   # applied by an earlier run
            else:
                continue
            rows[c["id"]] = {"series": sid, "contest": c, "adm": adm, "group": group}

    group3 = {cid for cid, r in rows.items() if r["group"] == "admin-only-placed"}
    undecided = sorted(group3 - set(CONFIRMED) - set(DROPPED))
    not_applicable = sorted(cid for cid in CONFIRMED if cid not in group3 and rows.get(cid, {}).get("group") != "done")
    dirty_paths = git_dirty() or set()
    loc_dirty = "locations.yaml" in dirty_paths
    dirty = {sid for sid in {r["series"] for r in rows.values() if r["group"] != "done"}
             if f"series/{sid}.yaml" in dirty_paths}

    record = json.loads(RECORD.read_text()) if RECORD.exists() else {}
    rec_contests = dict(record.get("contests") or {})
    touched, skipped, applied, dropped_now, removed_n = set(), [], [], [], 0
    nodes_needed: set[str] = set()
    added_sources = []
    for cid, r in sorted(rows.items()):
        if r["group"] == "done":
            continue
        sid, c, adm = r["series"], r["contest"], r["adm"]
        conf = CONFIRMED.get(cid) if r["group"] == "admin-only-placed" else None
        needs = [n for n in node_ids(conf[0]) if n not in LOC] if conf else []
        if sid in dirty:
            skipped.append({"contest": cid, "why": f"series/{sid}.yaml has uncommitted changes"})
            continue
        if needs and loc_dirty:
            skipped.append({"contest": cid, "why": f"locations.yaml has uncommitted changes and {needs} are new nodes"})
            continue
        entry = {"series": sid, "group": r["group"], "removed": [dict(s) for s in adm]}
        kept = [s for s in c.get("sites") or [] if s.get("type") != "administrative"]
        removed_n += len(adm)
        if conf:
            nodes, text, addr = conf
            nodes_needed.update(needs)
            new_sites = site_entries(nodes)
            kept = kept + [s for s in new_sites if s not in kept]
            place = place_text(nodes, LOC, new_by_id)
            line = f"location {place} confirmed by {text}, {addr} ({RULING})"
            entry.update({"place": "confirmed", "sites": new_sites, "evidence": text, "address": addr,
                          "kind": evidence_kind(nodes, text)})
            for url in ADD.get(cid, []):
                _s, ch = add_source(c, url, "report")
                if ch:
                    added_sources.append({"contest": cid, "url": url, "role": "report"})
            add_line(c, line)
            applied.append((cid, place, entry["kind"]))
        elif r["group"] == "admin-only-placed":
            why = DROPPED.get(cid) or "not in the table of 2026-12-12 (looked at later): no document confirms the place"
            entry.update({"place": "dropped", "dropped": f"place wanted: {why}"})
            dropped_now.append((cid, why))
        elif r["group"] == "admin-only-unplaced":
            entry["place"] = "none: no group named a place"
        if kept:
            c["sites"] = kept
        else:
            del c["sites"]
        rec_contests[cid] = entry
        touched.add(sid)

    new_nodes = [n for n in NEW if n[0] in nodes_needed]
    by_group: dict[str, int] = {}
    for r in rows.values():
        by_group[r["group"]] = by_group.get(r["group"], 0) + 1
    kinds: dict[str, int] = {}
    for _cid, _p, k in applied:
        kinds[k] = kinds.get(k, 0) + 1
    print(f"administrative entries removed: {removed_n} in {sum(1 for r in rows.values() if r['group'] != 'done') - len(skipped)} "
          f"contests; groups: {dict(sorted(by_group.items()))}")
    print(f"admin-only with a location: {len(group3)}; confirmed {len(applied)}, dropped (place wanted) {len(dropped_now)}; "
          f"by evidence: {dict(sorted(kinds.items(), key=lambda x: -x[1]))}")
    print(f"new nodes: {[n[0] for n in new_nodes]}; report sources added: {len(added_sources)}; series files: {len(touched)}")
    if undecided:
        print(f"NOT IN THE TABLE (dropped, place wanted): {undecided}")
    if not_applicable:
        print(f"CONFIRMED but no longer admin-only (not applied; look at them): {not_applicable}")
    if skipped:
        print(f"SKIPPED ({len(skipped)}): " + "; ".join(f"{s['contest']} ({s['why']})" for s in skipped))
    if not a.write:
        for cid, place, kind in applied:
            print("  confirmed", cid, "|", place, "|", kind)
        for cid, why in dropped_now:
            print("  dropped  ", cid, "|", why[:110])
        print("dry run: nothing written (--write to write)")
        return 0

    new_record = {
        "ruling": ("Fredrik, 2026-12-12: 'We store locations, we don't care about administrative sites at all.' For the "
                   "contests with only administrative entries (option B): keep the city as a physical site only where "
                   "something independent confirms it; drop the rest."),
        "tool": TOOL,
        "groups": {"with-other-sites": "the contest has physical or online sites besides; its administrative entries "
                                       "were dropped",
                   "admin-only-unplaced": "only administrative entries, none with a location",
                   "admin-only-placed": "only administrative entries, at least one with a location: the place was "
                                        "confirmed by a document (or a reasoned check) or dropped ('place wanted')"},
        "contests": dict(sorted(rec_contests.items())),
        "new_nodes": sorted(set(record.get("new_nodes") or []) | {n[0] for n in new_nodes}),
        "added_sources": (record.get("added_sources") or []) + added_sources,
    }
    record_changed = json.dumps(new_record, sort_keys=True) != json.dumps(record, sort_keys=True)
    loc_path = ROOT / "locations.yaml"
    targets = [ROOT / "series" / f"{sid}.yaml" for sid in sorted(touched)]
    if new_nodes:
        targets.append(loc_path)
    if record_changed:
        targets.append(RECORD)
    if not targets:
        print("nothing to write (an earlier run applied everything)")
        return 0
    log = {"tool": TOOL, "root": str(ROOT),
           "files": {str(p.relative_to(ROOT)): {"before": sha(p)} for p in targets}}
    WRITTEN.write_text(json.dumps(log, indent=1) + "\n")
    if new_nodes:
        text = loc_path.read_text()
        hdr = "".join(line for line in text.splitlines(True) if line.startswith("#"))
        ldoc = yaml.safe_load(text)
        insert_nodes(ldoc, new_nodes)
        loc_path.write_text(hdr + yaml.dump(ldoc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100))
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
    if record_changed:
        RECORD.write_text(json.dumps(new_record, indent=1, ensure_ascii=False) + "\n")
    for p in targets:
        log["files"][str(p.relative_to(ROOT))]["after"] = sha(p)
    WRITTEN.write_text(json.dumps(log, indent=1) + "\n")
    print(f"written: {len(touched)} series files" + (", locations.yaml" if new_nodes else "")
          + (f", {RECORD.relative_to(ROOT)}" if record_changed else "") + f"; hashes in {WRITTEN}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
