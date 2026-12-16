"""Cities = the 228 Travel to Work Areas (2011), placed at their main built-up area.

TTWAs are built from small areas, not local authorities, so every district figure (MYE population, census industry,
ONS GDP) is shared out to the TTWAs a district overlaps in proportion to where its people live (`ttwa` source:
small-area populations and lookups). A district's parts are rounded with the largest-remainder rule, so city
populations add up exactly to the UK's district total and city GDP exactly, to the pound, to the sum of district
GDP. GDP is counted where people work, so it is shared out by where the district's jobs are instead (BRES workplace
employment by small area, `ttwa` `job_shares`); Northern Ireland, which BRES does not cover, falls back to where people
live. Either way a city whose GDP includes part of a split district is an estimate, flagged
`gdp_estimated: ["total"]`.

Each city keeps its true position (x, y): the centroid of the 2022 built-up area named like the TTWA (or else its
largest built-up area). Northern Ireland has no 2022 built-up areas, so its cities sit on the most built-up hex of
their footprint (nearest the TTWA's centre on ties). Banner cells and footprints work as on the US map: one land
cell per city where possible, and a footprint of the cells where at least 4 of 7 sample points fall in the TTWA.
"""

from __future__ import annotations

import math

from ..core.geo import MapProjection, Shape, ShapeIndex
from ..core.hexgrid import HexGrid
from ..core.store import load_interim, write_web
from .growth import Growth
from .housing import REQUIRES as HOUSING_SOURCES, Housing
from .world import sample_offsets
from .yields import YIELDS, IndustryGdp, apportion, economy

REQUIRES = ["_world", "ons_boundaries", "ons_mye", "ons_gdp", "census_industry", "ttwa", *HOUSING_SOURCES]
PRODUCES = ["cities.json"]

CAPITAL = "London"
METRO_MIN_POP = 100_000  # "metro" (shown on leaderboards) vs smaller TTWAs
SERIES_FROM = 2020
FOOTPRINT_MAJORITY = 4  # of a cell's 7 sample points
PEERS = 5
RANK_KEYS = ["population", "gdp", "gdp_per_capita", "growth"] + [y["key"] for y in YIELDS]


def area_km2(rings: list[list[tuple[float, float]]]) -> float:
    """Area of a polygon set in map km² (the projection is Albers equal-area). GeoJSON rings wind one way for
    outer rings and the other for holes, so the signed areas add up to the area net of holes."""
    total = 0.0
    for r in rings:
        total += sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1])) / 2
    return abs(total)


def name_parts(name: str) -> list[str]:
    """'Wolverhampton and Walsall' → ['Wolverhampton', 'Walsall']."""
    for sep in (" and ", " & ", "/", ", "):
        name = name.replace(sep, "|")
    return [p.strip() for p in name.split("|") if p.strip()]


# TTWAs whose main town is not a single built-up area of the same name. London's 2022 built-up areas are its
# boroughs, so the city sits at the City of London.
BUA_ALIAS = {"London": "City and County of the City of London"}


def bua_matches(bua: str, town: str) -> bool:
    """'Manchester' ~ 'Manchester'; 'Newcastle' ~ 'Newcastle upon Tyne'; 'Leamington Spa' ~ 'Royal Leamington Spa';
    'Medway' ~ 'Gillingham (Medway)'."""
    b, t = bua.lower(), town.lower()
    return (b == t or b.startswith((t + " ", t + "-")) or b == "royal " + t or b.startswith("royal " + t + " ")
            or b.endswith(f"({t})"))


def main_bua(ttwa_name: str, buas: list[dict]) -> dict | None:
    """The built-up area named like the TTWA's first named town (largest such), else the largest in the TTWA."""
    if not buas:
        return None
    alias = BUA_ALIAS.get(ttwa_name)
    if alias:
        hit = [b for b in buas if b["name"] == alias]
        if hit:
            return hit[0]
    first = name_parts(ttwa_name)[0]
    named = [b for b in buas if bua_matches(b["name"], first)]
    return max(named or buas, key=lambda b: b["area_km2"])


