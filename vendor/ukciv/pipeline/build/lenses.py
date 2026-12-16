"""Lenses: per-hex map colourings from district data and land cover (UK).

District figures (ONS mid-year estimates, ONS regional GDP) are spread over each district's hexes in proportion to
how much of the district each hex covers (its 7 sample points, `_world.county_samples`), exactly as the US map
spreads county figures. Districts too small to own a sample point (some London boroughs) count in the hex at their
centre. A hex's value is the population-weighted mean of its district parts; for ratios (GDP per head) that is the
sum of the parts' numerators over the sum of their denominators.

Every lens carries a `note`: the caveat the legend always shows.
"""

from __future__ import annotations

import datetime
import math
from collections import Counter

from ..core.geo import MapProjection
from ..core.hexgrid import HexGrid
from ..core.store import load_interim, load_interim_payload, write_web
from ..sources.landcover import YEAR as COVER_YEAR

REQUIRES = ["_world", "ons_boundaries", "ons_mye", "ons_gdp", "pipr", "ashe", "uk_hpi", "unemployment", "broadband",
            "deprivation"]
PRODUCES = ["lenses.json"]

GROUPS = [
    {"id": "people", "name": "People"},
    {"id": "prosperity", "name": "Prosperity"},
    {"id": "knowledge", "name": "Knowledge"},
    {"id": "land", "name": "Land"},
]
DOMAIN_NOTE = " Colours span the 2nd–98th percentile of hexes; values beyond are drawn at the end colours."
SPREAD = ("Each district's figure is spread over its hexes in proportion to how much of the district each hex "
          "covers; a hex on a district border mixes its districts, weighted by population.")


def nice(v: float, up: bool) -> float:
    """v rounded outward (up or down) to 2 significant digits."""
    if v == 0:
        return 0
    mag = 10 ** (math.floor(math.log10(abs(v))) - 1)
    return round((math.ceil if up else math.floor)(v / mag) * mag, 10)


def percentile_domain(values: list, log: bool) -> list[float] | None:
    """[2nd, 98th] percentile of the non-null hex values, rounded outward; positive values only on a log scale."""
    vals = sorted(v for v in values if v is not None and (v > 0 or not log))
    if not vals:
        return None
    lo, hi = vals[int(0.02 * (len(vals) - 1))], vals[int(0.98 * (len(vals) - 1))]
    lo, hi = nice(lo, False), nice(hi, True)
    return [lo, hi] if hi > lo else [lo, nice(vals[-1], True)]


LAND_LENSES = {
    "forest": (["forest"], {
        "name": "Forest", "icon": "l-forest", "emoji": "🌲",
        "ramp": ["#0b1f0f", "#14401c", "#1f6b2b", "#3a9443", "#7fc07a", "#d5efcd"],
        "description": f"Share of the hex's land classed as forest by MODIS land cover ({COVER_YEAR}; needleleaf, "
        "broadleaf and mixed forest, and woody savanna).",
        "note": "Satellite classification at 500 m: hedgerows, small woods and young plantations are often missed.",
    }),
    "farmland": (["crop", "pasture"], {
        "name": "Farmland", "icon": "l-farmland", "emoji": "🚜",
        "ramp": ["#141d05", "#2f4510", "#557019", "#84a02a", "#b8cf55", "#eef7b8"],
        "description": f"Share of the hex's land in cropland or improved grassland by MODIS land cover ({COVER_YEAR}; "
        "cropland, half of the cropland/natural mosaic, and savanna, which in Britain is mostly hedged pasture).",
        "note": "Satellite classification at 500 m: the line between pasture and rough grazing is approximate.",
    }),
    "developed": (["developed"], {
        "name": "Built-up", "icon": "l-developed", "emoji": "🏙️",
        "ramp": ["#121218", "#2c2c3c", "#4b4b66", "#727294", "#a3a3c2", "#e2e2f0"],
        "description": f"Share of the hex's land classed as urban and built-up by MODIS land cover ({COVER_YEAR}).",
        "note": "Satellite classification at 500 m: villages and suburbs with gardens often count as countryside.",
    }),
}


