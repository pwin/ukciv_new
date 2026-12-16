"""Resources: the UK's power stations and renewable clusters, its offshore oil and gas fields and main fishing ports.

Sites come from DUKES 5.11 (nuclear, gas, hydro) and the Renewable Energy Planning Database (offshore wind,
onshore wind, solar, battery storage, biomass, pumped storage); oil and gas fields from the North Sea Transition
Authority (2025 production by mass); fishing ports from the MMO's UK Sea Fisheries Statistics (value landed by UK
vessels). Large stations are one item each (units at the
same location are added up); onshore wind, solar and batteries are many small sites, so they are summed per hex
and a hex is shown when its total passes the type's threshold. Each type's description states its threshold.

Each item's `state` is the region owning its hex (or the nearest land hex for a coastal station; null for
offshore wind farms), and `cbsa` the city (TTWA) whose footprint holds the hex, biggest city first.

Each item has a stable `id` (its type and its largest unit's name, as a slug). The interim "_resource_members" lists
the DUKES and REPD rows behind each item, which the live builder matches to Elexon's balancing mechanism units.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict

from ..core.geo import MapProjection
from ..core.hexgrid import HexGrid
from ..core.store import load_interim, save_interim, write_web
from .locate import Locator

REQUIRES = ["_world", "ons_boundaries", "repd", "dukes", "nsta_fields", "mmo_landings", "cities.json"]
PRODUCES = ["resources.json", "_resource_members"]

GAS_MIN_MW = 500
HYDRO_MIN_MW = 20
BIOMASS_MIN_MW = 30
PUMPED_MIN_MW = 100
OFFSHORE_MIN_MW = 100
HEX_MIN_MW = {"wind": 100, "solar": 50, "battery": 100}
HEX_TECH = {"wind": {"Wind Onshore"}, "solar": {"Solar Photovoltaics"}, "battery": {"Battery"}}
FISHING_MIN_GBP = 5_000_000
OIL_GAS_MIN_T = 300_000
FIELD_TYPE = {"OIL": "Oil field", "GAS": "Gas field", "COND": "Gas condensate field"}
# Facts about a field that its production figure alone would hide.
FIELD_NOTES = {"ROUGH": "also used to store gas, so its output may include gas injected earlier"}
FISH_GROUPS = {"demersal": "demersal fish", "pelagic": "pelagic fish", "shellfish": "shellfish"}

TYPES = [
    {"id": "nuclear", "name": "Nuclear power station", "category": "energy", "emoji": "☢️", "icon": "r-nuclear",
     "color": "#e8d44d", "unit": "MW", "source": "dukes",
     "description": "Every nuclear power station in service (DUKES 5.11). Value is the station's installed "
     "capacity; Heysham 1 and 2 share a site and are listed separately."},
    {"id": "gas_plant", "name": "Gas power station", "category": "energy", "emoji": "⚡", "icon": "r-gas_plant",
     "color": "#f08a24", "unit": "MW", "source": "dukes",
     "description": f"Gas-fired stations of at least {GAS_MIN_MW:,} MW installed capacity (DUKES 5.11; combined-cycle, "
     "steam and open-cycle units at one site are added up)."},
    {"id": "offshore_wind", "name": "Offshore wind farm", "category": "energy", "emoji": "🌊", "icon": "r-wind",
     "color": "#5fb8d6", "unit": "MW", "source": "repd",
     "description": f"Operational offshore wind farms of at least {OFFSHORE_MIN_MW} MW (Renewable Energy Planning "
     "Database), drawn at their REPD location. Farms beyond the edge of the map are left out."},
    {"id": "wind", "name": "Wind farms", "category": "energy", "emoji": "🌬️", "icon": "r-wind", "color": "#9fd8cb",
     "unit": "MW", "source": "repd",
     "description": f"Operational onshore wind capacity, shown where a hex's sites add up to at least "
     f"{HEX_MIN_MW['wind']} MW (Renewable Energy Planning Database; sites of 150 kW or more)."},
    {"id": "solar", "name": "Solar farms", "category": "energy", "emoji": "☀️", "icon": "r-solar", "color": "#ffc93c",
     "unit": "MW", "source": "repd",
     "description": f"Operational solar farms, shown where a hex's sites add up to at least {HEX_MIN_MW['solar']} MW "
     "(Renewable Energy Planning Database; rooftop and small schemes under 150 kW are not included)."},
    {"id": "battery", "name": "Battery storage", "category": "energy", "emoji": "🔋", "icon": "r-battery",
     "color": "#7bc96f", "unit": "MW", "source": "repd",
     "description": f"Operational battery storage, shown where a hex's sites add up to at least "
     f"{HEX_MIN_MW['battery']} MW (Renewable Energy Planning Database)."},
    {"id": "hydro", "name": "Hydroelectric scheme", "category": "energy", "emoji": "💧", "icon": "r-hydro",
     "color": "#3fa7d6", "unit": "MW", "source": "dukes",
     "description": f"Large hydro stations of at least {HYDRO_MIN_MW} MW (DUKES 5.11), mostly Scotland's mid-century "
     "schemes. Value is the installed capacity."},
    {"id": "pumped_storage", "name": "Pumped-storage hydro", "category": "energy", "emoji": "🔄",
     "icon": "r-pumped_storage", "color": "#2f7fb8", "unit": "MW", "source": "repd",
     "description": f"Pumped-storage stations of at least {PUMPED_MIN_MW} MW (Renewable Energy Planning Database): "
     "grid batteries made of two reservoirs, such as Dinorwig and Cruachan."},
    {"id": "biomass", "name": "Biomass power station", "category": "energy", "emoji": "🌳", "icon": "r-biomass",
     "color": "#8a9a3b", "unit": "MW", "source": "repd",
     "description": f"Operational biomass stations of at least {BIOMASS_MIN_MW} MW, dedicated or converted from coal "
     "(Renewable Energy Planning Database; units at one site, such as Drax's four, are added up)."},
    {"id": "oil_gas_field", "name": "Oil and gas field", "category": "energy", "emoji": "🛢️", "icon": "r-oil",
     "color": "#d4a35a", "unit": "tonnes", "source": "nsta_fields",
     "description": f"Offshore oil and gas fields that produced at least {OIL_GAS_MIN_T:,} tonnes of oil, condensate "
     "and gas in 2025, drawn at the centre of the field (North Sea Transition Authority field outlines and production "
     "returns). Value is that year's production by mass, so oil and gas add up without converting gas to oil "
     "equivalent; associated gas counts as produced even where it is then burnt as fuel, flared or injected back. "
     "Onshore fields, such as Wytch Farm, are not included. Contains information provided by the North Sea "
     "Transition Authority and/or other third parties."},
    {"id": "fishing_port", "name": "Fishing port", "category": "agri", "emoji": "🐟", "icon": "r-fish",
     "color": "#e8846b", "unit": "£", "source": "mmo_landings",
     "description": f"Ports where UK vessels landed at least £{FISHING_MIN_GBP // 1_000_000} million of fish and "
     "shellfish in 2025 (Marine Management Organisation, UK Sea Fisheries Statistics, Table 2.13). Value is the "
     "value landed; landings by foreign vessels are not counted. Demersal fish, such as cod and haddock, live near "
     "the seabed; pelagic fish, such as mackerel and herring, in open water. These are official statistics but no "
     "longer accredited: the designation was suspended in December 2024 and cancelled in October 2026 while the "
     "MMO improves its methods."},
]
SUMMARY_NOTE = ("Totals of the mapped sites only (each type's threshold applies), so not a region's or the UK's total "
                "generating capacity, production or catch.")


def oil_gas_detail(f: dict) -> str:
    """'Oil field, BP; 3.14 million tonnes in 2025, 2.94 oil and condensate, 0.20 gas; producing since 1998' for a
    field from nsta_fields."""
    mt = lambda t: f"{t / 1e6:.2f}"
    kind = FIELD_TYPE.get(f.get("type"), "Field")
    head = f"{kind}, {f['operator']}" if f.get("operator") else kind
    total, oil, gas = f["total_t"], f["oil_t"], f["gas_t"]
    mix = ("nearly all gas" if oil < 0.05 * total else "nearly all oil and condensate" if gas < 0.05 * total
           else f"{mt(oil)} oil and condensate, {mt(gas)} gas")
    out = f"{head}; {mt(total)} million tonnes in 2025, {mix}"
    status = (f.get("status") or "").split(" - ")[0]
    if status == "PRODUCING":
        out += f"; producing since {f['since']}" if f.get("since") else ""
    elif status:
        out += "; production " + ("is now suspended" if "SUSPENDED" in status else "has since ceased")
    if f["key"] in FIELD_NOTES:
        out += f"; {FIELD_NOTES[f['key']]}"
    return out


def fishing_detail(p: dict) -> str:
    """'180,125 t landed (£244M in 2024); mostly pelagic fish' for a port from mmo_landings (money written as the
    map writes it: £244M, £43.9M)."""
    v0 = p.get("value_prev")
    prev = f" (£{v0 / 1e6:.{0 if v0 >= 1e8 else 1}f}M in 2024)" if v0 else ""
    group, v = max(p["by_group"].items(), key=lambda kv: kv[1])
    mix = f"mostly {FISH_GROUPS[group]}" if p["value"] and v / p["value"] > 0.5 else "a mixed catch"
    return f"{p['tonnes']:,} t landed{prev}; {mix}"


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def member(src: str, row: dict) -> dict:
    """A DUKES or REPD row behind a map item. DUKES rows have no id of their own, so their name is the key."""
    return {"src": src, "id": row["id"] if src == "repd" else row["name"], "name": row["name"], "mw": row["mw"],
            "tech": row.get("tech") or row.get("type")}


def group_by_site(rows: list[dict], key=lambda r: (round(r["lon"], 3), round(r["lat"], 3))) -> list[list[dict]]:
    """Units at the same location (to ~100 m) → one site."""
    out: dict = defaultdict(list)
    for r in rows:
        out[key(r)].append(r)
    return list(out.values())


def site_name(units: list[dict]) -> str:
    """The shortest unit name that the others start with, else the biggest unit's name ('Drax Biomass Power Station
    - Unit 1' … 'Unit 4' → 'Drax Biomass Power Station')."""
    names = [u["name"] for u in sorted(units, key=lambda u: -(u.get("mw") or 0))]
    if len(names) == 1:
        return names[0]
    common = names[0]
    for n in names[1:]:
        while not n.startswith(common):
            common = common[:-1]
    common = re.sub(r"(\s*[-–(,]\s*|\s+)(units?|phase|stage)?\s*\d*$", "", common, flags=re.I).rstrip(" -–(,")
    return common if len(common) >= 4 else names[0]


