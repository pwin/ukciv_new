"""The map itself: hex grid, land/water, relief, land cover, regions, local authorities, rivers.

UK version: the "states" are the 12 ITL1 regions and the "counties" the 361 local authority districts (the
schema keeps Karpathy's field names). Also saves interim "_world" (grid + projection + per-cell region/district/
water/cover) so the other builders can drop their data onto the same hexes.
"""

from __future__ import annotations

import math
from collections import Counter

from ..core.geo import UK_ALBERS, MapProjection, Shape, ShapeIndex
from ..core.hexgrid import SQRT3, HexGrid
from ..core.store import load_interim, save_interim, write_web

REQUIRES = ["ons_boundaries", "natural_earth", "dem", "landcover"]
PRODUCES = ["_world", "world.json"]

HEX_RADIUS_KM = 8.0  # real km: ~166 km² per hex, ~1,500 UK land hexes
MARGIN_KM = 120.0

# Cell owner codes (besides region index >= 0)
WATER, FOREIGN = -1, -2

# --- tables (written to world.json so the frontend and Almanac read one definition) ---------

LAND, OCEAN, COAST, LAKE = range(4)
TIDAL_SEA_SHARE = 0.5  # share of ETOPO samples below 0 m that keeps a sea-centred hex as water
COAST_DEPTH_M = -60  # the UK sits on a shallow shelf: "open sea" starts at 60 m here (Karpathy's US map: 200 m)
WATER_TABLE = [
    {"id": LAND, "name": "Land", "rule": "At least 4 of the hex's 7 sample points (centre + 6) fall on ONS local "
     "authority or Natural Earth country outlines, unless the centre is sea and the ETOPO 2022 mean is at or below "
     "sea level, or at least half its ETOPO samples are (estuaries such as the Thames and the Severn stay water)."},
    {"id": OCEAN, "name": "Open sea", "color": "#1b4266", "rule": f"Sea deeper than {-COAST_DEPTH_M} m and not next to land."},
    {"id": COAST, "name": "Coastal waters", "color": "#2d6d97",
     "rule": f"Sea next to a land hex, or shallower than {-COAST_DEPTH_M} m (ETOPO 2022 mean)."},
    {"id": LAKE, "name": "Loch / lough", "color": "#3a80b0", "rule": "Water hex (most of its 7 sample points off "
     "land) with Natural Earth 1:10m lake points that outnumber sea points, or above sea level."},
]

WATER_NOTE = (
    "ONS boundaries (clipped to mean high water) and Natural Earth 1:10m country and lake outlines don't meet "
    "exactly. A sea hex whose ETOPO 2022 mean is above sea level (and under half of its samples below it) becomes "
    "land when at least 4 of its 6 neighbours are land, or when it touches both UK and foreign land; it takes the "
    "neighbours' majority owner. Narrow lochs and reservoirs that cover less than half a hex are land, and their "
    "river is drawn through them. Estuaries and sea lochs stay water when the hex centre is sea and its ETOPO mean "
    "is at or below sea level or at least half of its samples are. A district that no sample point hits (the Isles "
    "of Scilly) gets the hex at its centre point. A sea hex's elevation is the mean of its ETOPO samples below sea "
    "level (its water depth)."
)

FLAT, HILLS, MOUNTAINS, PEAKS = range(4)
LAND_MIN_ALT_M = -100  # ETOPO samples below this inside a land hex are treated as sea floor
# Britain's relief is low and fine-grained next to the US West, so the thresholds are scaled to it (and to 8 km
# hexes): the Pennines, the Southern Uplands and mid-Wales are hills; Snowdonia, the Lake District and the
# Highlands mountains; the high Cairngorms and Lochaber (Ben Nevis) peaks.
HILLS_STD_M, MOUNTAINS_STD_M, MOUNTAINS_MEAN_M, PEAKS_MEAN_M = 60, 130, 450, 650
RELIEF_TABLE = [
    {"id": FLAT, "name": "Flat", "rule": f"Elevation standard deviation inside the hex under {HILLS_STD_M} m."},
    {"id": HILLS, "name": "Hills", "rule": f"Elevation standard deviation ≥ {HILLS_STD_M} m."},
    {"id": MOUNTAINS, "name": "Mountains",
     "rule": f"Elevation standard deviation ≥ {MOUNTAINS_STD_M} m, or mean elevation ≥ {MOUNTAINS_MEAN_M} m."},
    {"id": PEAKS, "name": "High mountains", "rule": f"Mean elevation ≥ {PEAKS_MEAN_M} m (the Cairngorms plateau, Lochaber)."},
]
RELIEF_NOTE = (
    "From ETOPO 2022 samples (one per arc-minute, about 80 per hex) with altitude ≥ -100 m, so bays and sea floor "
    "don't count; all samples are used if none qualify. A hex whose lower 60% of land samples is flat lowland "
    "(within 60 m, under 400 m) is eased one class (a valley floor with hills at one edge). Water hexes are always flat."
)

