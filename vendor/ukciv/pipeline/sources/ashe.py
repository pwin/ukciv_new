"""Pay: ONS Annual Survey of Hours and Earnings (ASHE), resident analysis, via Nomis.

Median gross annual pay of full-time employees, by where they live, for every local authority, region and nation
of the UK. ASHE is a 1% sample of PAYE jobs, so small authorities' medians are imprecise and a few are suppressed
(null). It covers employees only: the self-employed are not in it. The latest year is provisional.
"""

from __future__ import annotations

from ._area_codes import lad_code
from ._nomis import COUNTRY, LAD, REGION, fetch_csv, nomis_url, number, read_csv
from ..core.source import Source, SourceInfo

YEAR = 2026
FILE = f"ashe_resident_ft_median_annual_{YEAR}.csv"
SELECT = "geography_code,geography_name,obs_value,obs_status"
HEADER = '"GEOGRAPHY_CODE","GEOGRAPHY_NAME","OBS_VALUE","OBS_STATUS"'
# sex 8 = full-time workers; item 2 = median; pay 7 = annual pay, gross.
URL = nomis_url("NM_30_1", SELECT, geography=f"{LAD},{REGION},{COUNTRY}", date=YEAR, sex=8, item=2, pay=7,
                measures=20100)


class Ashe(Source):
    info = SourceInfo(
        id="ashe",
        title=f"Annual Survey of Hours and Earnings, resident analysis, {YEAR} (provisional)",
        publisher="Office for National Statistics (via Nomis)",
        homepage="https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours",
        license="Open Government Licence v3.0. Source: Office for National Statistics licensed under the Open "
        "Government Licence v3.0",
        description=f"Median gross annual pay of full-time employees, by where they live, {YEAR} (provisional): "
        "every local authority, region and nation. A 1% sample of jobs, so small areas are imprecise; employees "
        "only, not the self-employed.",
        used_for=["Median pay (city and region panels)"],
    )

    def fetch(self, force=False):
        fetch_csv(self, URL, FILE, HEADER, force=force)

    def process(self):
        areas = {}
        for r in read_csv(self.raw_dir / FILE):
            v = number(r["OBS_VALUE"])
            areas[lad_code(r["GEOGRAPHY_CODE"])] = {"name": r["GEOGRAPHY_NAME"], "pay": round(v) if v else None,
                                                    "status": r["OBS_STATUS"]}
        suppressed = sorted(c for c, a in areas.items() if a["pay"] is None)
        print(f"    {len(areas)} areas; UK median £{areas['K02000001']['pay']:,}; no figure for {suppressed}")
        return {"vintage": f"ASHE {YEAR} (provisional), resident analysis", "_files": [FILE], "year": YEAR,
                "areas": areas}
