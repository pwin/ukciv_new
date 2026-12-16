"""The housing and labour panel: median pay, house prices, rents and unemployment (UK helper, no build()).

Regions and the nation use each publisher's own figure for the area. A city (travel to work area) has none, so its
figures are built from its member districts, each counted by the share of it inside the city:

* median pay (ASHE): the mean of the districts' medians, weighted by employed residents. A mean of medians is not
  the median of the combined area, but it is the closest the published tables allow;
* house price (UK HPI) and rent (PIPR): means of the districts' averages, weighted by residents;
* unemployment: Σ unemployed ÷ Σ economically active, from the districts' counts;
* rent burden: rent × 12 ÷ median pay (a full-time employee's pay, not household income).

A city figure is null when its districts with a figure hold less than MIN_COVER of its weight, so a gap in the
data (Northern Ireland's councils have no ASHE pay, APS unemployment or PIPR rent) never becomes a figure for a few
districts presented as the whole.
"""

from __future__ import annotations

from ..core.store import load_interim, load_interim_payload
from ..sources.ons_boundaries import GSS_ITL1

REQUIRES = ["ashe", "uk_hpi", "pipr", "unemployment"]
MIN_COVER = 0.9
ITL1_GSS = {itl: gss for gss, itl in GSS_ITL1.items()}


class Housing:
    def __init__(self):
        self.pay = {c: a["pay"] for c, a in load_interim("ashe")["areas"].items()}
        self.price = {c: a["price"] for c, a in load_interim("uk_hpi")["areas"].items()}
        self.rent = {c: a["rent"] for c, a in load_interim("pipr")["areas"].items()}
        self.unemp = load_interim("unemployment")["areas"]
        self.vintages = {s: load_interim_payload(s)["vintage"] for s in REQUIRES}

    def area(self, code: str) -> dict:
        """Published figures for a region or nation (GSS code, or an ITL1 code)."""
        gss = ITL1_GSS.get(code, code)
        u = self.unemp.get(gss) or {}
        return self._fields(self.pay.get(gss), self.price.get(gss), self.rent.get(gss), u.get("rate"))

    def districts(self, shares: dict[str, float], population: dict[str, float], employed: dict[str, float]) -> dict:
        """A city's figures from its districts. shares: district → share of it inside the city; population and
        employed: district totals (residents, census employed residents)."""
        residents = {d: (population.get(d) or 0) * s for d, s in shares.items()}
        workers = {d: (employed.get(d) or 0) * s for d, s in shares.items()}

        def covered(have: set, weights: dict) -> bool:
            total = sum(weights.values())
            return bool(total) and sum(weights[d] for d in have) / total >= MIN_COVER

        def mean(values: dict, weights: dict):
            have = {d for d, w in weights.items() if values.get(d) is not None and w > 0}
            if not covered(have, weights):
                return None
            return sum(values[d] * weights[d] for d in have) / sum(weights[d] for d in have)

        u_have = {d for d in shares if (self.unemp.get(d) or {}).get("unemployed") is not None
                  and self.unemp[d].get("active")}
        rate = None
        if covered(u_have, residents):
            den = sum(self.unemp[d]["active"] * shares[d] for d in u_have)
            rate = sum(self.unemp[d]["unemployed"] * shares[d] for d in u_have) / den if den else None
        return self._fields(mean(self.pay, workers), mean(self.price, residents), mean(self.rent, residents), rate)

    @staticmethod
    def _fields(pay, price, rent, rate) -> dict:
        return {
            "median_income": round(pay) if pay is not None else None,
            "home_value": round(price) if price is not None else None,
            "median_rent": round(rent) if rent is not None else None,
            "unemployment": round(rate, 4) if rate is not None else None,
            "rent_burden": round(rent * 12 / pay, 3) if rent is not None and pay else None,
        }
