"""Tile improvements for the UK: motorways, major roads and railways rasterised onto hex links, plus ports and airports.

Lines are never shipped as polylines: each Natural Earth 1:10m line is sampled along its length and every step
between neighbouring hexes becomes a link (the sampling, straightening and hex walk are shared with the US build in
`build/us/infrastructure.py`). The browser draws a link as a road or rail segment from hex centre to hex centre.

* Roads. Class 0: every road Natural Earth marks as an expressway (the motorways and the grade-separated trunk
  roads such as the A1 and A14). Class 1: other roads Natural Earth types as a major or secondary highway at scale
  rank ROAD_MAX_SCALERANK or less, where no class 0 link already joins the same two hexes.
* Rail: Natural Earth railways at scale rank RAIL_MAX_SCALERANK or less; tier 0 (main line) at RAIL_MAIN_SCALERANK
  or less.
* Links stay on the UK: a link needs one end on UK land and neither end on foreign land (Ireland, France).
* Ports: the DfT major ports (`dft_ports`); airports: every CAA reporting airport with passengers or freight in the
  year (`caa_airports`), placed with OurAirports. A site's `cell` is the UK land hex at its point or the nearest
  within two rings; x/y stay the true position.
"""

from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path

from ..core.hexgrid import HexGrid
from ..core.store import load_interim, load_interim_payload, write_web
from .locate import LAND_RINGS, Locator
from .us.infrastructure import links_of, sample_cells

REQUIRES = ["_world", "natural_earth_roads", "caa_airports", "ourairports", "dft_ports", "ons_boundaries",
            "cities.json"]
PRODUCES = ["infrastructure.json"]

ROAD_MAX_SCALERANK = 8
ROAD_TYPES = {"Major Highway", "Secondary Highway"}
RAIL_MAX_SCALERANK = 9
RAIL_MAIN_SCALERANK = 7
ROAD_CLASSES = [{"id": "motorway", "name": "Motorway or expressway"}, {"id": "a_road", "name": "Major road"}]
RAIL_TIERS = [{"id": "main", "name": "Main line"}, {"id": "secondary", "name": "Other line"}]
# Airport size bands by terminal passengers in the year (keys kept from the US build's hub classes).
HUB_BANDS = [("L", 10_000_000), ("M", 2_000_000), ("S", 250_000), ("N", 1)]
HUBS = {"L": "Major airport (10 million+ passengers)", "M": "Large regional airport (2 to 10 million)",
        "S": "Regional airport (250,000 to 2 million)", "N": "Local airport (under 250,000)"}
RIVER_PORTS = {"River Trent", "Goole", "Manchester"}

RULES = {
    "roads": "Natural Earth 1:10m roads in the UK, sampled every 4 km and snapped to links between hex centres. "
             "Class 0: every road Natural Earth marks as an expressway (motorways and grade-separated trunk roads). "
             f"Class 1: other major and secondary highways at Natural Earth scale rank {ROAD_MAX_SCALERANK} or less, "
             "where no class 0 road already joins the same two hexes. Natural Earth's road work is simplified and "
             "misses some motorways.",
    "rail": f"Natural Earth 1:10m railways at scale rank {RAIL_MAX_SCALERANK} or less, sampled every 4 km and "
            f"snapped to links between hex centres; main lines are scale rank {RAIL_MAIN_SCALERANK} or less. Lines "
            "in Ireland and France are clipped. Natural Earth carries no operator or traffic data.",
    "ports": "The DfT's major ports by freight tonnage (inwards and outwards, domestic and international traffic "
             "together), at the DfT's rough mapping location or, where it gives none, at the main harbour.",
    "airports": "Every CAA reporting airport with passengers or freight in the year, by terminal passengers "
                "(arrivals plus departures), placed with OurAirports. Channel Islands and Isle of Man airports "
                "are left out.",
}


def build_roads(grid, proj, owner, ne):
    cls_of = defaultdict(lambda: 9)
    names = defaultdict(Counter)
    for f in ne["roads"]:
        sr = f["scalerank"] if f["scalerank"] is not None else 99
        if f["expressway"]:
            cls = 0
        elif f["type"] in ROAD_TYPES and sr <= ROAD_MAX_SCALERANK:
            cls = 1
        else:
            continue
        for line in f["lines"]:
            pts = [proj(lon, lat) for lon, lat in line]
            for run in sample_cells(grid, pts):
                for a, b in links_of(grid, run):
                    if (owner[a] < 0 and owner[b] < 0) or owner[a] == -2 or owner[b] == -2:
                        continue
                    if cls < cls_of[(a, b)]:
                        cls_of[(a, b)] = cls
                        names[(a, b)].clear()
                    if cls == cls_of[(a, b)] and f["name"]:
                        names[(a, b)][f["name"]] += 1
    return [[a, b, cls, names[(a, b)].most_common(1)[0][0] if names[(a, b)] else None]
            for (a, b), cls in sorted(cls_of.items())]


