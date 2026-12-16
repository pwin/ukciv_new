"""States = the 12 ITL1 regions: the same economic profile as a city, ranks, and a label anchor; plus nation.json.

Population and growth are ONS mid-year estimates; employed residents and the four worker yields are the census
industry counts (Census 2021 for England, Wales and Northern Ireland; Scotland's Census 2022); Gold is ONS regional
GDP. Region and UK population and GDP are ONS's published ITL1 and UK figures, not sums of districts.

Also land-cover shares over the region's hexes and the MW of the power plants mapped in resources.json
(only the sites above each type's threshold, so not the region's total capacity).

Ranks are among the 12 regions (1 = largest). The label anchor is the region's "pole of inaccessibility" on the
hex map (the hex farthest from the border, by hex steps, or one nearly as deep that fits a bigger name), turned
along the region's long axis when that helps, and sized to fit the run of the region's own hexes through the
anchor. `size` assumes ~0.6 em per character.
"""

from __future__ import annotations

import json
import math
from collections import deque

from ..core.hexgrid import HexGrid
from ..core.paths import WEB_DATA
from ..core.store import load_interim, write_web
from ..sources.ons_boundaries import GSS_ITL1, UK_GSS
from .growth import Growth
from .housing import REQUIRES as HOUSING_SOURCES, Housing
from .yields import INDUSTRY_LABELS, YIELDS, IndustryGdp, economy

REQUIRES = ["_world", "ons_boundaries", "ons_mye", "ons_gdp", "census_industry", "resources.json", *HOUSING_SOURCES]
PRODUCES = ["states.json", "nation.json"]

# Suggested font height range, map km (the US map's 14..110 km scaled to the UK's 8 km hexes).
MIN_LABEL_KM, MAX_LABEL_KM = 4.5, 35.0
UK_CENSUS = ["K04000001", "S92000003", "N92000002"]  # England and Wales + Scotland + Northern Ireland


def label_anchor(grid: HexGrid, owner: list[int], s: int, name: str) -> dict | None:
    """{x, y, angle, size} for state index `s`, or None if it owns no hex.

    angle: degrees, clockwise on screen (y down), in (-90, 90]. size: suggested font height in map km.
    """
    cells = [i for i, o in enumerate(owner) if o == s]
    if not cells:
        return None
    # Multi-source BFS from the border hexes inward.
    dist = {}
    queue = deque()
    for c in cells:
        nb = grid.neighbours(c)
        if len(nb) < 6 or any(owner[n] != s for n in nb):
            dist[c] = 0
            queue.append(c)
    while queue:
        c = queue.popleft()
        for n in grid.neighbours(c):
            if owner[n] == s and n not in dist:
                dist[n] = dist[c] + 1
                queue.append(n)
    pts = {c: grid.center(*grid.col_row(c)) for c in cells}
    mx = sum(p[0] for p in pts.values()) / len(cells)
    my = sum(p[1] for p in pts.values()) / len(cells)

    # Principal axis of the hex centres. Labels stay horizontal unless tilting them
    # along a clearly elongated state (at most 45°) allows a much bigger name.
    sxx = sum((p[0] - mx) ** 2 for p in pts.values())
    syy = sum((p[1] - my) ** 2 for p in pts.values())
    sxy = sum((p[0] - mx) * (p[1] - my) for p in pts.values())
    theta = 0.5 * math.atan2(2 * sxy, sxx - syy)  # (-90°, 90°], clockwise on screen
    angles = [0.0] + ([theta] if 1 <= abs(math.degrees(theta)) <= 45 else [])
    step = grid.radius / 4

    def reach(x: float, y: float, ux: float, uy: float) -> float:
        """Distance (km) from (x, y) along (ux, uy) before leaving the state's hexes."""
        t = 0.0
        while True:
            c = grid.cell_at(x + (t + step) * ux, y + (t + step) * uy)
            if c < 0 or owner[c] != s:
                return t + step / 2
            t += step

    def fit(c: int, t: float) -> float:
        """Font height (km) for a label centred on hex c at angle t: ~0.6 em per character
        over 90% of the local run through c, and no taller than 80% of the local breadth.
        The run is then re-measured along the label's top and bottom edges (twice), so the
        whole box, not just its centre line, stays inside the state."""
        (x, y), ux, uy = pts[c], math.cos(t), math.sin(t)
        across = 2 * min(reach(x, y, -uy, ux), reach(x, y, uy, -ux))
        h, offsets = 0.8 * across, [0.0]
        for _ in range(3):
            along = min(
                2 * min(reach(x - o * uy, y + o * ux, ux, uy), reach(x - o * uy, y + o * ux, -ux, -uy))
                for o in offsets
            )
            h = min(h, 0.9 * along / (0.6 * max(len(name), 4)))
            offsets = [0.0, h / 2, -h / 2]
        return h

    # Candidates: the pole of inaccessibility and hexes nearly as deep; pick the one (and angle)
    # that fits the biggest label, a tilted label only if it is 25% bigger than a flat one.
    far = max(dist.values())
    best = None
    for c in cells:
        if dist[c] < far - 1:
            continue
        for t in angles:
            size = fit(c, t) / (1.25 if t else 1.0)
            score = (round(size), -math.hypot(pts[c][0] - mx, pts[c][1] - my))
            if best is None or score > best[0]:
                best = (score, c, t, size * (1.25 if t else 1.0))
    _, pole, angle, size = best
    px, py = pts[pole]
    return {
        "x": round(px, 1),
        "y": round(py, 1),
        "angle": round(math.degrees(angle), 1),
        "size": round(max(MIN_LABEL_KM, min(MAX_LABEL_KM, size)), 1),
    }