def ring_search(grid: HexGrid, start: int, max_rings: int):
    """Yield (ring, cell) for every cell within `max_rings` steps of `start`, nearest rings first."""
    seen = {start}
    frontier = [start]
    yield 0, start
    for ring in range(1, max_rings + 1):
        nxt = []
        for c in frontier:
            for n in grid.neighbours(c):
                if n not in seen:
                    seen.add(n)
                    nxt.append(n)
                    yield ring, n
        frontier = nxt


def nearest_land(grid: HexGrid, owner: list[int], cell: int, x: float, y: float, prefer: set, max_rings=8):
    """Nearest UK land cell to (x, y), preferring the footprint `prefer`: the first ring with land, plus one more."""
    found_ring = None
    best = None
    for ring, c in ring_search(grid, cell, max_rings):
        if found_ring is not None and ring > found_ring + 1:
            break
        if owner[c] < 0:
            continue
        found_ring = ring if found_ring is None else found_ring
        cx, cy = grid.center(*grid.col_row(c))
        score = (c not in prefer, math.hypot(cx - x, cy - y))
        if best is None or score < best[0]:
            best = (score, c)
    return best[1] if best else -1


def free_cell(grid: HexGrid, owner, taken: set, cell: int, x: float, y: float, prefer: set, max_rings=2):
    """Nearest untaken land cell within `max_rings`, preferring the footprint; None if there is none."""
    best = None
    for ring, c in ring_search(grid, cell, max_rings):
        if owner[c] < 0 or c in taken:
            continue
        cx, cy = grid.center(*grid.col_row(c))
        score = (c not in prefer, math.hypot(cx - x, cy - y))
        if best is None or score < best[0]:
            best = (score, c)
    return best[1] if best else None


def add_ranks(cities: list[dict]) -> None:
    """ranks: 1 = highest among all cities, null where the value is null (cities are sorted by population,
    so ties keep population order). peers: the PEERS cities closest in population (by ratio)."""
    def value(c, key):
        if key == "gdp_per_capita":
            return c["gdp"] / c["population"] if c.get("gdp") is not None and c.get("population") else None
        if key in ("population", "gdp", "growth"):
            return c.get(key)
        return c["yields"].get(key)

    for c in cities:
        c["ranks"] = {}
    for key in RANK_KEYS:
        have = [c for c in cities if value(c, key) is not None]
        have.sort(key=lambda c: -value(c, key))
        for r, c in enumerate(have, 1):
            c["ranks"][key] = r
        for c in cities:
            c["ranks"].setdefault(key, None)
    for i, c in enumerate(cities):
        lp = math.log(c["population"])
        near = sorted((abs(math.log(o["population"]) - lp), j) for j, o in enumerate(cities) if j != i)
        c["peers"] = [cities[j]["id"] for _, j in near[:PEERS]]