def build() -> None:
    world = load_interim("_world")
    lads = {l["code"]: l for l in load_interim("ons_boundaries")["lads"]}
    mye_payload = load_interim_payload("ons_mye")
    mye = mye_payload["data"]
    gdp = load_interim("ons_gdp")
    pipr = load_interim("pipr")
    rents = {c: a["rent"] for c, a in pipr["areas"].items()}
    hpi = load_interim("uk_hpi")
    price = {c: a["price"] for c, a in hpi["areas"].items()}
    price_month = datetime.date(int(hpi["month"][:4]), int(hpi["month"][5:7]), 1).strftime("%B %Y")
    unemp = load_interim("unemployment")
    ashe = load_interim("ashe")
    pay = {c: a["pay"] for c, a in ashe["areas"].items()}
    rent_month = datetime.date(int(pipr["month"][:4]), int(pipr["month"][5:7]), 1).strftime("%B %Y")
    bb = load_interim("broadband")
    dep = load_interim("deprivation")
    proj = MapProjection(**world["projection"])
    grid = HexGrid(**world["grid"])
    owner = world["owner"]
    samples = world["county_samples"]
    hex_area = 1.5 * math.sqrt(3) * grid.radius**2
    year, gdp_year = mye["year"], gdp["year"]
    start = 2021

    district = []  # aligned with world["counties"]
    for code in world["counties"]:
        a = mye["areas"].get(code)
        pop = a["pop"].get(str(year)) if a else None
        if pop is None:
            district.append(None)
            continue
        p0, pg = a["pop"].get(str(start)), a["pop"].get(str(gdp_year))
        g = gdp["lads"].get(code, {}).get("gdp", {}).get(str(gdp_year))
        district.append({"code": code, "pop": pop, "age": a.get("median_age"),
                         "growth": round(100 * (pop / p0 - 1), 2) if p0 else None,
                         "gdp": g, "pop_gdp_year": pg, "rent": rents.get(code), "pay": pay.get(code), "price": price.get(code),
                         "unemp": unemp["areas"].get(code) if (unemp["areas"].get(code) or {}).get("active") else None,
                         "gigabit": (bb["areas"].get(code) or {}).get("gigabit"),
                         "deprived": (dep["areas"].get(code) or {}).get("share")})

    total_hits = Counter(k for s in samples for k in s if k >= 0)
    small_by_cell: dict[int, list[int]] = {}
    for k, d in enumerate(district):
        if not d or total_hits[k]:
            continue
        lad = lads[d["code"]]
        cell = grid.cell_at(*proj(lad["lon"], lad["lat"]))
        if cell < 0 or not samples[cell]:
            raise RuntimeError(f"district {d['code']} owns no sample and its centre is not on a UK hex")
        small_by_cell.setdefault(cell, []).append(k)

    weights: list[list[tuple[int, float]]] = [[] for _ in range(grid.size)]
    density = [None] * grid.size
    for i, s in enumerate(samples):
        if not s:
            continue
        parts = [(k, hits / total_hits[k]) for k, hits in Counter(x for x in s if x >= 0).items() if district[k]]
        parts += [(k, 1.0) for k in small_by_cell.get(i, [])]
        weights[i] = parts  # (district, share of the district in this hex)
        land = sum(1 for x in s if x >= 0) or 1
        if parts:
            density[i] = round(sum(district[k]["pop"] * f for k, f in parts) / (hex_area * land / len(s)), 1)
    placed = sum(district[k]["pop"] * f for parts in weights for k, f in parts)
    total = sum(d["pop"] for d in district if d)
    print(f"    population on hexes {placed:,.0f} of {total:,.0f} ({placed / total:.4%}); "
          f"{sum(len(v) for v in small_by_cell.values())} districts too small for a sample point")

    def mean_of(key: str, digits: int) -> list:
        out = [None] * grid.size
        for i, parts in enumerate(weights):
            vals = [(district[k][key], district[k]["pop"] * f) for k, f in parts if district[k][key] is not None]
            w = sum(p for _, p in vals)
            if w:
                out[i] = round(sum(v * p for v, p in vals) / w, digits)
        return out

    def per_head() -> list:
        out = [None] * grid.size
        for i, parts in enumerate(weights):
            ok = [(district[k]["gdp"] * f, district[k]["pop_gdp_year"] * f) for k, f in parts
                  if district[k]["gdp"] is not None and district[k]["pop_gdp_year"]]
            if ok and len(ok) == len(parts):
                out[i] = round(sum(g for g, _ in ok) / sum(p for _, p in ok))
        return out

    def burden() -> list:
        """Rent × 12 ÷ pay: the hex's mean rent over its mean pay (both weighted by residents), from districts with
        both figures; null if any district in the hex lacks one."""
        out = [None] * grid.size
        for i, parts in enumerate(weights):
            ok = [(district[k]["rent"], district[k]["pay"], district[k]["pop"] * f) for k, f in parts
                  if district[k]["rent"] is not None and district[k]["pay"]]
            if ok and len(ok) == len(parts):
                out[i] = round(12 * sum(r * p for r, _, p in ok) / sum(y * p for _, y, p in ok), 3)
        return out

    def unemployment() -> list:
        """Σ unemployed ÷ Σ economically active over the hex's districts; null unless districts with a figure hold
        90% of the hex's residents (so the City of London, with none, doesn't blank its hex)."""
        out = [None] * grid.size
        for i, parts in enumerate(weights):
            ok = [(district[k]["unemp"], f) for k, f in parts if district[k]["unemp"]]
            have = sum(district[k]["pop"] * f for k, f in parts if district[k]["unemp"])
            whole = sum(district[k]["pop"] * f for k, f in parts)
            if ok and have >= 0.9 * whole:
                out[i] = round(sum(u["unemployed"] * f for u, f in ok) / sum(u["active"] * f for u, f in ok), 4)
        return out

    mye_src, mye_v = "ons_mye", f"mid-{year}"
    lenses = [
        {
            "id": "density", "group": "people", "name": "Population", "icon": "l-people", "emoji": "👥",
            "unit": "people / km²", "format": "int", "scale": "log",
            "ramp": ["#1b1035", "#4b2377", "#9a3b8a", "#e0645e", "#f9b24a", "#fff3a8"], "higher_is": "neutral",
            "source": mye_src, "values": density,
            "description": f"Residents per km² of land, {mye_v} (ONS mid-year population estimates). {SPREAD}",
            "note": "A district's people are spread evenly over its land, so its towns and countryside share one density.",
        },
        {
            "id": "age", "group": "people", "name": "Median age", "icon": "l-age", "emoji": "🎂",
            "unit": "years", "format": "years", "scale": "linear",
            "ramp": ["#0d2b45", "#1f5a7a", "#3f8fa0", "#8cc0a8", "#e3e0a6", "#f7f3d6"], "higher_is": "neutral",
            "source": mye_src, "values": mean_of("age", 1),
            "description": f"Median age of residents, {mye_v}, from single-year-of-age estimates (ONS mid-year "
            f"population estimates). {SPREAD}",
            "note": "District medians: a hex shows its district's figure, not the age of its own residents.",
        },
        {
            "id": "growth", "group": "people", "name": "Population growth", "icon": "l-growth", "emoji": "📈",
            "unit": "%", "format": "float", "scale": "linear",
            "ramp": ["#5e1d1d", "#a8433a", "#e3a07c", "#f2efe6", "#8fc1a9", "#2f7f6b"], "higher_is": "neutral",
            "source": mye_src, "values": mean_of("growth", 2),
            "description": f"Percentage change in the number of residents from mid-{start} to mid-{year} (ONS mid-year "
            f"population estimates, both years on today's district boundaries). {SPREAD}",
            "note": "Whole-district change: a new estate on one edge of a district colours all of it.",
        },
        {
            "id": "gdp_per_head", "group": "prosperity", "name": "GDP per head", "icon": "l-income-gbp", "emoji": "💷",
            "unit": f"£ per resident, {gdp_year}", "format": "gbp", "scale": "log",
            "ramp": ["#2b1a08", "#5c3a12", "#8f6420", "#c49a3a", "#e6cd74", "#fbf3c4"], "higher_is": "good",
            "source": "ons_gdp", "values": per_head(),
            "description": f"Gross domestic product at current market prices, {gdp_year} (ONS regional GDP, "
            f"balanced), divided by the district's residents in mid-{gdp_year} (ONS mid-year estimates). {SPREAD}",
            "note": "GDP is counted where people work but divided by where they live, so commuter districts look "
            "poorer and city centres (the City of London, Westminster) far richer than their residents are.",
        },
        {
            "id": "unemployment", "group": "prosperity", "name": "Unemployment", "icon": "unemployment", "emoji": "😐",
            "unit": f"of the economically active, {unemp['period']}", "format": "pct", "scale": "linear",
            "ramp": ["#0f2a2a", "#1f5450", "#4d8a6e", "#c9b86a", "#e0844a", "#b5333a"], "higher_is": "bad",
            "source": "unemployment", "values": unemployment(), "no_data_regions": ["TLN"],
            "description": f"Unemployed residents aged 16+ as a share of the economically active, {unemp['period']}: "
            "ONS model-based estimates for Great Britain's local authorities (the Annual Population Survey combined "
            "with claimant counts). A hex adds up its districts' unemployed and economically active, weighted by the "
            "share of each district in it.",
            "note": "Modelled estimates with wide margins for small authorities. Northern Ireland's councils have no "
            "published figure (survey suppressed), nor the Isles of Scilly or the City of London.",
        },
        {
            "id": "house_price", "group": "prosperity", "name": "House price", "icon": "l-home", "emoji": "🏠",
            "unit": f"£, {price_month}", "format": "gbp", "scale": "log",
            "ramp": ["#1a1230", "#3b2a5e", "#6a4a86", "#a06f9a", "#d6a3a4", "#f8e2c8"], "higher_is": "neutral",
            "source": "uk_hpi", "values": mean_of("price", 0),
            "description": f"Average price of homes sold, {price_month} (UK House Price Index: HM Land Registry, "
            "Registers of Scotland, LPS Northern Ireland and ONS), by local authority. A mix-adjusted geometric "
            f"mean, not a median. {SPREAD}",
            "note": "The index's average (a geometric mean of sales, mix-adjusted), not a median, so it sits below a "
            "simple average. The Isles of Scilly have no figure of their own.",
        },
        {
            "id": "rent", "group": "prosperity", "name": "Rent", "icon": "l-homeownership", "emoji": "🔑",
            "unit": f"£ a month, {rent_month}", "format": "gbp_exact", "scale": "log",
            "ramp": ["#0f2133", "#1d4a63", "#2f7a86", "#77ad8e", "#d6c98a", "#fbeec9"], "higher_is": "neutral",
            "source": "pipr", "values": mean_of("rent", 0), "no_data_regions": ["TLN"],
            "description": f"Average monthly private rent of current tenancies, {rent_month} (ONS Price "
            "Index of Private Rents), by local authority. Scottish councils take their Broad Rental Market Areas' "
            f"rents, weighted by where their residents live. {SPREAD}",
            "note": "Current tenancies, not new lets, so below asking rents. Northern Ireland's councils and the Isles "
            "of Scilly have no published rent; Scotland's are blended from 18 rental market areas.",
        },
        {
            "id": "rent_burden", "group": "prosperity", "name": "Rent ÷ pay", "icon": "l-rent-burden", "emoji": "⚖️",
            "unit": "of pay", "format": "pct", "scale": "linear",
            "ramp": ["#10261c", "#2b5a3c", "#7c9a52", "#d8c46a", "#e58a4e", "#b8343a"], "higher_is": "bad",
            "source": "pipr", "values": burden(), "no_data_regions": ["TLN"],
            "description": f"A year's average private rent ({rent_month}, ONS Price Index of Private Rents) as a "
            f"share of median gross annual pay of full-time employees living there ({ashe['year']}, provisional; ONS "
            "Annual Survey of Hours and Earnings, resident analysis), by local authority: rent × 12 ÷ pay. A border "
            "hex takes its districts' mean rent over their mean pay, weighted by residents.",
            "note": "One full-time earner's gross pay, not household income, so a rough affordability signal. No "
            "figure where pay or rent is unpublished: Northern Ireland, Orkney, Monmouthshire, the Isles of Scilly.",
        },
    ]
    lenses += [
        {
            "id": "broadband", "group": "knowledge", "name": "Gigabit broadband", "icon": "l-broadband", "emoji": "📶",
            "unit": "of premises", "format": "pct", "scale": "linear",
            "ramp": ["#2a1030", "#5a2350", "#8f4a6e", "#c98a8a", "#e9c9a0", "#f8f3d0"], "higher_is": "good",
            "source": "broadband", "values": mean_of("gigabit", 3),
            "description": f"Share of homes and businesses where gigabit-capable broadband is available, "
            f"{bb['period']} (Ofcom Connected Nations), by local authority. {SPREAD}",
            "note": "Availability, not take-up: a premises counts if a gigabit line can be ordered there.",
        },
        {
            "id": "deprivation", "group": "prosperity", "name": "Deprivation", "icon": "l-poverty", "emoji": "🏚️",
            "unit": "of small areas in the nation's most deprived 10%", "format": "pct", "scale": "linear",
            "ramp": ["#10261c", "#2b5a3c", "#7c9a52", "#d8c46a", "#e58a4e", "#b8343a"], "higher_is": "bad",
            "source": "deprivation", "values": mean_of("deprived", 3),
            "description": "Share of the local authority's small areas that rank in their own nation's most deprived "
            f"10% on its index of multiple deprivation ({dep['indices']}). {SPREAD}",
            "note": "Each nation ranks its own small areas on its own index, so compare places within a nation, "
            "not across them: 10% of England's areas are in England's most deprived tenth by definition.",
        },
    ]
    pct, cover = world.get("pct"), world.get("cover")
    for lid, (keys, meta) in LAND_LENSES.items():
        values = [round(sum(pct[k][i] for k in keys) / 100, 2) if owner[i] >= 0 and cover[i] else None
                  for i in range(grid.size)]
        lenses.append({"id": lid, "group": "land", **meta, "unit": "share of land", "format": "pct",
                       "scale": "linear", "higher_is": "neutral", "source": "landcover", "values": values})

    for lens in lenses:
        if "domain" not in lens:
            lens["domain"] = percentile_domain(lens["values"], lens["scale"] == "log")
            lens["description"] += DOMAIN_NOTE
    groups = [g for g in GROUPS if any(l["group"] == g["id"] for l in lenses)]
    write_web("lenses.json", {"vintage": mye_payload["vintage"], "groups": groups, "lenses": lenses})
    print("    " + ", ".join(f"{l['id']} {l['domain']}" for l in lenses))


def check(web_dir) -> list[tuple[str, str]]:
    """Every UK lens carries its legend caveat; coverage summary."""
    import json

    path = web_dir / "lenses.json"
    if not path.exists():
        return [("NOTE", "lenses.json: missing")]
    doc = json.loads(path.read_text())
    out = []
    no_note = [l.get("id") for l in doc.get("lenses", []) if not l.get("note")]
    if no_note:
        out.append(("NOTE", f"lenses without a legend caveat (note): {no_note}"))
    cover = {l["id"]: sum(v is not None for v in l["values"]) for l in doc.get("lenses", []) if "values" in l}
    out.append(("PASS" if not no_note else "NOTE", f"{len(cover)} lenses; hexes with a value: {cover}"))
    return out