PCT_KEYS = ["forest", "crop", "pasture", "grass", "shrub", "wetland", "developed"]
ENERGY_NOTE = ("Only the power plants and wind/solar/battery clusters mapped as resources, each above its type's "
               "size threshold, are counted: this is not the region's total generating capacity.")


def land_shares(world: dict, s: int) -> dict | None:
    """Mean world `pct` (0..100) over the state's cells with land-cover samples, as 0..1 fractions."""
    pct, cover, owner = world.get("pct"), world.get("cover"), world["owner"]
    if not pct or not cover:
        return None
    cells = [i for i, o in enumerate(owner) if o == s and cover[i]]
    if not cells:
        return None
    return {k: round(sum(pct[k][i] for i in cells) / len(cells) / 100, 3) for k in PCT_KEYS}


def energy_by_state() -> dict[str, dict] | None:
    """abbr → {unit, total, by_type, sites, note} summed from resources.json items of every MW type
    (states without a mapped site get zeros under "", the default row); None if resources.json is not built."""
    path = WEB_DATA / "resources.json"
    if not path.exists():
        return None
    res = json.loads(path.read_text())
    mw_types = [t["id"] for t in res["types"] if t["unit"] == "MW"]
    mw: dict[str, dict] = {}
    sites: dict[str, dict] = {}
    for it in res["items"]:
        if it["type"] in mw_types and it.get("state"):
            mw.setdefault(it["state"], dict.fromkeys(mw_types, 0))[it["type"]] += it["value"] or 0
            sites.setdefault(it["state"], dict.fromkeys(mw_types, 0))[it["type"]] += 1
    out = {}
    for abbr in ["", *mw]:
        by_type = {k: round(v) for k, v in mw.get(abbr, dict.fromkeys(mw_types, 0)).items()}
        out[abbr] = {"unit": "MW", "total": sum(by_type.values()), "by_type": by_type,
                     "sites": sites.get(abbr, dict.fromkeys(mw_types, 0)), "note": ENERGY_NOTE}
    return out


def census_sum(areas: dict, codes: list[str]) -> dict | None:
    """Add up census_industry records; None if any is missing."""
    recs = [areas.get(c) for c in codes]
    if any(r is None for r in recs):
        return None
    return {k: sum(r[k] for r in recs) for k in recs[0]}