URBAN_MIN_PCT = 30
MOSAIC = 14  # IGBP cropland/natural vegetation mosaic: counts half to cropland, half to pasture
# id, key, name, colour, IGBP classes, rule. Ids and keys are fixed by docs/DATA_CONTRACTS.md.
COVER = [
    (1, "forest_deciduous", "Broadleaf woodland", "#4f7a35", [4],
     "Woodland (IGBP 1-5 and 8) is the largest group and deciduous broadleaf (4) the largest woodland type."),
    (2, "forest_evergreen", "Conifer forest", "#2f5a3a", [1, 3],
     "Woodland is the largest group and needleleaf forest (1, 3: plantations of spruce, pine, larch) the largest type."),
    (3, "forest_mixed", "Mixed woodland", "#43703f", [5, 2, 8],
     "Woodland is the largest group and mixed forest (5), evergreen broadleaf (2) or woody savanna (8: 30-60% "
     "tree cover, which is woodland by the UK's 20% canopy definition) the largest type."),
    (4, "scrub", "Heath & scrub", "#c9b07a", [6, 7], "Shrubland (6, 7) is the largest group."),
    (5, "grassland", "Rough grassland & moor", "#a9b35a", [10],
     "Grassland (10) is the largest group: in the UK mostly upland rough grazing, moorland and coastal grass."),
    (6, "pasture", "Pasture", "#8fb04e", [9, 14],
     "Savanna (9: grass with 10-30% tree cover, which in lowland Britain is hedged pasture) plus half of the "
     "cropland/natural vegetation mosaic (14) is the largest group."),
    (7, "cropland", "Cropland", "#c2b84e", [12, 14],
     "Cropland (12) plus half of the cropland/natural vegetation mosaic (14) is the largest group."),
    (8, "wetland", "Wetland & bog", "#4f8a6e", [11], "Permanent wetland (11: fens, bogs, salt marsh) is the largest group."),
    (9, "urban", "Urban", "#8a8378", [13],
     f"Urban and built-up land (13) is ≥ {URBAN_MIN_PCT}% of the hex's land, whatever else is there."),
    (10, "barren", "Bare rock & sand", "#bfae95", [16], "Barren land (16: rock, scree, sand) is the largest group."),
    (11, "ice", "Snow & ice", "#e8eef2", [15], "Permanent snow and ice (15) is the largest group."),
]
COVER_NOTE = (
    "From MODIS MCD12Q1 (2024, IGBP classes, 500 m pixels), sampled on a 0.8 km lattice inside each UK hex (about "
    "260 points). Water (17) and no-data pixels are ignored; shares are of the remaining land points, rounded to "
    "whole percent, and the urban threshold is applied to the rounded developed share. MODIS is a global "
    "classification: it maps lowland Britain's hedged fields as savanna (shown here as pasture) and under-counts "
    "small woods. Foreign hexes (Ireland, France, the Isle of Man...) have cover 0 (none)."
)
# Groups competing for the dominant cover (urban is decided by its threshold first), as {group: {class: weight}}.
GROUPS = {
    "forest": {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 8: 1}, "scrub": {6: 1, 7: 1}, "grassland": {10: 1},
    "pasture": {9: 1, MOSAIC: 0.5}, "cropland": {12: 1, MOSAIC: 0.5}, "wetland": {11: 1}, "barren": {16: 1},
    "ice": {15: 1},
}
FOREST_ID = {1: 2, 3: 2, 4: 1, 5: 3, 2: 3, 8: 3}  # IGBP class → cover id of that woodland type
GROUP_ID = {"scrub": 4, "grassland": 5, "pasture": 6, "cropland": 7, "wetland": 8, "barren": 10, "ice": 11}
URBAN_ID = 9
PCT = {
    "forest": {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 8: 1}, "crop": {12: 1, MOSAIC: 0.5}, "pasture": {9: 1, MOSAIC: 0.5},
    "grass": {10: 1}, "shrub": {6: 1, 7: 1}, "wetland": {11: 1}, "developed": {13: 1},
}
LANDCOVER_STEP_KM = 0.8
NO_LAND = (0, 17)  # no data, water


