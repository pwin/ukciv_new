"""counties.json: one row per local authority (UK), column-oriented, in world.json `counties` order.

The US map's "counties" are the UK's 361 local authorities (lower-tier districts in England's two-tier areas, unitary
authorities, London boroughs, Welsh and Scottish councils, NI districts). Every column is the local authority's own
published figure, computed the same way as the matching lens, so the table and the map agree:

* population, median age, growth and land area: ONS mid-year estimates (MYE; land area from its MYE5 table);
* GDP and GDP per head: ONS regional GDP (balanced), per head of the authority's residents in the same year;
* pay, house price, rent, rent ÷ pay and unemployment: the housing and labour panel (`housing.py`);
* forest, farmland and built-up: the mean of the hex land-cover shares over the authority's sample points;
* `cbsa`: the travel to work area (cities.json id) holding most of the authority's residents. Authorities straddle
  travel to work areas, so this is a label: cities roll authority figures up by their `county_shares`, not by it;
* `cell`: a land hex in the authority's region nearest its centre, so an authority smaller than a hex can be framed.
"""

from __future__ import annotations

import math

from ..core.geo import MapProjection
from ..core.hexgrid import HexGrid
from ..core.store import load_interim, load_interim_payload, write_web
from .growth import Growth
from .housing import REQUIRES as HOUSING_SOURCES, Housing

REQUIRES = ["_world", "ons_boundaries", "ons_mye", "ons_gdp", "census_industry", "ttwa", "broadband", "deprivation",
            *HOUSING_SOURCES]
PRODUCES = ["counties.json"]

LAND = {"forest": ["forest"], "farmland": ["crop", "pasture"], "developed": ["developed"]}


def field(key, label, fmt, unit, source, description, higher_is="neutral"):
    return {"key": key, "label": label, "format": fmt, "unit": unit, "higher_is": higher_is, "source": source,
            "description": description}


def fields(year: int, gdp_year: int, growth_years: list[int] | None, vint: dict, bb: dict, dep: dict) -> list[dict]:
    g0, g1 = growth_years or ("", "")
    return [
        field("geoid", "Code", "text", "GSS code", "ons_boundaries", "The local authority's ONS (GSS) code."),
        field("name", "Name", "text", "", "ons_boundaries", "Local authority name (ONS, December 2024)."),
        field("state", "Region", "text", "ITL1 region", "ons_boundaries", "The ITL1 region the authority lies in."),
        field("population", "Population", "int", "people", "ons_mye", f"Residents, mid-{year} (ONS mid-year estimates)."),
        field("land_km2", "Land area", "km2", "km²", "ons_mye", "Land area in km² (ONS mid-year estimates, table MYE5)."),
        field("density", "Density", "float", "people / km²", "ons_mye",
              f"Residents per km² of land, mid-{year} (ONS mid-year estimates)."),
        field("median_age", "Median age", "years", "years", "ons_mye",
              f"Median age of residents, mid-{year}, from single-year-of-age estimates (ONS mid-year estimates)."),
        field("growth", "Growth", "signed", f"population change {g0}–{g1}", "ons_mye",
              f"Population change from mid-{g0} to mid-{g1} (ONS mid-year estimates, same borders both years)."),
        field("gdp", "GDP", "gbp", f"£ per year, {gdp_year}", "ons_gdp",
              f"Gross domestic product at current market prices, {gdp_year} (ONS regional GDP, balanced), counted "
              "where the work is done.", "good"),
        field("gdp_pc", "GDP per head", "gbp", f"£ per resident, {gdp_year}", "ons_gdp",
              f"GDP {gdp_year} ÷ residents in mid-{gdp_year}. GDP is counted where people work, so commuter "
              "authorities look poorer and city centres richer than their residents are.", "good"),
        field("employed", "Employed", "int", "employed residents", "census_industry",
              "Residents in work, counted where they live (Census 2021 for England, Wales and Northern Ireland; "
              "Scotland's Census 2022)."),
        field("median_income", "Pay", "gbp", "median full-time pay", "ashe",
              f"Median gross annual pay of full-time employees who live in the authority ({vint['ashe']}, resident "
              "analysis). None published for Northern Ireland's councils.", "good"),
        field("home_value", "House price", "gbp", "average price", "uk_hpi",
              f"Average price of homes sold (UK House Price Index, {vint['uk_hpi']}): a mix-adjusted geometric mean, "
              "not a median."),
        field("median_rent", "Rent", "gbp", "£ a month", "pipr",
              f"Average monthly private rent of current tenancies ({vint['pipr']}). Scottish councils take their "
              "rental market areas' rents, weighted by residents; none for Northern Ireland."),
        field("rent_burden", "Rent ÷ pay", "pct", "of pay", "pipr",
              "A year's average rent as a share of median full-time pay: rent × 12 ÷ pay.", "bad"),
        field("unemployment", "Unemployment", "pct", "of the economically active", "unemployment",
              f"Unemployed residents aged 16+ ÷ the economically active ({vint['unemployment']}; ONS model-based "
              "estimates). None for Northern Ireland's councils.", "bad"),
        field("broadband", "Gigabit broadband", "pct", "of premises", "broadband",
              f"Share of premises where gigabit-capable broadband is available ({bb['period']}, Ofcom Connected "
              "Nations).", "good"),
        field("deprivation", "Deprivation", "pct", "of small areas in the nation's most deprived 10%", "deprivation",
              "Share of the authority's small areas in its own nation's most deprived 10% on that nation's index "
              f"of multiple deprivation ({dep['indices']}). The four indices are not comparable across nations.",
              "bad"),
        field("forest", "Forest", "pct", "share of land", "landcover",
              "Share of the land classed as forest (MODIS land cover, 500 m): the mean over the authority's sample "
              "points."),
        field("farmland", "Farmland", "pct", "share of land", "landcover",
              "Share of the land in cropland or pasture (MODIS land cover, 500 m): the mean over the authority's "
              "sample points."),
        field("developed", "Built-up", "pct", "share of land", "landcover",
              "Share of the land classed as urban and built-up (MODIS land cover, 500 m): the mean over the "
              "authority's sample points."),
        field("cbsa", "City", "text", "travel to work area", "ttwa",
              "The travel to work area (cities.json id) holding most of the authority's residents."),
        field("cell", "Hex", "int", "world.json cell", "ons_boundaries",
              "A land hex in the authority's region, nearest its centre."),
    ]


