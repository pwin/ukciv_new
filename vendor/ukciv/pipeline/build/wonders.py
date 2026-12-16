"""Wonders for the UK: World Heritage Sites, national parks and research universities, each picked by a published rule.

* world_heritage: every World Heritage Site in the UK (31; four more are in overseas territories), ranked by year of
  inscription. The Great Spa Towns of Europe is shown with the City of Bath (its UK town): one marker, not two
  overlapping. Natural and mixed sites are drawn as natural wonders, the rest as heritage.
* national_park: the 15 national parks of Great Britain, ranked by area, each with the hexes whose centres lie inside
  it (drawn as protected land). Northern Ireland has none.
* research_university: the 10 universities with the most research grants and contracts income in 2024/25
  (HESA Finance Table 5), ranked by it, each at its main site as Wikidata gives it.

Writes web/data/wonders.json (loaded eagerly; about 25 kB).
"""

from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

from ..core.geo import Shape
from ..core.hexgrid import HexGrid
from ..core.paths import WEB_DATA
from ..core.store import load_interim, load_interim_payload, write_web
from .cities import area_km2
from .locate import Locator

REQUIRES = ["_world", "world_heritage", "national_parks", "hesa_research", "ons_boundaries", "cities.json",
            "counties.json"]
PRODUCES = ["wonders.json"]

KINDS = {"natural", "landmark", "university"}
MERGED_INTO = {"1613": "428"}  # Great Spa Towns of Europe → City of Bath
# Off the grid's land: St Kilda is 64 km west of the Outer Hebrides, too far for the nearest-land rule. Its marker
# stands on its own (sea) hex; its council is set here.
ISLAND_PLACE = {"387": ("SCO", "S12000013")}
UNIVERSITIES = 10

RULES = [
    {"id": "world_heritage", "kind": "landmark", "kinds": ["landmark", "natural"], "curated": False,
     "text": "Every World Heritage Site in the UK (UNESCO lists 35 for the UK; four are in overseas territories), "
             "ranked by the year it was inscribed. One marker each, in the UK part of a site shared with other "
             "countries; the Great Spa Towns of Europe is shown with the City of Bath. Natural and mixed sites are "
             "drawn as natural wonders."},
    {"id": "national_park", "kind": "natural", "kinds": ["natural"], "curated": False,
     "text": "The 15 national parks of Great Britain (10 in England, counting the Broads, 3 in Wales and 2 in "
             "Scotland), ranked by area and shaded over the hexes whose centres lie inside them. Northern Ireland "
             "has no national parks."},
    {"id": "research_university", "kind": "university", "kinds": ["university"], "curated": False,
     "text": f"The {UNIVERSITIES} universities with the most income from research grants and contracts in 2024/25 "
             "(HESA Finance Table 5), ranked by that income. One marker each, at the university's main site."},
]


def build_heritage(loc: Locator, sites: list[dict]) -> list[dict]:
    by_id = {s["id"]: s for s in sites}
    ordered = sorted((s for s in sites if s["id"] not in MERGED_INTO), key=lambda s: (s["inscribed"], int(s["id"])))
    out = []
    for rank, s in enumerate(ordered, 1):
        at = loc.place(s["lon"], s["lat"], snap=True)
        offshore = at is None
        if offshore:
            at = loc.place(s["lon"], s["lat"], offshore=True)
            if at is None or s["id"] not in ISLAND_PLACE:
                raise RuntimeError(f"wonders: {s['name']} is off the map's land; add it to ISLAND_PLACE")
            at["state"], at["county"] = ISLAND_PLACE[s["id"]]
        metrics = {"whs_id": s["id"], "inscribed": s["inscribed"], "extended": s["extended"],
                   "category": s["category"], "transnational": s["transnational"], "uk_part": s["uk_part"],
                   "wikidata": s["item"]}
        also = [k for k, v in MERGED_INTO.items() if v == s["id"]]
        if also:
            a = by_id[also[0]]
            metrics["also"] = {"whs_id": a["id"], "name": a["name"], "inscribed": a["inscribed"]}
        out.append({"id": f"whs-{s['id']}", "name": s["name"], "short": s["short"],
                    "kind": "landmark" if s["category"] == "cultural" else "natural", "rule": "world_heritage",
                    "rank": rank, "metrics": metrics, "cells": None, "curated": False,
                    **({"offshore": True} if offshore else {}), **at})
    return out


