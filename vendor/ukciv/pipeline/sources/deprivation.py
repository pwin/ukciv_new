"""Deprivation: the share of each local authority's small areas in its own nation's most deprived 10%.

Each UK nation ranks its own small areas on its own index of multiple deprivation, so the four are not comparable
with each other; within a nation, the share in the most deprived tenth is the standard local summary.

* England: English Indices of Deprivation 2025 (MHCLG), File 1: IMD decile of each of 33,755 LSOAs (2021), with
  its local authority (2024 codes). Most deprived 10% = decile 1.
* Wales: Welsh Index of Multiple Deprivation 2025, the LSOA lookup: WIMD decile of each of 1,917 LSOAs with its
  local authority code. Decile 1 = ranks 1–191.
* Scotland: SIMD 2020v2 (SIMD 2026 is due in January 2027), the data zone lookup (2025 update): decile of each of
  6,976 data zones (2011) with its council area code.
* Northern Ireland: NIMDM 2017 (NISRA), via OpenDataNI: the rank of each of 890 Super Output Areas (2001) with its
  2014 district. NISRA publishes no decile, so the most deprived 10% is rank ≤ 89. SOAs predate the 2014 districts
  and are assigned to them by best fit.
"""

from __future__ import annotations

import csv

from ._area_codes import lad_code
from ._resource_util import ods_records, xlsx_records
from ..core.source import Source, SourceInfo

ENG_URL = ("https://assets.publishing.service.gov.uk/media/691dece32c6b98ecdbc500d5/"
           "File_1_IoD2025_Index_of_Multiple_Deprivation.xlsx")
ENG_FILE = "iod2025_file1_imd.xlsx"
WAL_URL = ("https://www.gov.wales/sites/default/files/statistics-and-research/2026-09/notes-on-lower-layer-super-"
           "output-area-lsoa-lookup-spreadsheet-for-the-welsh-index-of-multiple-deprivation-wimd-2025.ods")
WAL_FILE = "wimd2025_lsoa_lookup.ods"
SCO_URL = ("https://www.gov.scot/binaries/content/documents/govscot/publications/statistics/2020/01/scottish-index-"
           "of-multiple-deprivation-2020-data-zone-look-up-file/documents/scottish-index-of-multiple-deprivation-"
           "data-zone-look-up/scottish-index-of-multiple-deprivation-data-zone-look-up/govscot%3Adocument/"
           "SIMD%2B2020v2%2B-%2Bdatazone%2Blookup%2B-%2Bupdated%2B2025.xlsx")
SCO_FILE = "simd2020v2_datazone_lookup_2025.xlsx"
NI_URL = ("https://admin.opendatani.gov.uk/dataset/e202fde9-7f0b-4d88-8711-e18a8817cff8/resource/"
          "60f31f62-53e7-424c-8fb5-d3b1c66ea277/download/nimdm2017-soa.csv")
NI_FILE = "nimdm2017_soa.csv"
NI_TOP = 89  # 10% of 890 SOAs
INDICES = "IoD 2025 in England, WIMD 2025 in Wales, SIMD 2020v2 in Scotland, NIMDM 2017 in Northern Ireland"
EXPECT = {"E": 33755, "W": 1917, "S": 6976, "N": 890}


class Deprivation(Source):
    info = SourceInfo(
        id="deprivation",
        title="Indices of multiple deprivation: England 2025, Wales 2025, Scotland 2020v2, Northern Ireland 2017",
        publisher="MHCLG; Welsh Government; Scottish Government; NISRA (via OpenDataNI)",
        homepage="https://www.gov.uk/government/statistics/english-indices-of-deprivation-2025",
        license="Open Government Licence v3.0. Contains public sector information licensed under the Open "
        "Government Licence v3.0 (MHCLG, Welsh Government, Scottish Government, NISRA)",
        description="Each nation's index of multiple deprivation ranks its own small areas (England's and Wales's "
        "LSOAs, Scotland's data zones, Northern Ireland's Super Output Areas). For each local authority: the share "
        "of its small areas in its nation's most deprived 10%. The four indices measure different things over "
        "different years, so compare places within a nation, not across nations.",
        used_for=["Deprivation lens", "Local authority table", "Prosperity advisor"],
    )

    FILES = [(ENG_URL, ENG_FILE), (WAL_URL, WAL_FILE), (SCO_URL, SCO_FILE), (NI_URL, NI_FILE)]

    def fetch(self, force=False):
        for url, rel in self.FILES:
            self.download(url, rel, force=force, expect_binary=not rel.endswith(".csv"))

    def process(self):
        counts: dict[str, list[int]] = {}  # code → [small areas, in the most deprived 10%]
        seen = dict.fromkeys(EXPECT, 0)

        def add(code: str, most_deprived: bool):
            c = counts.setdefault(lad_code(code.strip()), [0, 0])
            c[0] += 1
            c[1] += most_deprived
            seen[code.strip()[0]] += 1

        dec = "Index of Multiple Deprivation (IMD) Decile"
        for r in xlsx_records(self.raw_dir / ENG_FILE, "LSOA code (2021)", "IMD25"):
            col = next(k for k in r if k.startswith(dec))
            if r["LSOA code (2021)"]:
                add(r["Local Authority District code (2024)"], int(float(r[col])) == 1)
        for r in ods_records(self.raw_dir / WAL_FILE, "Local Authority (LA) code", "Geography_lookup"):
            if r.get("Local Authority (LA) code"):
                add(r["Local Authority (LA) code"], int(float(r["WIMD 2025 decile"])) == 1)
        for r in xlsx_records(self.raw_dir / SCO_FILE, "SIMD2020v2_Decile", "SIMD 2020v2 DZ lookup data"):
            if r.get("DZ"):
                add(r["LAcode"], int(float(r["SIMD2020v2_Decile"])) == 1)
        with open(self.raw_dir / NI_FILE, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                add(r["LGD2014code"], int(float(r["MDM_rank"])) <= NI_TOP)

        if seen != EXPECT:
            raise RuntimeError(f"deprivation: small areas by nation {seen}, expected {EXPECT}")
        tops = {n: sum(c[1] for code, c in counts.items() if code[0] == n) for n in EXPECT}
        areas = {code: {"share": round(k / n, 4), "areas": n, "most_deprived": k} for code, (n, k) in counts.items()}
        print(f"    {len(areas)} local authorities; small areas {seen}; in the most deprived 10%: {tops}")
        return {"vintage": INDICES, "_files": [rel for _, rel in self.FILES], "indices": INDICES, "areas": areas}