def build() -> None:
    world = load_interim("_world")
    proj = MapProjection(**world["projection"])
    grid = HexGrid(**world["grid"])
    repd = load_interim("repd")["sites"]
    dukes = load_interim("dukes")["stations"]
    fish = load_interim("mmo_landings")["ports"]
    oil_gas = load_interim("nsta_fields")["fields"]

    loc = Locator(world)

    def place(lon: float, lat: float, offshore: bool = False):
        at = loc.place(lon, lat, offshore)
        if at is None and not offshore:  # a point more than two rings from land keeps its hex, with no region
            x, y = proj(lon, lat)
            cell = grid.cell_at(x, y)
            at = None if cell < 0 else {"x": round(x, 1), "y": round(y, 1), "cell": cell, "state": None, "cbsa": None}
        return at and {k: at[k] for k in ("x", "y", "cell", "state", "cbsa")}

    items, off_map, members, ids = [], [], {}, set()

    def add(type_id, name, lon, lat, mw, detail, offshore=False, key=None, rows=()):
        at = place(lon, lat, offshore)
        if at is None:
            off_map.append(name)
            return
        base = slug(f"{type_id}-{key or name}")
        item_id, n = base, 1
        while item_id in ids:
            n += 1
            item_id = f"{base}-{n}"
        ids.add(item_id)
        if rows:
            members[item_id] = list(rows)
        items.append({"id": item_id, "type": type_id, "name": name, **at,
                      "value": round(mw) if mw is not None else None, "detail": detail})

    def stations(rows, type_id, min_mw, detail, src):
        for units in group_by_site(rows):
            mw = sum(u["mw"] or 0 for u in units)
            if mw >= min_mw:
                lon = sum(u["lon"] for u in units) / len(units)
                lat = sum(u["lat"] for u in units) / len(units)
                name = site_name(units)
                add(type_id, name, lon, lat, mw, detail(units), rows=[member(src, u) for u in units])

    def years(units):
        ys = sorted({u["year"] for u in units if u.get("year")})
        return "" if not ys else f", commissioned {ys[0]}" if len(ys) == 1 else f", commissioned {ys[0]}–{ys[-1]}"

    def company(units):
        cs = sorted({u["company"] for u in units if u.get("company")})
        return f"; {', '.join(cs)}" if cs else ""

    for u in (u for u in dukes if u["technology"] == "Nuclear"):
        add("nuclear", u["name"], u["lon"], u["lat"], u["mw"], f"{u['type']} reactors{years([u])}{company([u])}",
            rows=[member("dukes", u)])
    stations([u for u in dukes if u["technology"] == "Fossil Fuel" and u["fuel"] == "Natural Gas"], "gas_plant",
             GAS_MIN_MW, lambda us: f"{', '.join(sorted({u['type'] for u in us}))}{years(us)}{company(us)}", "dukes")
    stations([u for u in dukes if u["type"] == "Large Hydro"], "hydro", HYDRO_MIN_MW,
             lambda us: f"Hydro{years(us)}{company(us)}", "dukes")
    stations([s for s in repd if s["tech"] == "Pumped Storage Hydroelectricity"], "pumped_storage", PUMPED_MIN_MW,
             lambda us: f"Pumped storage{company([{'company': u['operator']} for u in us])}", "repd")
    stations([s for s in repd if s["tech"] in ("Biomass (dedicated)", "Biomass (co-firing)")], "biomass", BIOMASS_MIN_MW,
             lambda us: f"{len(us)} unit{'s' if len(us) > 1 else ''}{company([{'company': u['operator']} for u in us])}",
             "repd")
    for s in repd:
        if s["tech"] == "Wind Offshore" and (s["mw"] or 0) >= OFFSHORE_MIN_MW:
            add("offshore_wind", s["name"], s["lon"], s["lat"], s["mw"],
                f"Offshore wind{'; ' + s['operator'] if s['operator'] else ''}", offshore=True, rows=[member("repd", s)])

    for f in oil_gas:
        if f["total_t"] < OIL_GAS_MIN_T:
            continue
        if f["lon"] is None:
            raise RuntimeError(f"resources: oil and gas field {f['name']!r} passes the threshold but has no position "
                               "(see field_key in sources/nsta.py)")
        add("oil_gas_field", f["name"], f["lon"], f["lat"], f["total_t"], oil_gas_detail(f), offshore=True)

    for p in fish:
        if p["value"] < FISHING_MIN_GBP:
            continue
        if p["lon"] is None:
            raise RuntimeError(f"resources: fishing port {p['name']!r} passes the threshold but has no position "
                               "(add it to PORT_PLACES in sources/fishing.py)")
        add("fishing_port", p["name"], p["lon"], p["lat"], p["value"], fishing_detail(p))

    # Hex clusters: onshore wind, solar, batteries.
    for type_id, techs in HEX_TECH.items():
        by_cell: dict[int, list] = defaultdict(list)
        for s in repd:
            if s["tech"] in techs and s["mw"]:
                x, y = proj(s["lon"], s["lat"])
                cell = grid.cell_at(x, y)
                if cell >= 0:
                    by_cell[cell].append((s, x, y))
        for cell, sites in by_cell.items():
            mw = sum(s["mw"] for s, _, _ in sites)
            if mw < HEX_MIN_MW[type_id]:
                continue
            big = max(sites, key=lambda t: t[0]["mw"])[0]
            lon = sum(s["lon"] * s["mw"] for s, _, _ in sites) / mw
            lat = sum(s["lat"] * s["mw"] for s, _, _ in sites) / mw
            n = len(sites)
            name = big["name"] if n == 1 else f"{big['name']} and {n - 1} other site{'s' if n > 2 else ''}"
            add(type_id, name, lon, lat, mw, f"{n} site{'s' if n > 1 else ''}; largest {big['name']} ({big['mw']:g} MW)",
                key=big["name"], rows=[member("repd", s) for s, _, _ in sites])

    order = {t["id"]: i for i, t in enumerate(TYPES)}
    items.sort(key=lambda it: (order[it["type"]], -(it["value"] or 0)))
    national = {t["id"]: {"count": 0, "value": 0, "unit": t["unit"]} for t in TYPES}
    states: dict[str, dict] = {}
    unit = {t["id"]: t["unit"] for t in TYPES}
    for it in items:
        rows = [national[it["type"]]]
        if it["state"]:
            rows.append(states.setdefault(it["state"], {}).setdefault(it["type"], {"count": 0, "value": 0, "unit": unit[it["type"]]}))
        for row in rows:
            row["count"] += 1
            row["value"] += it["value"] or 0
    write_web("resources.json", {"types": TYPES, "items": items,
                                 "summary": {"note": SUMMARY_NOTE, "national": national, "states": states}})
    per = ", ".join(f"{t} {v['count']} ({v['value']:,} {v['unit']})" for t, v in national.items())
    save_interim("_resource_members", {"items": members}, vintage="DUKES 5.11 and REPD rows behind each map item")
    print(f"    {len(items)} items: {per}")
    if off_map:
        print(f"    {len(off_map)} beyond the map edge: {', '.join(off_map)}")