def classify_relief(mean: float, std: float) -> int:
    if mean >= PEAKS_MEAN_M:
        return PEAKS
    if std >= MOUNTAINS_STD_M or mean >= MOUNTAINS_MEAN_M:
        return MOUNTAINS
    if std >= HILLS_STD_M:
        return HILLS
    return FLAT


def is_valley_floor(samples: list) -> bool:
    """True when the lower 60% of a hex's land samples is flat lowland (within 60 m, under 400 m): the hex is mostly
    valley floor even if a range at its edge makes the whole hex's spread look hilly or mountainous."""
    if len(samples) < 6:
        return False
    v = sorted(samples)
    lo = v[: max(3, int(len(v) * 0.6))]
    return lo[-1] < 400 and lo[-1] - lo[0] < 60


def weighted(counts: Counter, weights: dict) -> float:
    return sum(counts[c] * w for c, w in weights.items())


def dominant_cover(counts: Counter, land: int) -> int:
    """Cover id for a hex from its IGBP class counts (land = points that are not water or no data)."""
    if not land:
        return 0
    if round(100 * counts[13] / land) >= URBAN_MIN_PCT:  # same rounding as pct.developed
        return URBAN_ID
    best, best_n = None, 0
    for g, weights in GROUPS.items():  # dict order breaks ties
        n = weighted(counts, weights)
        if n > best_n:
            best, best_n = g, n
    if best is None:
        return 0  # only built-up land below the urban threshold
    if best == "forest":
        return FOREST_ID[max(GROUPS["forest"], key=lambda c: counts[c])]
    return GROUP_ID[best]


def simplify(points: list[tuple[float, float]], min_km: float) -> list[tuple[float, float]]:
    out = [points[0]]
    for p in points[1:-1]:
        if math.dist(p, out[-1]) >= min_km:
            out.append(p)
    out.append(points[-1])
    return out


def clip_segment(p, q, w, h):
    """Liang–Barsky: the part of segment p→q inside [0,w]×[0,h], or None."""
    (x0, y0), (x1, y1) = p, q
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for pk, qk in ((-dx, x0), (dx, w - x0), (-dy, y0), (dy, h - y0)):
        if pk == 0:
            if qk < 0:
                return None
            continue
        t = qk / pk
        if pk < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return None
    return (x0 + t0 * dx, y0 + t0 * dy), (x0 + t1 * dx, y0 + t1 * dy)


def clip_polyline(pts, w, h) -> list[list[tuple[float, float]]]:
    """Split a polyline into the pieces that lie inside the map rectangle."""
    pieces, cur = [], []
    for p, q in zip(pts, pts[1:]):
        seg = clip_segment(p, q, w, h)
        if seg is None:
            if len(cur) >= 2:
                pieces.append(cur)
            cur = []
            continue
        a, b = seg
        if cur and math.dist(cur[-1], a) < 1e-9:
            cur.append(b)
        else:
            if len(cur) >= 2:
                pieces.append(cur)
            cur = [a, b]
        if b != q:  # left the map inside this segment
            pieces.append(cur)
            cur = []
    if len(cur) >= 2:
        pieces.append(cur)
    return pieces


