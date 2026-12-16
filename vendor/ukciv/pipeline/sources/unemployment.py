"""Unemployment: ONS model-based estimates for Great Britain's local authorities, and the Annual Population Survey
(APS) for Northern Ireland's councils and for the regions and nations, via Nomis. Both cover July 2025 – June 2026.

The APS is a household survey: in a small authority too few people are unemployed to publish a reliable rate, and
ONS suppresses many. Its model-based estimates (GB only) combine the APS with claimant counts so every GB authority
has a figure. Areas built from several authorities need counts (Σ unemployed ÷ Σ active), but the model-based count
is rounded to the nearest 100, which in a small authority is a large error (Orkney: 100). So `active` is the APS
economically active population (rounded to 100 on thousands, about 1%), and `unemployed` = the model-based rate ×
active; only where the APS has no denominator is active the model-based count ÷ rate. Northern Ireland has no model-based series:
its councils use the APS numerator and denominator, null where suppressed. Rates are of people aged 16 and over.
"""

from __future__ import annotations

from ._area_codes import lad_code
from ._nomis import COUNTRY, LAD, REGION, fetch_csv, nomis_url, number, read_csv
from ..core.source import Source, SourceInfo

PERIOD = "2026-06"
PERIOD_NAME = "July 2025 to June 2026"
MB_FILE = f"model_based_unemployment_{PERIOD}.csv"
APS_FILE = f"aps_unemployment_16plus_{PERIOD}.csv"
SELECT_MB = "geography_code,geography_name,item_name,obs_value"
SELECT_APS = "geography_code,geography_name,measures_name,obs_value,obs_status"
MB_URL = nomis_url("NM_127_1", SELECT_MB, geography=LAD.replace("2092957697", "2092957698"), date=PERIOD,
                   measures=20100)
# variable 83 = unemployment rate, aged 16+; measures: rate, numerator, denominator.
APS_URL = nomis_url("NM_17_5", SELECT_APS, geography=f"{LAD},{REGION},{COUNTRY}", date=PERIOD, variable=83,
                    measures="20599,21001,21002")


class Unemployment(Source):
    info = SourceInfo(
        id="unemployment",
        title=f"Unemployment: model-based estimates (GB) and the Annual Population Survey, {PERIOD_NAME}",
        publisher="Office for National Statistics (via Nomis)",
        homepage="https://www.nomisweb.co.uk/articles/ref/modelbasedunemployment.pdf",
        license="Open Government Licence v3.0. Source: Office for National Statistics licensed under the Open "
        "Government Licence v3.0",
        description=f"Unemployment rate of residents aged 16+, {PERIOD_NAME}. Great Britain's local authorities "
        "use ONS's model-based estimates (the survey combined with claimant counts, so every authority has one); "
        "Northern Ireland's councils, the regions and the nations use the Annual Population Survey directly.",
        used_for=["Unemployment (top bar, city and region panels)"],
    )

    def fetch(self, force=False):
        fetch_csv(self, MB_URL, MB_FILE, '"GEOGRAPHY_CODE","GEOGRAPHY_NAME","ITEM_NAME","OBS_VALUE"', force=force)
        fetch_csv(self, APS_URL, APS_FILE, '"GEOGRAPHY_CODE","GEOGRAPHY_NAME","MEASURES_NAME","OBS_VALUE"',
                  force=force)

    def process(self):
        model: dict[str, dict] = {}
        for r in read_csv(self.raw_dir / MB_FILE):
            a = model.setdefault(lad_code(r["GEOGRAPHY_CODE"]), {"name": r["GEOGRAPHY_NAME"]})
            v = number(r["OBS_VALUE"])
            if r["ITEM_NAME"].startswith("Unemployment count"):
                a["unemployed"] = v
            elif r["ITEM_NAME"].startswith("Unemployment rate"):
                a["rate"] = v / 100 if v is not None else None
        aps: dict[str, dict] = {}
        for r in read_csv(self.raw_dir / APS_FILE):
            a = aps.setdefault(lad_code(r["GEOGRAPHY_CODE"]), {"name": r["GEOGRAPHY_NAME"]})
            v = number(r["OBS_VALUE"])
            key = {"Variable": "rate", "Numerator": "unemployed", "Denominator": "active"}[r["MEASURES_NAME"]]
            a[key] = v / 100 if key == "rate" and v is not None else v

        areas = {}
        for code, a in model.items():
            u, rate = a.get("unemployed"), a.get("rate")
            active = (aps.get(code) or {}).get("active") or (u / rate if u is not None and rate else None)
            areas[code] = {"name": a["name"], "rate": rate, "unemployed": rate * active if rate is not None and active
                           else None, "active": active, "method": "model"}
        for code, a in aps.items():
            if code in areas or code.startswith("E06") or code.startswith(("E07", "E08", "E09", "W06", "S12")):
                continue  # GB authorities use the model-based figure
            ok = a.get("rate") is not None and a.get("unemployed") is not None and a.get("active")
            areas[code] = {"name": a["name"], "rate": a.get("rate") if ok else None,
                           "unemployed": a.get("unemployed") if ok else None,
                           "active": a.get("active") if ok else None, "method": "aps"}
        missing = sorted(c for c, a in areas.items() if a["rate"] is None)
        print(f"    {len(areas)} areas ({sum(a['method'] == 'model' for a in areas.values())} model-based); "
              f"UK {areas['K02000001']['rate']:.1%}; no figure for {missing}")
        return {"vintage": f"ONS model-based unemployment (GB) and APS, {PERIOD_NAME}", "_files": [MB_FILE, APS_FILE],
                "period": PERIOD_NAME, "areas": areas}
