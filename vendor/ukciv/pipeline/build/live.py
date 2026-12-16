"""live_units.json: which Elexon BM units belong to which power station on the map, for the live layer.

The Pages Function (edge/live.json.js) reads this file to know which units to ask Elexon about and how to add them up;
the browser reads it for each station's metered capacity (the capacity of its units, which can be less than the
station's, since a hex cluster of wind farms may hold some without units) and for the fuel names in the national mix.

The crosswalk itself (sources/_bmu_sites.py) is keyed by the DUKES or REPD row, not by map item, so it survives
changes in how rows are grouped into items. This builder raises if the crosswalk names a unit Elexon doesn't list,
or one whose fuel type doesn't fit the station, or the same unit for two items.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from ..core.paths import WEB_DATA
from ..core.store import load_interim, write_web

REQUIRES = ["elexon_units", "_resource_members", "resources.json"]
PRODUCES = ["live_units.json"]

# Elexon fuel types a station's units may have, by map resource type. Elexon leaves many embedded units' fuel blank
# (None), which fits any type; a recorded fuel must match.
FUEL_FIT = {
    "nuclear": {"NUCLEAR"}, "gas_plant": {"CCGT", "OCGT"}, "offshore_wind": {"WIND"}, "wind": {"WIND"},
    "solar": {"OTHER"}, "battery": {"OTHER"}, "hydro": {"NPSHYD"}, "pumped_storage": {"PS"}, "biomass": {"BIOMASS"},
}
FUEL_FIT = {k: v | {None} for k, v in FUEL_FIT.items()}

# FUELINST fuel types, as the Energy advisor names them. Interconnectors are imports (or exports when negative).
FUELS = {
    "CCGT": "Gas, combined cycle", "OCGT": "Gas, open cycle", "WIND": "Wind", "NUCLEAR": "Nuclear",
    "BIOMASS": "Biomass", "NPSHYD": "Hydro", "PS": "Pumped storage", "COAL": "Coal", "OIL": "Oil", "OTHER": "Other",
    "INTFR": "IFA, France", "INTIFA2": "IFA2, France", "INTELEC": "ElecLink, France", "INTNED": "BritNed, Netherlands",
    "INTNEM": "Nemo Link, Belgium", "INTNSL": "North Sea Link, Norway", "INTVKL": "Viking Link, Denmark",
    "INTEW": "East West, Ireland", "INTGRNL": "Greenlink, Ireland", "INTIRL": "Moyle, Northern Ireland",
}

NOTE = ("Live figures are each unit's physical notification: the output it has told the grid it will generate this "
        "half hour. Balancing actions can change what it actually does, and Elexon's metered figures follow days "
        "later. Great Britain only: Northern Ireland trades in the all-island market. Stations embedded in local "
        "networks, most solar farms among them, have no live figure.")


def crosswalk(members: dict[str, list[dict]], items: dict[str, dict], ref: dict[str, dict],
              table: dict[str, list[str]], also: dict[str, list[str]] | None = None) -> tuple[dict[str, str], dict[str, dict]]:
    """Map item id ← its members' units. Returns (unit → item id, item id → {metered_mw, unit_mw, units[, with]}).

    `metered_mw` is the capacity the live figure is a share of: per row, the smaller of its units' registered capacity
    and the row's own capacity (plus the rows in `also` that the same units meter), added up per item. Registered
    capacity can be far above a farm's nameplate, so the nameplate caps it. `with` names rows in other items whose
    output the item's units include (Clyde 2 inside Clyde's units).
    """
    also = also or {}
    key_row = {f"{m['src']}:{m['id']}": (iid, m) for iid, ms in members.items() for m in ms}
    unknown = sorted(k for k in [*table, *also, *(x for xs in also.values() for x in xs)] if k not in key_row)
    if unknown:
        raise RuntimeError(f"live: the crosswalk names rows no map item holds: {', '.join(unknown[:5])}")
    unit_item: dict[str, str] = {}
    out: dict[str, dict] = {}
    for key, units in table.items():
        iid, row = key_row[key]
        kind = items[iid]["type"]
        for u in units:
            r = ref.get(u)
            if r is None:
                raise RuntimeError(f"live: {key} names unit {u}, which Elexon does not list")
            if r["fuel"] not in FUEL_FIT[kind]:
                raise RuntimeError(f"live: {key} ({kind}) names unit {u} with fuel {r['fuel']}")
            if unit_item.get(u, iid) != iid:
                raise RuntimeError(f"live: unit {u} is named for both {unit_item[u]} and {iid}")
            unit_item[u] = iid
        unit_mw = sum(ref[u]["mw"] for u in units)
        extra = [key_row[k] for k in also.get(key, [])]
        row_mw = (row["mw"] or 0) + sum(m["mw"] or 0 for _, m in extra)
        o = out.setdefault(iid, {"metered_mw": 0.0, "unit_mw": 0.0, "units": 0})
        o["metered_mw"] += min(unit_mw, row_mw) if row_mw else unit_mw
        o["unit_mw"] += unit_mw
        o["units"] += len(units)
        names = [m["name"] for other, m in extra if other != iid]
        if names:
            o.setdefault("with", []).extend(names)
    for o in out.values():
        o["metered_mw"], o["unit_mw"] = round(o["metered_mw"]), round(o["unit_mw"])
    return unit_item, out


def build() -> None:
    elexon = load_interim("elexon_units")
    members = load_interim("_resource_members")["items"]
    items = {i["id"]: i for i in json.loads((WEB_DATA / "resources.json").read_text())["items"]}
    unit_item, per_item = crosswalk(members, items, elexon["units"], elexon["crosswalk"], elexon.get("also"))
    write_web("live_units.json", {
        "version": 1, "vintage": elexon.get("vintage") or "Elexon BM units", "sources": ["elexon_units"],
        "credit": elexon["credit"], "licence_url": elexon["licence_url"], "note": NOTE,
        "fuels": FUELS, "units": unit_item, "items": per_item,
    })
    by_type = Counter(items[i]["type"] for i in per_item)
    print(f"    {len(unit_item)} units on {len(per_item)} map items ({', '.join(f'{t} {n}' for t, n in by_type.most_common())})")


def check(web_dir) -> list[tuple[str, str]]:
    path = Path(web_dir) / "live_units.json"
    if not path.exists():
        return [("NOTE", "live_units.json not built (optional)")]
    d = json.loads(path.read_text())
    res = Path(web_dir) / "resources.json"
    items = {i["id"]: i for i in json.loads(res.read_text())["items"]} if res.exists() else {}
    bad = []
    if d.get("version") != 1 or d.get("sources") != ["elexon_units"] or "Elexon" not in (d.get("credit") or ""):
        bad.append("needs version 1, sources [elexon_units] and Elexon's credit line")
    for u, iid in (d.get("units") or {}).items():
        if iid not in items:
            bad.append(f"unit {u} points at {iid!r}, which resources.json does not have")
        elif iid not in (d.get("items") or {}):
            bad.append(f"unit {u}'s item {iid!r} has no metered capacity")
    over = [iid for iid, o in (d.get("items") or {}).items()
            if iid in items and items[iid].get("value") and o["metered_mw"] > 1.5 * items[iid]["value"]]
    out = [("FAIL", f"live_units.json: {b}") for b in bad[:10]]
    if over:
        out.append(("WARN", f"live_units.json: units add up to over 1.5x the station's capacity: {', '.join(over[:8])}"))
    if not bad:
        out.append(("PASS", f"live_units.json: {len(d.get('units') or {})} units on {len(d.get('items') or {})} power sites"))
    return out
