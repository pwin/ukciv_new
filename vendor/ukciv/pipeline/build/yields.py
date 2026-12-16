"""The game-concept → real-data mapping, in one place (UK).

Each yield is defined once here and exported to the browser (nation.json "yields"), so the UI and the Almanac
always describe exactly what was computed. Gold is GDP (ONS regional accounts, current market prices); the other
yields count residents in employment by the industry they work in, where they live (Census 2021 for England,
Wales and Northern Ireland; Scotland's Census 2022).

Helper module (no build()): used by states.py and cities.py.

Industry keys reuse the US map's keys where the meaning matches, so the browser's icons and colours carry over.
UK industries are SIC 2007 sections; the US-only keys "wholesale" (part of section G here, under "retail") and
"management" (part of section M, "professional") have no UK counterpart.
"""

from __future__ import annotations

import math

# key → (SIC 2007 sections, label). Every section A-U is in exactly one key.
INDUSTRIES = {
    "agriculture": ("A", "Agriculture, forestry & fishing"),
    "mining": ("B", "Mining & quarrying, incl. oil & gas"),
    "manufacturing": ("C", "Manufacturing"),
    "utilities": ("DE", "Energy & water supply, sewerage & waste"),
    "construction": ("F", "Construction"),
    "retail": ("G", "Wholesale & retail trade, motor repair"),
    "transportation": ("H", "Transport & storage"),
    "accommodation": ("I", "Accommodation & food services"),
    "information": ("J", "Information & communication"),
    "finance": ("K", "Finance & insurance"),
    "real_estate": ("L", "Real estate"),
    "professional": ("M", "Professional, scientific & technical"),
    "admin": ("N", "Administrative & support services"),
    "public_admin": ("O", "Public administration & defence"),
    "education": ("P", "Education"),
    "health": ("Q", "Health & social work"),
    "arts": ("R", "Arts, entertainment & recreation"),
    "other": ("STU", "Other services, households as employers & extraterritorial bodies"),
}
INDUSTRY_LABELS = {k: label for k, (_, label) in INDUSTRIES.items()}

CENSUS = "Census 2021 for England, Wales and Northern Ireland; Scotland's Census 2022"
YIELDS = [
    {
        "key": "food",
        "icon": "y-food",
        "emoji": "🌾",
        "label": "Food",
        "color": "#7fbf3f",
        "unit": "workers",
        "industries": ["agriculture"],
        "description": "Residents in work in agriculture, forestry & fishing (SIC section A), counted where they "
        f"live ({CENSUS}).",
    },
    {
        "key": "production",
        "icon": "y-production",
        "emoji": "⚙️",
        "label": "Production",
        "color": "#d9823b",
        "unit": "workers",
        "industries": ["manufacturing", "construction", "mining"],
        "description": "Residents in work in manufacturing, construction, and mining & quarrying (SIC sections C, "
        f"F and B), counted where they live ({CENSUS}).",
    },
    {
        "key": "gold",
        "icon": "y-gold",
        "emoji": "💰",
        "label": "Gold",
        "color": "#f2c94c",
        "unit": "gbp",
        "industries": [],
        "description": "Gross domestic product per year at current market prices, in pounds, counted where the "
        "work is done (ONS regional GDP, balanced). The UK figure includes Extra-Regio (mostly offshore oil and "
        "gas), which belongs to no region, so the regions add up to a little less than the UK.",
    },
    {
        "key": "science",
        "icon": "y-science",
        "emoji": "🔬",
        "label": "Science",
        "color": "#4fa3e0",
        "unit": "workers",
        "industries": ["professional", "information"],
        "description": "Residents in work in professional, scientific & technical activities and in information & "
        f"communication (SIC sections M and J), counted where they live ({CENSUS}).",
    },
    {
        "key": "culture",
        "icon": "y-culture",
        "emoji": "🎭",
        "label": "Culture",
        "color": "#b07ce0",
        "unit": "workers",
        "industries": ["arts"],
        "description": "Residents in work in arts, entertainment & recreation (SIC section R), counted where they "
        f"live ({CENSUS}).",
    },
]


def industries(rec: dict | None) -> dict[str, int | None]:
    """Workers per industry key from a census record {total, A..U}; all None when there is no record."""
    out = {}
    for key, (sections, _) in INDUSTRIES.items():
        vals = [rec.get(s) for s in sections] if rec else [None]
        out[key] = None if any(v is None for v in vals) else int(round(sum(vals)))
    return out


def economy(population: int | None, census: dict | None, gdp: int | None, gdp_year: int | None) -> dict:
    """Yields + economic profile of one area (same shape as a US city's).

    `census` is a census_industry record {total, A..U} (may be fractional for apportioned areas); `gdp` in £.
    The pay, rent, house-price and unemployment panels come from later sources and are null for now.
    """
    jobs = industries(census)
    yields = {}
    for y in YIELDS:
        if y["key"] == "gold":
            yields["gold"] = gdp
        else:
            vals = [jobs[k] for k in y["industries"]]
            yields[y["key"]] = None if any(v is None for v in vals) else sum(vals)
    return {
        "population": population,
        "yields": yields,
        "jobs": jobs,
        "employed": int(round(census["total"])) if census and census.get("total") is not None else None,
        "median_income": None,
        "median_rent": None,
        "home_value": None,
        "unemployment": None,
        "rent_burden": None,
        "gdp": gdp,
        "gdp_year": gdp_year if gdp is not None else None,
        "gdp_by_industry": None,
        "gdp_undisclosed": None,
        "gdp_estimated": None,
    }