def build_parks(loc: Locator, parks: list[dict]) -> list[dict]:
    grid, proj, owner = loc.grid, loc.proj, loc.owner
    rows = []
    for p in parks:
        rings = [[proj(lon, lat) for lon, lat in r] for r in p["rings"]]
        shape = Shape(rings)
        xs = [x for r in rings for x, _ in r]
        ys = [y for r in rings for _, y in r]
        cells = []
        for c in range(grid.size):
            if owner[c] < 0:
                continue
            cx, cy = grid.center(*grid.col_row(c))
            if min(xs) <= cx <= max(xs) and min(ys) <= cy <= max(ys) and shape.contains(cx, cy):
                cells.append(c)
        at = loc.place(p["lon"], p["lat"], snap=True)
        if at is None:
            raise RuntimeError(f"wonders: {p['name']} is not on UK land")
        if not cells:
            cells = [at["cell"]]
        rows.append({"p": p, "at": at, "cells": cells, "area": area_km2(rings)})
    rows.sort(key=lambda r: -r["area"])
    out = []
    for rank, r in enumerate(rows, 1):
        p, name = r["p"], r["p"]["name"]
        out.append({"id": f"np-{p['code']}", "name": name if name.startswith("The ") or "National Park" in name
                    else f"{name} National Park", "short": name, "kind": "natural", "rule": "national_park",
                    "rank": rank, "metrics": {"area_km2": round(r["area"]), "code": p["code"]},
                    "cells": r["cells"], "curated": False, **r["at"]})
    return out


def build_universities(loc: Locator, providers: list[dict], year: str, labels: dict,
                       n: int = UNIVERSITIES) -> list[dict]:
    out = []
    for p in providers[:n]:
        if p.get("lon") is None:
            raise RuntimeError(f"wonders: {p['name']} (UKPRN {p['ukprn']}) has no position on Wikidata")
        at = loc.place(p["lon"], p["lat"], snap=True)
        if at is None:
            raise RuntimeError(f"wonders: {p['name']} is not on UK land")
        top = max(p["by_source"], key=p["by_source"].get)
        metrics = {"research_gbp": p["research_gbp"], "year": year, "ukprn": p["ukprn"],
                   "by_source": p["by_source"], "top_source": top, "top_source_label": labels[top],
                   "top_share": round(p["by_source"][top] / p["research_gbp"], 4), "wikidata": p["wikidata"]}
        out.append({"id": f"uni-{p['ukprn']}", "name": p["name"], "short": p["short"], "kind": "university",
                    "rule": "research_university", "rank": p["rank"], "metrics": metrics, "cells": None,
                    "curated": False, **at})
    return out


def build() -> None:
    world = load_interim("_world")
    loc = Locator(world)
    whs = load_interim_payload("world_heritage")
    nps = load_interim_payload("national_parks")
    heritage = build_heritage(loc, whs["data"]["sites"])
    parks = build_parks(loc, nps["data"]["parks"])
    hesa = load_interim_payload("hesa_research")
    unis = build_universities(loc, hesa["data"]["providers"], hesa["data"]["year"], hesa["data"]["groups"])
    uni_gbp = hesa["data"]["national"]["research_gbp"]

    park_km2 = sum(w["metrics"]["area_km2"] for w in parks)
    counties = json.loads((WEB_DATA / "counties.json").read_text())
    cols = counties["columns"]
    gi, li = cols.index("geoid"), cols.index("land_km2")
    gb_km2 = sum(r[li] for r in counties["rows"] if r[gi][0] in "ESW" and r[li])
    doc = {
        "version": 1,
        "vintage": {"heritage": whs["vintage"], "parks": nps["vintage"], "universities": hesa["vintage"]},
        "sources": ["world_heritage", "national_parks", "hesa_research"],
        "rules": RULES,
        "national": {"world_heritage_sites": len(whs["data"]["sites"]), "national_parks": len(parks),
                     "national_park_km2": park_km2, "national_park_share_gb": round(park_km2 / gb_km2, 4),
                     "university_research_gbp": uni_gbp, "university_research_year": hesa["data"]["year"],
                     "university_providers": hesa["data"]["national"]["providers"],
                     "top_universities_share": round(sum(u["metrics"]["research_gbp"] for u in unis) / uni_gbp, 4)},
        "wonders": heritage + parks + unis,
    }
    write_web("wonders.json", doc)
    print(f"    {len(heritage)} World Heritage Sites, {len(parks)} national parks "
          f"({park_km2:,} km², {park_km2 / gb_km2:.1%} of Great Britain's land), {len(unis)} universities "
          f"({doc['national']['top_universities_share']:.0%} of £{uni_gbp / 1e9:.1f}bn of research income)")


# ------------------------------------------------------------------ check