def build_rail(grid, proj, owner, ne):
    tier_of = {}
    for f in ne["rail"]:
        sr = f["scalerank"] if f["scalerank"] is not None else 99
        if sr > RAIL_MAX_SCALERANK:
            continue
        tier = 0 if sr <= RAIL_MAIN_SCALERANK else 1
        for line in f["lines"]:
            pts = [proj(lon, lat) for lon, lat in line]
            for run in sample_cells(grid, pts):
                for a, b in links_of(grid, run):
                    if (owner[a] < 0 and owner[b] < 0) or owner[a] == -2 or owner[b] == -2:
                        continue
                    tier_of[(a, b)] = min(tier, tier_of.get((a, b), 9))
    return [[a, b, t] for (a, b), t in sorted(tier_of.items())]


def hub_of(passengers):
    for code, floor in HUB_BANDS:
        if passengers and passengers >= floor:
            return code
    return None


def build_ports(loc: Locator, dft: dict) -> list[dict]:
    out = []
    for p in dft["ports"]:
        at = loc.place(p["lon"], p["lat"], snap=True)
        if at is None:
            raise RuntimeError(f"infrastructure: port {p['name']} is not near UK land")
        out.append({"id": p["id"], "name": p["name"], "type": "inland" if p["name"] in RIVER_PORTS else "coastal",
                    "group": p["group"], "rank": p["rank"], "tonnes": p["tonnes"], "tonnes_prev": p["tonnes_prev"],
                    "inwards": p["inwards"], "outwards": p["outwards"], "year": dft["year"],
                    "hand_placed": p["hand_placed"], **at})
    return out


def build_airports(loc: Locator, caa: dict, oa: dict) -> tuple[list[dict], list[str]]:
    """Placed airports, and the names of those on islands with no UK land hex within two rings (left off)."""
    out, off = [], []
    for a in caa["airports"]:
        pos = oa[a["icao"]]
        at = loc.place(pos["lon"], pos["lat"], snap=True)
        if at is None:
            off.append(a["name"])
            continue
        out.append({"id": pos["iata"] or a["icao"], "icao": a["icao"], "name": a["name"], "hub": hub_of(a["passengers"]),
                    "passengers": a["passengers"], "passengers_prev": a["passengers_prev"],
                    "freight_t": a["freight_t"], "freight_t_prev": a["freight_t_prev"], "year": caa["year"], **at})
    out.sort(key=lambda a: (-(a["passengers"] or 0), -(a["freight_t"] or 0)))
    return out, off


def build() -> None:
    world = load_interim("_world")
    grid, owner = HexGrid(**world["grid"]), world["owner"]
    loc = Locator(world)
    ne = load_interim("natural_earth_roads")
    roads = build_roads(grid, loc.proj, owner, ne)
    rail = build_rail(grid, loc.proj, owner, ne)

    caa = load_interim_payload("caa_airports")
    oa = load_interim("ourairports")["airports"]
    dft = load_interim_payload("dft_ports")
    ports = build_ports(loc, dft["data"])
    airports, off_map = build_airports(loc, caa["data"], oa)
    rules = dict(RULES)
    if off_map:
        names = ", ".join(sorted(off_map))
        rules["airports"] += (f" Not shown: {names} (its island is too small for a hex of its own)." if len(off_map) == 1
                              else f" Not shown: {names} (their islands are too small for a hex of their own).")

    ne_vintage = load_interim_payload("natural_earth_roads")["vintage"]
    doc = {
        "version": 1,
        "vintage": {"roads": ne_vintage, "rail": ne_vintage, "ports": dft["vintage"], "airports": caa["vintage"]},
        "sources": ["natural_earth_roads", "dft_ports", "caa_airports", "ourairports"],
        "rules": rules,
        "road_classes": ROAD_CLASSES,
        "rail_tiers": RAIL_TIERS,
        "hubs": HUBS,
        "units": {"tonnes": "tonnes", "passengers": "terminal passengers (arrivals plus departures)",
                  "freight_t": "tonnes of freight set down and picked up"},
        "roads": roads,
        "rail": rail,
        "ports": ports,
        "airports": airports,
    }
    write_web("infrastructure.json", doc)
    road_cells = {c for a, b, *_ in roads for c in (a, b) if owner[c] >= 0}
    rail_cells = {c for a, b, _ in rail for c in (a, b) if owner[c] >= 0}
    land = sum(1 for o in owner if o >= 0)
    n0 = sum(1 for r in roads if r[2] == 0)
    m0 = sum(1 for r in rail if r[2] == 0)
    print(f"    roads: {n0} motorway + {len(roads) - n0} major links on {len(road_cells)} of {land} land hexes; "
          f"rail: {m0} main + {len(rail) - m0} other links on {len(rail_cells)} hexes; {len(ports)} ports, "
          f"{len(airports)} airports ({len(off_map)} left off: {', '.join(off_map)})")


# ------------------------------------------------------------------ check