def apportion(total: int, weights: dict[str, float]) -> dict[str, int]:
    """Split an integer total by weights with the largest-remainder rule, so the parts add up exactly."""
    wsum = sum(weights.values())
    if wsum <= 0:
        return dict.fromkeys(weights, 0)
    raw = {k: total * w / wsum for k, w in weights.items()}
    out = {k: math.floor(v) for k, v in raw.items()}
    rest = total - sum(out.values())
    for k in sorted(raw, key=lambda k: (out[k] - raw[k], k))[:rest]:
        out[k] += 1
    return out


class IndustryGdp:
    """GDP by industry for districts, and sums of them for cities and regions.

    The ONS publishes each district's GVA by industry (basic prices) and its GDP (market prices). A district's GDP is
    split across industries in proportion to its GVA, so its industries add up to its GDP exactly. Where the ONS
    withholds a small figure for confidentiality ("[c]"), what the published subtotals (A-E, G-T) leave over is shared
    among the withheld industries inside each subtotal, weighted by the district's census workers in each industry
    times the UK's GVA per worker in it (UK GVA proportions if the census has no record); anything still unplaced
    comes from the district's total the same way. `withheld` names them per district so the areas that hold them can
    be marked as estimates.
    """

    def __init__(self, gdp: dict, census: dict | None = None):
        self.year = str(gdp["year"])
        self.labels = gdp.get("industries") or {}
        self.keys = [k for k in self.labels if k != "extra_regio"]
        lads = gdp["lads"]
        uk = dict.fromkeys(self.keys, 0)
        for rec in lads.values():
            for k, v in (rec.get("gva_by_industry") or {}).items():
                if v is not None:
                    uk[k] += v
        census = census or {}

        def workers(code: str) -> dict[str, float] | None:
            jobs = industries(census.get(code))
            if any(v is None for v in jobs.values()):
                return None
            return {k: (jobs["agriculture"] + jobs["mining"] if k == "agri_mining" else jobs.get(k, 0)) for k in self.keys}

        uk_jobs = dict.fromkeys(self.keys, 0.0)
        for code, rec in lads.items():
            w = workers(code)
            if w:
                for k, v in (rec.get("gva_by_industry") or {}).items():
                    if v is not None:
                        uk_jobs[k] += w[k]
        per_worker = {k: uk[k] / uk_jobs[k] if uk_jobs[k] else 0 for k in self.keys}
        self.by_lad: dict[str, dict[str, int]] = {}
        self.withheld: dict[str, list[str]] = {}
        for code, rec in lads.items():
            ind, total, g = rec.get("gva_by_industry"), rec.get("gva"), rec.get("gdp", {}).get(self.year)
            if not ind or total is None or g is None:
                continue
            gva = {k: ind.get(k) for k in self.keys}
            miss = [k for k, v in gva.items() if v is None]
            if miss:
                w = workers(code)
                weights = {k: w[k] * per_worker[k] for k in self.keys} if w else uk
                groups = [(rec.get("gva_groups", {}).get(g), keys) for g, keys in (gdp.get("industry_groups") or {}).items()]
                groups.append((total, self.keys))
                for sub, keys in groups:
                    hole = [k for k in keys if gva[k] is None]
                    if sub is None or not hole:
                        continue
                    rest = max(0, sub - sum(gva[k] for k in keys if gva[k] is not None))
                    gva.update({k: rest * sh for k, sh in apportion_shares(weights, hole).items()})
                self.withheld[code] = miss
            self.by_lad[code] = apportion(g, gva)

    def ready(self) -> bool:
        return bool(self.by_lad)

    def combine(self, total: int | None, parts: dict[str, float]) -> dict[str, int] | None:
        """Industries of an area made of districts (district code → weight, 1 for whole), scaled to the area's `total`
        so they add up to it exactly. None if the total or any district is missing."""
        if total is None or not parts or any(lad not in self.by_lad for lad in parts):
            return None
        raw = dict.fromkeys(self.keys, 0.0)
        for lad, w in parts.items():
            for k, v in self.by_lad[lad].items():
                raw[k] += v * w
        return apportion(total, raw)

    def withheld_in(self, lads) -> list[str]:
        """Industries with a withheld (estimated) figure in any of these districts."""
        return sorted({k for lad in lads for k in self.withheld.get(lad, [])}, key=self.keys.index)


def apportion_shares(weights: dict[str, float], keys: list[str]) -> dict[str, float]:
    """Shares (summing to 1) of `keys` by `weights`; equal shares if their weights are all zero."""
    sub = {k: max(0.0, weights.get(k, 0)) for k in keys}
    s = sum(sub.values())
    return {k: (v / s if s > 0 else 1 / len(keys)) for k, v in sub.items()}