def check(web_dir) -> list[tuple[str, str]]:
    path = Path(web_dir) / "wonders.json"
    if not path.exists():
        return [("NOTE", "wonders.json not built (optional)")]
    d = json.loads(path.read_text())

    def load(name):
        p = Path(web_dir) / name
        return json.loads(p.read_text()) if p.exists() else None

    world, cities = load("world.json") or {}, load("cities.json") or []
    g = world.get("grid") or {}
    n_cells = (g.get("cols") or 0) * (g.get("rows") or 0)
    owner = world.get("owner") or []
    counties = {c["geoid"] for c in world.get("counties") or []}
    city_ids = {c["id"] for c in cities}
    grid = HexGrid(g["radius"], g["cols"], g["rows"]) if g else None
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)

    def cell_ok(c, land=True):
        return isinstance(c, int) and not isinstance(c, bool) and (not n_cells or 0 <= c < n_cells) and \
            (not land or not owner or owner[c] >= 0)

    bad = []
    if d.get("version") != 1:
        bad.append("version must be 1")
    if not isinstance(d.get("sources"), list) or not d.get("sources"):
        bad.append("sources must be a non-empty list")
    rules = {r.get("id"): r for r in d.get("rules") or []}
    if not rules or not all(isinstance(r.get("text"), str) and r.get("kind") in KINDS
                            and set(r.get("kinds") or [r.get("kind")]) <= KINDS for r in rules.values()):
        bad.append("rules must each have an id, a kind (and optional kinds) and text")
    ids, ranks = set(), Counter()
    for x in d.get("wonders") or []:
        tag = f"wonder {x.get('id')!r}"
        if not isinstance(x.get("id"), str) or x["id"] in ids:
            bad.append(f"{tag}: missing or duplicate id")
        ids.add(x.get("id"))
        r = rules.get(x.get("rule"))
        if r is None or x.get("kind") not in (r.get("kinds") or [r.get("kind")]):
            bad.append(f"{tag}: unknown rule or kind not allowed by its rule")
        if not isinstance(x.get("rank"), int) or x["rank"] < 1:
            bad.append(f"{tag}: rank must be an int >= 1")
        ranks[(x.get("rule"), x.get("rank"))] += 1
        if not isinstance(x.get("name"), str) or not isinstance(x.get("short"), str):
            bad.append(f"{tag}: name/short missing")
        if not isinstance(x.get("metrics"), dict):
            bad.append(f"{tag}: metrics must be an object")
        if not cell_ok(x.get("cell"), land=not x.get("offshore")) or not num(x.get("x")) or not num(x.get("y")):
            bad.append(f"{tag}: bad cell/x/y")
        elif grid and math.dist(grid.center(*grid.col_row(x["cell"])), (x["x"], x["y"])) > 3 * 2 * g["radius"]:
            bad.append(f"{tag}: x/y far from its cell")
        if x.get("cells") is not None and (not x["cells"] or not all(cell_ok(c) for c in x["cells"])):
            bad.append(f"{tag}: cells must be null or a non-empty list of UK land cells")
        if x.get("county") is not None and counties and x["county"] not in counties:
            bad.append(f"{tag}: local authority not in world.json")
        if x.get("cbsa") is not None and city_ids and x["cbsa"] not in city_ids:
            bad.append(f"{tag}: travel to work area not in cities.json")
        if x.get("curated") is not False:
            bad.append(f"{tag}: curated must be false (no hand-picked rule in the UK build)")
        if x.get("rule") == "national_park" and not (num(x["metrics"].get("area_km2")) and x["metrics"]["area_km2"] > 0):
            bad.append(f"{tag}: national park needs area_km2 > 0")
        if x.get("rule") == "research_university" and not (num(x["metrics"].get("research_gbp"))
                                                           and x["metrics"]["research_gbp"] > 0):
            bad.append(f"{tag}: university needs research_gbp > 0")
    dup = [k for k, v in ranks.items() if v > 1]
    if dup:
        bad.append(f"duplicate ranks within a rule: {dup[:3]}")
    out = [("FAIL", f"wonders.json: {m}") for m in bad[:12]]
    if len(bad) > 12:
        out.append(("FAIL", f"wonders.json: … and {len(bad) - 12} more problems"))
    size = path.stat().st_size
    out.append(("WARN" if size > 300_000 else "PASS", f"wonders.json {size / 1e3:.0f} kB (eager budget ~300 kB)"))
    n = len(d.get("wonders") or [])
    by_rule = Counter(x.get("rule") for x in d.get("wonders") or [])
    if not bad:
        out.append(("PASS", f"wonders.json: {n} wonders ({', '.join(f'{v} {k}' for k, v in by_rule.items())})"))
    if by_rule.get("national_park") not in (None, 15):
        out.append(("FAIL", f"wonders.json: {by_rule['national_park']} national parks (Great Britain has 15)"))
    unis = sorted((x for x in d.get("wonders") or [] if x.get("rule") == "research_university"),
                  key=lambda x: x.get("rank") or 0)
    gbp = [x["metrics"].get("research_gbp") or 0 for x in unis]
    if unis and gbp != sorted(gbp, reverse=True):
        out.append(("FAIL", "wonders.json: universities are not ranked by research income"))
    if not 30 <= n <= 60:
        out.append(("WARN", f"wonders.json: {n} wonders (expected about 30-60)"))
    return out