def build() -> None:
    housing = Housing()
    world = load_interim("_world")
    grid = HexGrid(**world["grid"])
    owner = world["owner"]
    regions = {r["code"]: r for r in load_interim("ons_boundaries")["regions"]}
    mye = load_interim("ons_mye")
    gdp = load_interim("ons_gdp")
    census = load_interim("census_industry")["areas"]
    growth = Growth(mye)
    year, gdp_year = mye["year"], gdp["year"]
    itl_gss = {itl: gss for gss, itl in GSS_ITL1.items()}

    ind_gdp = IndustryGdp(gdp, census)
    lads_in: dict[str, list[str]] = {}
    for l in load_interim("ons_boundaries")["lads"]:
        lads_in.setdefault(l["itl1"], []).append(l["code"])

    energy = energy_by_state()
    if energy is None:
        print("    resources.json not built yet: energy left null")
    states = []
    for i, code in enumerate(world["states"]):
        meta = regions[code]
        gss = itl_gss[code]
        pop = mye["areas"][gss]["pop"].get(str(year))
        econ = economy(pop, census.get(gss), (gdp["itl1"].get(code) or {}).get("gdp", {}).get(str(gdp_year)), gdp_year)
        econ.update(housing.area(gss))
        econ["gdp_by_industry"] = ind_gdp.combine(econ["gdp"], dict.fromkeys(lads_in.get(code, []), 1.0))
        econ["gdp_estimated"] = (ind_gdp.withheld_in(lads_in.get(code, [])) or None) if econ["gdp_by_industry"] else None
        states.append(
            {
                "fips": code,
                "abbr": meta["abbr"],
                "name": meta["name"],
                **econ,
                "growth": growth.area(gss),
                "growth_years": growth.years,
                "ranks": {},
                "label": label_anchor(grid, owner, i, meta["name"]),
                "land": land_shares(world, i),
                "energy": dict(energy.get(meta["abbr"]) or energy[""]) if energy is not None else None,
            }
        )
    for y in YIELDS:
        key = y["key"]
        ranked = sorted((s for s in states if s["yields"][key] is not None), key=lambda s: -s["yields"][key])
        for r, s in enumerate(ranked, 1):
            s["ranks"][key] = r
        for s in states:
            s["ranks"].setdefault(key, None)
    write_web("states.json", states)

    uk = economy(mye["areas"][UK_GSS]["pop"].get(str(year)), census_sum(census, UK_CENSUS), gdp["uk"].get(str(gdp_year)),
                 gdp_year)
    uk.update(housing.area(UK_GSS))
    # The UK's industries: its regions' plus Extra-Regio (UK GDP less the regions), so they add up to UK GDP.
    if all(s["gdp_by_industry"] for s in states) and uk["gdp"] is not None:
        nat_ind = {k: sum(s["gdp_by_industry"][k] for s in states) for k in ind_gdp.keys}
        nat_ind["extra_regio"] = uk["gdp"] - sum(s["gdp"] for s in states)
        uk["gdp_by_industry"] = nat_ind
        uk["gdp_estimated"] = ind_gdp.withheld_in(sorted(ind_gdp.withheld)) or None
        er = gdp.get("extra_regio", {}).get(str(gdp_year))
        print(f"    GDP by industry: {len(ind_gdp.by_lad)} districts; Extra-Regio £{nat_ind['extra_regio'] / 1e9:,.1f}bn"
              + (f" (ONS £{er / 1e9:,.1f}bn)" if er is not None else ""))
    nation = {
        "vintage": f"ONS mid-year population estimates, mid-{year}",
        "year": year,
        "gdp_vintage": f"ONS regional GDP (balanced), {gdp_year}",
        "nation": {**uk, "growth": growth.area(UK_GSS), "growth_years": growth.years},
        "yields": YIELDS,
        "industries": INDUSTRY_LABELS,
        "gdp_industries": ind_gdp.labels if uk["gdp_by_industry"] else None,
        "panel_vintages": housing.vintages,
    }
    write_web("nation.json", nation)
    no_label = [s["abbr"] for s in states if not s["label"]]
    print(f"    {len(states)} regions" + (f"; no hexes (no label anchor): {', '.join(no_label)}" if no_label else "")
          + f"; UK population {uk['population']:,}, GDP £{uk['gdp'] / 1e9:,.1f}bn")
