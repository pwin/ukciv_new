"""ASHE, resident analysis: median gross annual pay of full-time employees, by area of residence (Nomis NM_30_1).

An adding series as fetched: one release per year, each holding that year only. The site fetches 2026; the
graph back-fills to 2002 with the same request for other years (decision 4). On today's district boundaries
Nomis has district figures from 2008 only, so 2002 to 2007 give regions and countries, and districts as
missing.

The latest year is provisional; ONS revises it a year later, and Nomis serves the revised figures for earlier
years. So 2026 is version "provisional" and earlier years are version "revised".
"""

from __future__ import annotations

import csv
from pathlib import Path

from .. import site
from ..cube import Cube, Measure, year
from . import FileSpec, Mapped, Series, VersionSpec
from .geography import area

FIRST_YEAR = 2002
LATEST_YEAR = 2026
STATUS = {  # Nomis OBS_STATUS (codelist CL_OBS_STATUS) -> ukx status; "A" is a normal value
    "B": "ukx:status-suppressed",   # suppressed as statistically unreliable
    "F": "ukx:status-disclosive",   # sample of 0 to 2, not available
    "Q": "ukx:status-missing",      # missing
}


class Ashe(Series):
    id = "ashe"
    site_source = "ashe"
    title = "Annual Survey of Hours and Earnings, resident analysis: median gross annual pay of full-time employees"
    description = ("Median gross annual pay of full-time employees, by where they live, for every local authority, "
                   "region and nation of the UK. ASHE is a 1% sample of PAYE jobs, so small areas' medians are "
                   "imprecise and some are suppressed; it covers employees only. The latest year is provisional.")
    publisher = "ons"
    landing_page = "https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours"
    attribution = "Source: Office for National Statistics licensed under the Open Government Licence v3.0."
    behaviour = "adding"
    periodicity = "ANNUAL"

    def versions(self) -> list[VersionSpec]:
        nomis = site.module("sources._nomis")
        ashe = site.module("sources.ashe")
        out = []
        for y in range(FIRST_YEAR, LATEST_YEAR + 1):
            # The site's own request (ashe.URL) with the year changed; for 2026 it is identical.
            url = nomis.nomis_url("NM_30_1", ashe.SELECT, geography=f"{nomis.LAD},{nomis.REGION},{nomis.COUNTRY}",
                                  date=y, sex=8, item=2, pay=7, measures=20100)
            out.append(VersionSpec(str(y), "provisional" if y == LATEST_YEAR else "revised",
                                   (FileSpec(f"ashe_resident_ft_median_annual_{y}.csv", url, "text/csv"),),
                                   release_title=f"ASHE {y}"))
        if out[-1].files[0].url != ashe.URL:
            raise RuntimeError("the ASHE request for the latest year no longer matches the site's")
        return out

    def map(self, v: VersionSpec, files: dict[str, Path], known_areas: set[str]) -> Mapped:
        aliases = site.module("sources._area_codes")
        y = int(v.release)
        cube = Cube(self.version_iri(v), self.iri, "pay",
                    "Median gross annual pay of full-time employees, by area of residence",
                    keys=["ukv:area", "ukv:period"], measures=[Measure("ukv:medianGrossAnnualPayFullTime", "cur:GBP")],
                    statuses=sorted(set(STATUS.values())), sources=sorted(files))
        (path,) = files.values()
        seen: dict[str, tuple] = {}
        with open(path, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                code = aliases.lad_code(r["GEOGRAPHY_CODE"])
                value = int(r["OBS_VALUE"]) if r["OBS_VALUE"] else None
                status = STATUS.get(r["OBS_STATUS"]) if r["OBS_STATUS"] != "A" else None
                if r["OBS_STATUS"] not in STATUS and r["OBS_STATUS"] != "A":
                    raise RuntimeError(f"{path.name}: unknown Nomis status {r['OBS_STATUS']!r} for {code}")
                if value is None and status is None:
                    raise RuntimeError(f"{path.name}: {code} has no value and a normal status")
                if code in seen:  # the nations come twice (as regions and as countries)
                    if seen[code] != (value, status):
                        raise RuntimeError(f"{path.name}: {code} appears twice with different values")
                    continue
                seen[code] = (value, status)
        mapped = Mapped(cubes=[cube])
        for code, (value, status) in sorted(seen.items()):
            if code not in known_areas:
                mapped.skipped.add(code)
                continue
            cube.add([code, str(y)], {"ukv:area": area(code), "ukv:period": year(y)},
                     {"ukv:medianGrossAnnualPayFullTime": value}, status)
        return mapped