def land_runs(pts, is_land, step: float = 1.0) -> list[list[tuple[float, float]]]:
    """Split a projected polyline (densified every `step` km) into the runs whose points satisfy is_land."""
    runs, cur = [], []
    for k, (p, q) in enumerate(zip(pts, pts[1:])):
        n = max(1, math.ceil(math.dist(p, q) / step))
        for j in range(0 if k == 0 else 1, n + 1):
            t = j / n
            pt = (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))
            if is_land(pt):
                cur.append(pt)
            else:
                if len(cur) >= 2:
                    runs.append(cur)
                cur = []
    if len(cur) >= 2:
        runs.append(cur)
    return runs


def join_lines(lines: list[list[tuple[float, float]]], tol: float = 0.5) -> list[list[tuple[float, float]]]:
    """Greedily join polylines whose ends meet (within `tol` km), reversing pieces as needed."""
    lines = [list(l) for l in lines]
    joined = True
    while joined:
        joined = False
        for a in range(len(lines)):
            for b in range(len(lines)):
                if a == b or not lines[a] or not lines[b]:
                    continue
                la, lb = lines[a], lines[b]
                for la2, lb2 in ((la, lb), (la, lb[::-1]), (la[::-1], lb), (la[::-1], lb[::-1])):
                    if math.dist(la2[-1], lb2[0]) <= tol:
                        lines[a] = la2 + lb2[1:]
                        lines[b] = []
                        joined = True
                        break
        lines = [l for l in lines if l]
    return lines


