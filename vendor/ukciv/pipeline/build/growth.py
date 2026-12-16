"""Population growth from the ONS mid-year estimates (MYE), one consistent series.

Helper module (no build()): used by states.py and cities.py.

growth = population(end) / population(BASELINE_YEAR) - 1, over growth_years = [BASELINE_YEAR, end], where `end` is
the MYE year the map shows (nation.json "year"). Both numbers come from the same MYE release, which estimates every
year on today's local authority boundaries, so an area is compared like for like.

Growth is null (never a guess) when a population is missing or |growth| > MAX_GROWTH (a sanity cap; no UK local
authority gains or loses a quarter of its people in four years).
"""

from __future__ import annotations

MAX_GROWTH = 0.25
BASELINE_YEAR = 2021  # mid-2021: the census year in England, Wales and Northern Ireland


def rate(latest: float | None, earlier: float | None) -> float | None:
    """latest / earlier - 1, rounded; None if either is missing or |rate| > MAX_GROWTH."""
    if not latest or not earlier:
        return None
    g = latest / earlier - 1
    return round(g, 4) if abs(g) <= MAX_GROWTH else None


class Growth:
    """Growth rates from the processed ons_mye interim."""

    def __init__(self, mye: dict | None):
        self.mye = mye
        years = mye["years"] if mye else []
        end = mye["year"] if mye else None
        ok = mye is not None and BASELINE_YEAR in years and end in years and end > BASELINE_YEAR
        self.years = [BASELINE_YEAR, end] if ok else None

    def pop(self, code: str, year: int) -> int | None:
        rec = self.mye["areas"].get(code) if self.mye else None
        return rec["pop"].get(str(year)) if rec else None

    def area(self, code: str) -> float | None:
        """Growth of one published area (UK, nation, region or local authority) by its GSS code."""
        if not self.years:
            return None
        return rate(self.pop(code, self.years[1]), self.pop(code, self.years[0]))

    def weighted(self, shares: dict[str, float]) -> float | None:
        """Growth of an area made of local-authority parts {GSS code: share of its population}."""
        if not self.years:
            return None
        start = end = 0.0
        for code, w in shares.items():
            a, b = self.pop(code, self.years[0]), self.pop(code, self.years[1])
            if a is None or b is None:
                return None
            start += a * w
            end += b * w
        return rate(end, start)