def nearest_region_cell(grid: HexGrid, owner: list[int], region: int, x: float, y: float) -> int:
    """The cell at (x, y) if it is land in `region`, else the nearest such cell."""
    cell = grid.cell_at(x, y)
    if cell >= 0 and owner[cell] == region:
        return cell
    best, best_d = -1, math.inf
    for c in range(grid.size):
        if owner[c] != region:
            continue
        cx, cy = grid.center(*grid.col_row(c))
        d = math.hypot(cx - x, cy - y)
        if d < best_d:
            best, best_d = c, d
    return best


def build() -> None:
    world = load_interim("_world")
    grid = HexGrid(**world["grid"])
    proj = MapProjection(**world["projection"])
    owner, samples, pct = world["owner"], world["county_samples"], world["pct"]
    bounds = load_interim("ons_boundaries")
    lads = {l["code"]: l for l in bounds["lads"]}
    abbr = {r["code"]: r["abbr"] for r in bounds["regions"]}
    region_index = {code: i for i, code in enumerate(world["states"])}
    mye_payload = load_interim_payload("ons_mye")
    mye = mye_payload["data"]
    gdp = load_interim("ons_gdp")
    census = load_interim("census_industry")["areas"]
    shares = load_interim("ttwa")["shares"]
    housing = Housing()
    growth = Growth(mye)
    year, gdp_year = mye["year"], gdp["year"]
    bb, dep = load_interim("broadband"), load_interim("deprivation")

    # Land cover: each authority's mean share over its sample points (a hex counts once per sample in it).
    sums = {k: {} for k in LAND}
    hits: dict[int, int] = {}
    for i, s in enumerate(samples):
        for k in s:
            if k < 0:
                continue
            hits[k] = hits.get(k, 0) + 1
            for key, parts in LAND.items():
                sums[key][k] = sums[key].get(k, 0) + sum(pct[p][i] for p in parts)

    rows, no_cell = [], []
    for idx, code in enumerate(world["counties"]):
        lad, a = lads[code], mye["areas"][code]
        pop = a["pop"].get(str(year))
        land = a.get("area_km2")
        g = gdp["lads"].get(code, {}).get("gdp", {}).get(str(gdp_year))
        pop_g = a["pop"].get(str(gdp_year))
        emp = (census.get(code) or {}).get("total")
        h = housing.area(code)
        share = shares.get(code) or {}
        x, y = proj(lad["lon"], lad["lat"])
        cell = nearest_region_cell(grid, owner, region_index[lad["itl1"]], x, y)
        if cell < 0:
            no_cell.append(lad["name"])
        n = hits.get(idx, 0)
        land_cover = {key: round(sums[key][idx] / n / 100, 3) if n else None for key in LAND}
        rows.append([
            code, lad["name"], abbr[lad["itl1"]], pop, land,
            round(pop / land, 1) if pop is not None and land else None,
            a.get("median_age"), growth.area(code),
            g, round(g / pop_g) if g is not None and pop_g else None,
            round(emp) if emp is not None else None,
            h["median_income"], h["home_value"], h["median_rent"], h["rent_burden"], h["unemployment"],
            (bb["areas"].get(code) or {}).get("gigabit"), (dep["areas"].get(code) or {}).get("share"),
            land_cover["forest"], land_cover["farmland"], land_cover["developed"],
            max(share, key=share.get) if share else None,
            cell if cell >= 0 else None,
        ])

    vint = {s: load_interim_payload(s)["vintage"] for s in HOUSING_SOURCES}
    flds = fields(year, gdp_year, growth.years, vint, bb, dep)
    doc = {"vintage": mye_payload["vintage"], "fields": flds, "columns": [f["key"] for f in flds], "rows": rows}
    write_web("counties.json", doc)
    col = {k: j for j, k in enumerate(doc["columns"])}
    nulls = {k: sum(1 for r in rows if r[col[k]] is None) for k in doc["columns"]}
    print(f"    {len(rows)} local authorities × {len(flds)} columns; population {sum(r[col['population']] for r in rows):,}; "
          f"nulls: " + ", ".join(f"{k} {v}" for k, v in nulls.items() if v))
    if no_cell:
        print(f"    no land hex in their region: {', '.join(no_cell)}")