def build() -> None:
    world = load_interim("_world")
    proj = MapProjection(**world["projection"])
    grid = HexGrid(**world["grid"])
    owner = world["owner"]
    pct_dev = world["pct"]["developed"]
    regions = {r["code"]: r for r in load_interim("ons_boundaries")["regions"]}
    lad_region = {l["code"]: l["itl1"] for l in load_interim("ons_boundaries")["lads"]}
    mye = load_interim("ons_mye")
    gdp = load_interim("ons_gdp")
    census = load_interim("census_industry")["areas"]
    tt = load_interim("ttwa")
    growth = Growth(mye)
    year, gdp_year = mye["year"], gdp["year"]
    series_years = [y for y in mye["years"] if y >= SERIES_FROM]

    # District → {TTWA: weight}, by residents (shares) and, for GDP, by workplace jobs (gdp_shares; NI by residents);
    # and each district's integer parts of population (every series year) and GDP.
    shares: dict[str, dict[str, float]] = tt["shares"]
    job_shares = tt.get("job_shares") or {}
    gdp_shares = {lad: job_shares.get(lad) or s for lad, s in shares.items()}
    lads = sorted(shares)
    pop_parts = {y: {} for y in series_years}
    gdp_parts, split_lads = {}, {lad for lad, s in gdp_shares.items() if len(s) > 1}
    for lad in lads:
        for y in series_years:
            p = mye["areas"][lad]["pop"].get(str(y))
            pop_parts[y][lad] = apportion(p, shares[lad]) if p is not None else None
        g = gdp["lads"].get(lad, {}).get("gdp", {}).get(str(gdp_year))
        gdp_parts[lad] = apportion(g, gdp_shares[lad]) if g is not None else None

    ind_gdp = IndustryGdp(gdp, census)
    housing = Housing()
    lad_pop = {lad: mye["areas"][lad]["pop"].get(str(year)) for lad in lads}
    lad_employed = {lad: (census.get(lad) or {}).get("total") for lad in lads}

    members: dict[str, dict[str, float]] = {}
    gdp_members: dict[str, list[str]] = {}
    for lad, s in shares.items():
        for t, w in s.items():
            members.setdefault(t, {})[lad] = w
    for lad, s in gdp_shares.items():
        for t in s:
            gdp_members.setdefault(t, []).append(lad)
    print(f"    GDP shared out by BRES {tt.get('job_year')} workplace jobs for "
          f"{sum(1 for lad in lads if lad in job_shares)} of {len(lads)} districts (the rest, NI, by residents)")

    # Footprints: cells with at least FOOTPRINT_MAJORITY of 7 sample points inside the TTWA.
    ttwas = tt["ttwas"]
    km_shapes = [Shape([[proj(lon, lat) for lon, lat in r] for r in t["rings"]]) for t in ttwas]
    index = ShapeIndex(km_shapes, cell_km=50.0)
    offsets = sample_offsets(grid.radius)
    feet: dict[str, set[int]] = {}
    for cell in range(grid.size):
        if owner[cell] < 0:
            continue
        cx, cy = grid.center(*grid.col_row(cell))
        votes: dict[int, int] = {}
        for dx, dy in offsets:
            k = index.locate(cx + dx, cy + dy)
            if k >= 0:
                votes[k] = votes.get(k, 0) + 1
        for k, n in votes.items():
            if n >= FOOTPRINT_MAJORITY:
                feet.setdefault(ttwas[k]["code"], set()).add(cell)

    cities, by_hex, no_feet = [], [], []
    for t, shape in zip(ttwas, km_shapes):
        code, name = t["code"], t["name"]
        shape_rings_km = [[proj(lon, lat) for lon, lat in r] for r in t["rings"]]
        mem = members.get(code)
        if not mem:
            raise RuntimeError(f"TTWA {code} {name} has no district population")
        # Population: the TTWA's integer parts of each member district, every series year.
        series = {}
        for y in series_years:
            parts = [pop_parts[y][lad] for lad in mem]
            series[str(y)] = None if any(p is None for p in parts) else sum(p[code] for p in parts)
        population = series[str(year)]
        g_mem = gdp_members.get(code, [])
        g_parts = [gdp_parts[lad] for lad in g_mem]
        city_gdp = None if not g_mem or any(p is None for p in g_parts) else sum(p[code] for p in g_parts)
        recs = [census.get(lad) for lad in mem]
        cen = None if any(r is None for r in recs) else {
            k: sum(r[k] * w for r, w in zip(recs, mem.values())) for k in recs[0]}
        econ = economy(population, cen, city_gdp, gdp_year)
        # GDP by industry: each member district's industries, by the same job shares as its GDP.
        g_weights = {lad: gdp_shares[lad][code] / sum(gdp_shares[lad].values()) for lad in g_mem}
        econ["gdp_by_industry"] = ind_gdp.combine(city_gdp, g_weights)
        est = (["total"] if city_gdp is not None and set(g_mem) & split_lads else [])
        if econ["gdp_by_industry"] is not None:
            est += ind_gdp.withheld_in(g_mem)
        econ["gdp_estimated"] = est or None
        econ.update(housing.districts(mem, lad_pop, lad_employed))

        weight_by_region: dict[str, float] = {}
        for lad, w in mem.items():
            p = mye["areas"][lad]["pop"].get(str(year)) or 0
            weight_by_region[lad_region[lad]] = weight_by_region.get(lad_region[lad], 0) + p * w
        region_codes = sorted(weight_by_region, key=lambda r: -weight_by_region[r])

        foot = feet.get(code, set())
        bua = main_bua(name, tt["buas"].get(code, []))
        if bua:
            x, y = proj(bua["lon"], bua["lat"])
        else:
            x0, y0, x1, y1 = shape.bbox
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            pool = foot or {grid.cell_at(mx, my)}
            best = max(pool, key=lambda c: (pct_dev[c], -math.hypot(grid.center(*grid.col_row(c))[0] - mx,
                                                                     grid.center(*grid.col_row(c))[1] - my)))
            x, y = grid.center(*grid.col_row(best))
            by_hex.append(name)
        cities.append({
            "id": code,
            "name": name,
            "full": f"{name} Travel to Work Area",
            "states": [regions[r]["abbr"] for r in region_codes],
            "metro": population >= METRO_MIN_POP,
            "capital": name == CAPITAL,
            "x": round(x, 1),
            "y": round(y, 1),
            "cell": grid.cell_at(x, y),
            "bua": {"code": bua["code"], "name": bua["name"]} if bua else None,
            **econ,
            "growth": growth.weighted(mem),
            "growth_years": growth.years,
            "counties": sorted(mem),
            "county_shares": {lad: round(w, 4) for lad, w in sorted(mem.items())},
            "land_km2": round(area_km2(shape_rings_km), 1),
            "_foot": foot,
            "pop_series": series,
        })
    cities.sort(key=lambda c: -c["population"])

    # Banner cells: on UK land, one city per cell where possible (bigger cities choose first).
    taken: set[int] = set()
    snapped, moved, shared = [], [], []
    for c in cities:
        cell, prefer = c["cell"], c["_foot"]
        if cell < 0 or owner[cell] < 0:
            cell = nearest_land(grid, owner, max(cell, 0), c["x"], c["y"], prefer)
            snapped.append(c["name"])
        if cell in taken:
            alt = free_cell(grid, owner, taken, cell, c["x"], c["y"], prefer)
            if alt is None:
                shared.append(c["name"])
            else:
                cell = alt
                moved.append(c["name"])
        taken.add(cell)
        c["cell"] = cell
    for c in cities:
        foot = c.pop("_foot")
        if not foot:
            no_feet.append(c["name"])
        c["footprint"] = sorted(foot | {c["cell"]})
    add_ranks(cities)

    # Exactness: city populations and GDP add up to the district totals.
    lad_pop = sum(mye["areas"][lad]["pop"][str(year)] for lad in lads)
    lad_gdp = sum(gdp["lads"][lad]["gdp"][str(gdp_year)] for lad in lads)
    city_pop = sum(c["population"] for c in cities)
    city_gdp = sum(c["gdp"] for c in cities if c["gdp"] is not None)
    if city_pop != lad_pop or city_gdp != lad_gdp:
        raise RuntimeError(f"apportioning lost people or pounds: population {city_pop:,} vs {lad_pop:,}, "
                           f"GDP £{city_gdp:,} vs £{lad_gdp:,}")
    write_web("cities.json", cities)
    print(f"    {len(cities)} cities; population {city_pop:,} and GDP £{city_gdp:,} equal the district totals; "
          f"{sum(1 for c in cities if c['gdp_estimated'])} with estimated GDP (a split district)")
    for label, items in (
        ("placed on their most built-up hex (no 2022 built-up area: Northern Ireland)", by_hex),
        ("snapped off water/foreign cells", snapped),
        ("moved to a free neighbouring cell", moved),
        ("still sharing a cell", shared),
        ("with a one-hex footprint", no_feet),
    ):
        if items:
            print(f"    {len(items)} {label}: {', '.join(items[:8])}{' …' if len(items) > 8 else ''}")