def hex_lattice(radius: float, step: float) -> list[tuple[float, float]]:
    """Offsets of a square lattice (spacing `step`) that fall inside a pointy-top hex."""
    half_w = SQRT3 / 2 * radius
    n = int(radius // step) + 1
    out = []
    for iy in range(-n, n + 1):
        for ix in range(-n, n + 1):
            x, y = (ix + 0.5) * step, (iy + 0.5) * step
            if abs(x) <= half_w and abs(y) <= radius - abs(x) / SQRT3:
                out.append((x, y))
    return out


def majority(values: list, centre) -> object:
    """Most common value; ties go to `centre` if it is among the tied, else to the first seen."""
    counts = Counter(values)
    top = max(counts.values())
    tied = [v for v in counts if counts[v] == top]
    return centre if centre in tied else tied[0]


def sample_offsets(radius: float) -> list[tuple[float, float]]:
    """The centre plus six points 60% of the way to each corner (the 7 ownership / county samples)."""
    return [(0.0, 0.0)] + [
        (0.6 * radius * math.cos(math.radians(60 * k - 30)), 0.6 * radius * math.sin(math.radians(60 * k - 30)))
        for k in range(6)
    ]


def build() -> None:
    bounds = load_interim("ons_boundaries")
    ne = load_interim("natural_earth")
    dem = load_interim("dem")
    lc = load_interim("landcover")

    regions = bounds["regions"]  # ITL1, sorted by code (TLC North East … TLN Northern Ireland)
    region_index = {r["code"]: i for i, r in enumerate(regions)}
    lads = bounds["lads"]  # sorted by code
    lad_region = [region_index[l["itl1"]] for l in lads]

    # Projection: UK Albers, fitted to the districts with a margin.
    probe = MapProjection(0, 0, 0, UK_ALBERS)
    xs, ys = [], []
    for l in lads:
        for ring in l["rings"]:
            for lon, lat in ring:
                x, y = probe._albers(lon, lat)
                xs.append(x)
                ys.append(y)
    proj = MapProjection(min(xs), max(ys), MARGIN_KM, UK_ALBERS)
    width = max(xs) - min(xs) + 2 * MARGIN_KM
    height = max(ys) - min(ys) + 2 * MARGIN_KM
    grid = HexGrid.covering(width, height, HEX_RADIUS_KM)
    print(f"    grid {grid.cols}×{grid.rows} = {grid.size} hexes of {HEX_RADIUS_KM:g} km; map {width:.0f}×{height:.0f} km")

    def shape(rings):
        return Shape([[proj(lon, lat) for lon, lat in r] for r in rings])

    lad_idx = ShapeIndex([shape(l["rings"]) for l in lads], cell_km=20)
    foreign_idx = ShapeIndex([shape(c["rings"]) for c in ne["countries"]], cell_km=50)
    lake_idx = ShapeIndex([shape(l["rings"]) for l in ne["lakes"]], cell_km=20)

    # --- elevation statistics per hex (land samples and all samples) -----------------------------
    stats_all = [[0, 0.0, 0.0] for _ in range(grid.size)]
    stats_land = [[0, 0.0, 0.0] for _ in range(grid.size)]
    samples_land = [[] for _ in range(grid.size)]  # land altitudes, for the peak height and the valley-floor test
    below_sea = [0] * grid.size  # ETOPO samples below 0 m ...
    below_sum = [0.0] * grid.size  # ... and their altitude sum
    for lat, lon, alt in zip(dem["lat"], dem["lon"], dem["alt"]):
        i = grid.cell_at(*proj(lon, lat))
        if i < 0:
            continue
        if alt < 0:
            below_sea[i] += 1
            below_sum[i] += alt
        for st in (stats_all[i], stats_land[i]) if alt >= LAND_MIN_ALT_M else (stats_all[i],):
            st[0] += 1
            st[1] += alt
            st[2] += alt * alt
        if alt >= LAND_MIN_ALT_M:
            samples_land[i].append(alt)

    def sea_share(i):
        return below_sea[i] / stats_all[i][0] if stats_all[i][0] else 0.0

    def mean_std(st):
        n, s1, s2 = st
        if not n:
            return None, None
        m = s1 / n
        return m, math.sqrt(max(0.0, s2 / n - m * m))

    # --- ownership: majority of 7 sample points --------------------------------------------------
    # Each point is lake, a district (→ its region), foreign land or other water; the majority decides (the
    # centre breaks ties). All seven also give an area-weighted district mix for lenses.
    offsets = sample_offsets(HEX_RADIUS_KM)
    owner = [WATER] * grid.size
    water = [OCEAN] * grid.size
    county_samples: list[list[int]] = [[] for _ in range(grid.size)]
    raw_samples: list[list] = [[] for _ in range(grid.size)]
    for i in range(grid.size):
        cx, cy = grid.center(*grid.col_row(i))
        kinds, lad_hits = [], []
        for dx, dy in offsets:
            x, y = cx + dx, cy + dy
            if lake_idx.locate(x, y) >= 0:
                kinds.append("lake")
                lad_hits.append(-1)
            elif (k := lad_idx.locate(x, y)) >= 0:
                kinds.append(lad_region[k])
                lad_hits.append(k)
            elif foreign_idx.locate(x, y) >= 0:
                kinds.append(FOREIGN)
                lad_hits.append(-1)
            else:
                kinds.append("sea")
                lad_hits.append(-1)
        raw_samples[i] = lad_hits
        land = [k for k in kinds if not isinstance(k, str)]
        m_all, _ = mean_std(stats_all[i])
        tidal = kinds[0] == "sea" and m_all is not None and (m_all <= 0 or sea_share(i) >= TIDAL_SEA_SHARE)
        if len(land) * 2 > len(kinds) and not tidal:
            uk = [k for k in land if k >= 0]
            n_foreign = len(land) - len(uk)
            if len(uk) > n_foreign or (len(uk) == n_foreign and kinds[0] != FOREIGN):
                owner[i] = majority(uk, kinds[0])
            else:
                owner[i] = FOREIGN
            water[i] = LAND
        else:
            wet = [k for k in kinds if isinstance(k, str)]
            above_sea = m_all is not None and m_all > 0
            lakeish = "lake" in wet and (above_sea or majority(wet, kinds[0] if kinds[0] in wet else "lake") == "lake")
            water[i] = LAKE if lakeish else OCEAN

    # Sliver fix: ONS and Natural Earth outlines don't meet exactly (the Irish border, the Channel Islands' and
    # Isle of Man's coasts). A non-lake water hex whose ETOPO mean is above sea level becomes land if at least 4 of
    # its neighbours are land, or if it touches both UK and foreign land. It takes its land neighbours' majority owner.
    slivers = []
    for i in range(grid.size):
        if water[i] != OCEAN:
            continue
        m, _ = mean_std(stats_all[i])
        land_nb = [owner[j] for j in grid.neighbours(i) if water[j] == LAND]
        border = FOREIGN in land_nb and any(o >= 0 for o in land_nb)
        if m is not None and m > 0 and sea_share(i) < TIDAL_SEA_SHARE and (len(land_nb) >= 4 or border):
            slivers.append((i, Counter(land_nb).most_common(1)[0][0]))
    for i, o in slivers:
        owner[i], water[i] = o, LAND
    print(f"    {len(slivers)} sliver water hexes turned into land")

    # Small islands that no sample point hits (the Isles of Scilly): the hex at the district's centre point
    # becomes land of its region, so every district is on the map.
    hit = {k for i, s in enumerate(raw_samples) if owner[i] >= 0 for k in s if k >= 0}
    rescued = []
    for k, l in enumerate(lads):
        if k in hit:
            continue
        i = grid.cell_at(*proj(l["lon"], l["lat"]))
        if i >= 0 and owner[i] < 0:
            owner[i], water[i] = lad_region[k], LAND
            raw_samples[i] = [k] + raw_samples[i][1:]
            rescued.append(l["name"])
    if rescued:
        print(f"    districts placed at their centre point (no sample hit them): {', '.join(rescued)}")

    # --- districts for UK cells --------------------------------------------------------------------
    county = [-1] * grid.size
    for i in range(grid.size):
        if owner[i] >= 0:
            county_samples[i] = list(raw_samples[i])
    # Hexes whose seven points all miss the district polygons (reclaimed slivers) borrow the most common
    # district of their same-region neighbours for the centre sample.
    borrowed = 0
    for i in range(grid.size):
        smp = county_samples[i]
        if smp and max(smp) < 0:
            nb = [k for j in grid.neighbours(i) if owner[j] == owner[i] for k in county_samples[j] if k >= 0]
            if nb:
                smp[0] = Counter(nb).most_common(1)[0][0]
                borrowed += 1
    # The hex's district must lie in its owner region: the centre if it does, else the most common in-region
    # sample, else any sample. county_samples keep every point, so lenses still area-weight across borders.
    off_region = 0
    for i, smp in enumerate(county_samples):
        valid = [k for k in smp if k >= 0]
        if not valid:
            continue
        same = [k for k in valid if lad_region[k] == owner[i]]
        pool = same or valid
        county[i] = smp[0] if smp[0] in pool else Counter(pool).most_common(1)[0][0]
        off_region += not same
    print(f"    {borrowed} UK hexes borrowed a neighbour's district; {off_region} have no district in their own region")

    # --- elevation, water depth classes and relief -------------------------------------------------
    elev = [0] * grid.size
    relief = [FLAT] * grid.size
    elev_max = [0] * grid.size
    valley_floor = 0
    no_elev = 0
    for i in range(grid.size):
        if water[i] == LAND:
            m, sd = mean_std(stats_land[i])
            if m is None:
                m, sd = mean_std(stats_all[i])
                m = None if m is None else max(m, 0.0)
            if m is None:
                no_elev += 1
                continue  # elev 0, flat
            elev[i] = round(m)
            relief[i] = classify_relief(max(m, 0.0), sd)
            if relief[i] in (HILLS, MOUNTAINS) and is_valley_floor(samples_land[i]):
                relief[i] -= 1
                valley_floor += 1
            if samples_land[i]:
                elev_max[i] = max(0, round(max(samples_land[i])))
        else:
            m, _ = mean_std(stats_all[i])
            if m is None:
                no_elev += 1
                elev[i] = -200  # outside the elevation window: assume open shelf sea
            elif water[i] != LAKE and below_sea[i]:
                elev[i] = round(below_sum[i] / below_sea[i])
            else:
                elev[i] = min(round(m), 0)
            if water[i] == OCEAN:
                near_land = any(water[j] == LAND for j in grid.neighbours(i))
                water[i] = COAST if near_land or elev[i] > COAST_DEPTH_M else OCEAN
    uk_relief = Counter(relief[i] for i in range(grid.size) if owner[i] >= 0)
    print(f"    {no_elev} hexes without elevation samples; {valley_floor} valley-floor hexes eased one relief class; "
          f"UK relief {dict(sorted(uk_relief.items()))}")

    # --- land cover from MODIS ---------------------------------------------------------------------
    rows, lon0, lat0, step, ncols = lc["rows"], lc["lon0"], lc["lat0"], lc["step"], lc["cols"]
    nrows = len(rows)
    lattice = hex_lattice(HEX_RADIUS_KM, LANDCOVER_STEP_KM)
    cover = [0] * grid.size
    pct = {k: [0] * grid.size for k in PCT}
    no_cover = 0
    for i in range(grid.size):
        if owner[i] < 0:
            continue
        cx, cy = grid.center(*grid.col_row(i))
        counts: Counter = Counter()
        for ox, oy in lattice:
            lon, lat = proj.inverse(cx + ox, cy + oy)
            c, r = int((lon - lon0) / step), int((lat0 - lat) / step)
            if 0 <= c < ncols and 0 <= r < nrows:
                counts[ord(rows[r][c]) - 48] += 1
        land = sum(n for code, n in counts.items() if code not in NO_LAND)
        cover[i] = dominant_cover(counts, land)
        if not land:
            no_cover += 1
            continue
        for k, weights in PCT.items():
            pct[k][i] = round(100 * weighted(counts, weights) / land)
    uk_cover = Counter(cover[i] for i in range(grid.size) if owner[i] >= 0)
    print(f"    {len(lattice)} land-cover points per hex; {no_cover} UK hexes without land-cover samples; "
          f"cover {dict(sorted(uk_cover.items()))}")

    # --- rivers ----------------------------------------------------------------------------------
    # Lake centerlines are kept only where they cross land hexes (lochs narrower than half a hex, e.g. Loch Ness),
    # so rivers don't stop in the middle of land; over water hexes they go.
    def on_land(pt):
        c = grid.cell_at(*pt)
        return c >= 0 and water[c] == LAND

    by_river: dict[tuple, list] = {}
    for r in ne["rivers"]:
        line = [proj(lon, lat) for lon, lat in r["line"]]
        if (r.get("featurecla") or "").startswith("Lake Centerline"):
            parts = [run for p in clip_polyline(line, width, height) for run in land_runs(p, on_land)]
        else:
            parts = clip_polyline(line, width, height)
        by_river.setdefault((r["name"], r["rank"]), []).extend(parts)
    rivers = []
    for (name, rank), parts in by_river.items():
        for piece in join_lines(parts):
            if sum(math.dist(a, b) for a, b in zip(piece, piece[1:])) < 1.0:
                continue  # a corner clipped down to nothing
            pts = simplify(piece, 1.5)
            if len(pts) >= 2:
                rivers.append({"name": name, "rank": rank, "pts": [round(v, 1) for p in pts for v in p]})

    cover_table = [{"id": 0, "key": "none", "name": "None", "rule": "Water, foreign land, or no MODIS land pixels."}] + [
        {"id": cid, "key": key, "name": name, "color": color, "igbp": codes, "rule": rule}
        for cid, key, name, color, codes, rule in COVER
    ]
    tables = {
        "water": WATER_TABLE,
        "relief": RELIEF_TABLE,
        "cover": cover_table,
        "notes": {"water": WATER_NOTE, "relief": RELIEF_NOTE, "cover": COVER_NOTE},
    }
    states_out = [{"fips": r["code"], "abbr": r["abbr"], "name": r["name"]} for r in regions]
    write_web(
        "world.json",
        {
            "version": 2,
            "grid": grid.to_dict(),
            "width": round(width, 1),
            "height": round(height, 1),
            "margin": MARGIN_KM,
            "projection": proj.to_dict(),
            "owner": owner,
            "county": county,
            "elev": elev,
            "elev_max": elev_max,
            "water": water,
            "relief": relief,
            "cover": cover,
            "pct": pct,
            "tables": tables,
            "states": states_out,
            "counties": [{"geoid": l["code"], "name": l["name"]} for l in lads],
            "rivers": rivers,
        },
    )
    save_interim(
        "_world",
        {
            "grid": grid.to_dict(),
            "projection": proj.to_dict(),
            "owner": owner,
            "county": county,
            "county_samples": county_samples,
            "states": [r["code"] for r in regions],
            "counties": [l["code"] for l in lads],
            "water": water,
            "cover": cover,
            "pct": pct,
        },
    )