def check(web_dir) -> list[tuple[str, str]]:
    """UK rules for counties.json (check.py's check_counties covers the shared shape). Only a UK table (GSS codes)
    is checked; a column it lacks is skipped."""
    import json

    path = web_dir / "counties.json"
    if not path.exists():
        return [("NOTE", "counties.json not built")]
    try:
        doc = json.loads(path.read_text())
        col = {k: j for j, k in enumerate(doc["columns"])}
        rows = doc["rows"]
    except (ValueError, KeyError, TypeError):
        return []  # check_counties reports a malformed file
    if not rows or "geoid" not in col or not str(rows[0][col["geoid"]])[:1].isalpha():
        return []  # not a UK table

    def load(name):
        try:
            return json.loads((web_dir / name).read_text())
        except (OSError, ValueError):
            return None

    out = []
    nation, states, cities = load("nation.json"), load("states.json"), load("cities.json")
    if "population" in col and nation:
        pop = sum(r[col["population"]] or 0 for r in rows)
        uk = (nation.get("nation") or {}).get("population")
        out.append(("PASS" if pop == uk else "FAIL", f"counties.json: authorities' population {pop:,} vs UK {uk}"))
    if "gdp" in col and isinstance(states, list):
        gdp = sum(r[col["gdp"]] or 0 for r in rows)
        regions = sum(s.get("gdp") or 0 for s in states)
        out.append(("PASS" if abs(gdp - regions) <= 2_000_000 else "FAIL",
                    f"counties.json: authorities' GDP £{gdp / 1e9:,.1f}bn vs the regions' £{regions / 1e9:,.1f}bn"))
    if "cbsa" in col and isinstance(cities, list):
        ids = {c.get("id") for c in cities}
        bad = [r[col.get("name", 0)] for r in rows if r[col["cbsa"]] not in ids]
        out.append(("FAIL" if bad else "PASS",
                    "counties.json: every authority's cbsa is a city" + (f"; not: {bad[:5]}" if bad else "")))
    if "cell" in col:
        no_cell = [r[col.get("name", 0)] for r in rows if r[col["cell"]] is None]
        out.append(("WARN" if no_cell else "PASS", f"counties.json: {len(rows) - len(no_cell)} of {len(rows)} have a hex"))
    return out