def check(web_dir: Path) -> list[tuple[str, str]]:
    path = Path(web_dir) / "infrastructure.json"
    if not path.exists():
        return [("NOTE", "infrastructure.json not built (optional; run: build infrastructure --deps)")]
    out = []
    doc = json.loads(path.read_text())
    for k in ("version", "vintage", "sources", "road_classes", "rail_tiers", "roads", "rail", "ports", "airports"):
        if k not in doc:
            out.append(("FAIL", f"infrastructure.json lacks '{k}'"))
    if out:
        return out
    wpath = Path(web_dir) / "world.json"
    world = json.loads(wpath.read_text()) if wpath.exists() else None
    if not world or "grid" not in world:
        return [("NOTE", "infrastructure.json: world.json unavailable, cell checks skipped")]
    g = world["grid"]
    grid = HexGrid(g["radius"], g["cols"], g["rows"])
    owner, n = world.get("owner") or [], grid.size
    county_ids = {c["geoid"] if isinstance(c, dict) else c for c in world.get("counties", [])}
    cpath = Path(web_dir) / "cities.json"
    city_ids = {c["id"] for c in json.loads(cpath.read_text())} if cpath.exists() else None
    spath = Path(web_dir) / "sources.json"
    if spath.exists():
        src = json.loads(spath.read_text())
        ids = {s["id"] for s in (src.get("sources", src) if isinstance(src, dict) else src) if isinstance(s, dict)}
        miss = [s for s in doc["sources"] if s not in ids]
        if ids and miss:
            out.append(("WARN", f"infrastructure.json cites sources missing from sources.json: {miss}"))

    def bad_link(link, ncls):
        if not isinstance(link, list) or len(link) < 3 or not all(isinstance(v, int) for v in link[:3]):
            return "shape"
        a, b, c = link[:3]
        if not 0 <= a < b < n:
            return "order/range"
        if b not in grid.neighbours(a):
            return "not neighbours"
        if len(owner) == n and ((owner[a] < 0 and owner[b] < 0) or -2 in (owner[a], owner[b])):
            return "not on UK land"
        return None if 0 <= c < ncls else "class"

    for key, ncls in (("roads", len(doc["road_classes"])), ("rail", len(doc["rail_tiers"]))):
        links = doc[key]
        bad = [(l, why) for l in links if (why := bad_link(l, ncls))]
        dup = len(links) - len({tuple(l[:2]) for l in links if isinstance(l, list)})
        if bad or dup:
            out.append(("FAIL", f"infrastructure.json {key}: {len(bad)} bad links (e.g. {bad[:2]}), {dup} duplicates"))
        else:
            out.append(("PASS", f"infrastructure.json {key}: {len(links)} neighbour links on "
                                f"{len({c for l in links for c in l[:2]})} hexes"))

    def check_sites(key, num_keys):
        probs = []
        for s in doc[key]:
            c = s.get("cell")
            if not isinstance(c, int) or not 0 <= c < n or (len(owner) == n and owner[c] < 0):
                probs.append(f"{s.get('id')}: cell {c!r} is not UK land")
                continue
            if any(s.get(k) is not None and not isinstance(s.get(k), (int, float)) for k in num_keys):
                probs.append(f"{s.get('id')}: non-numeric value")
            cx, cy = grid.center(*grid.col_row(c))
            if not all(isinstance(s.get(k), (int, float)) for k in ("x", "y")) or \
                    math.dist((cx, cy), (s["x"], s["y"])) > (LAND_RINGS + 1) * g["radius"] * 2:
                probs.append(f"{s.get('id')}: x/y far from its cell")
            if s.get("county") is not None and county_ids and s["county"] not in county_ids:
                probs.append(f"{s.get('id')}: unknown local authority {s['county']}")
            if s.get("cbsa") is not None and city_ids is not None and s["cbsa"] not in city_ids:
                probs.append(f"{s.get('id')}: unknown travel to work area {s['cbsa']}")
        ids = [s.get("id") for s in doc[key]]
        if len(ids) != len(set(ids)):
            probs.append("duplicate ids")
        return probs

    for key, nums in (("ports", ("tonnes", "tonnes_prev", "inwards", "outwards", "rank")),
                      ("airports", ("passengers", "passengers_prev", "freight_t", "freight_t_prev"))):
        probs = check_sites(key, nums)
        if probs:
            out.append(("FAIL", f"infrastructure.json {key}: {len(probs)} problems, e.g. {probs[:3]}"))
        else:
            inside = sum(1 for s in doc[key] if s.get("cbsa"))
            out.append(("PASS", f"infrastructure.json {key}: {len(doc[key])} sites, {inside} in a mapped city"))
    split = [p["id"] for p in doc["ports"] if None not in (p.get("inwards"), p.get("outwards"), p.get("tonnes"))
             and abs(p["inwards"] + p["outwards"] - p["tonnes"]) > 2]
    if split:
        out.append(("FAIL", f"infrastructure.json ports: inwards + outwards differ from the total at {split[:5]}"))
    hubs = Counter(a.get("hub") for a in doc["airports"])
    out.append(("NOTE", "infrastructure.json airports by size: " + ", ".join(
        f"{k or 'freight only'} {v}" for k, v in sorted(hubs.items(), key=lambda kv: str(kv[0])))))
    size = path.stat().st_size
    if size > 300_000:
        out.append(("WARN", f"infrastructure.json is {size / 1e3:.0f} kB (eager files should stay under ~300 kB)"))
    return out
