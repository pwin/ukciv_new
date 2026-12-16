"""Travel to Work Areas (2011): the map's cities, with what it takes to give them local-authority figures.

TTWAs are ONS's functional labour markets: areas where most people both live and work. They are built from small
areas (not local authorities), so a district can be split between two or more TTWAs. Every figure the map has by
district (population, census industry, GDP) is shared out to TTWAs in proportion to where the district's people
live, using small-area populations and ONS's small-area → TTWA lookups:

* England and Wales: Census 2021 output areas (TS001 population) with ONS's OA 2021 → TTWA 2011 → LAD 2022
  lookup (2022 districts merged in 2023 are mapped to their new councils);
* Scotland: 2011 data zones, NRS mid-2021 small-area estimates (via Public Health Scotland open data), with the
  data zone → council area lookup and ONS's LSOA/DZ 2011 → TTWA 2011 lookup;
* Northern Ireland: 2011 Small Areas, NISRA mid-2020 small-area estimates, with ONS's SA 2011 → SOA → LGD and
  SOA → TTWA lookups.

GDP is counted where people work, so it is shared out differently: by workplace jobs, from the Business Register
and Employment Survey (BRES, Nomis open access; employment, all industries) by small area:

* England and Wales: 2021 LSOAs, each spread over its output areas (ONS OA → LSOA 2021 lookup) in proportion to
  their residents, which matters only for the few LSOAs that straddle a TTWA boundary;
* Scotland: 2011 data zones, which nest in TTWAs.

BRES does not cover Northern Ireland, so its districts have no `job_shares` and keep the population shares.

Also the TTWA boundaries (super-generalised) and the 2022 built-up areas of Great Britain (OS / ONS), whose
centroids place each city at its main town.
"""

from __future__ import annotations

import csv
import io
import json
import zipfile

from ._ons_geo import fetch_table, query_url, table_rows
from ._resource_util import xlsx_records
from ..core.geo import Shape, geojson_rings
from ..core.source import Source, SourceInfo

TTWA_SERVICE = "TTWA_2011_UK_BSC"
TTWA_FILE = "ttwa_2011_uk_bsc.geojson"
LSOA11_TTWA = "LSOA11_TTWA11_UK_LU_04a063122da94a2c9bc94bcef63866aa"
OA21_TTWA = "Output_Area_2021_to_TTWAs_2011_to_LAD_2022_Lookup_for_England_and_Wales_2022"
LAD22_LAD23 = "LAD22_LAD23_UK_LU_v1"
NI_SA_LOOKUP = "SA11_LSOA11_LAD18_NI_LU_classificationv2_942e0f54c76a4998becb14986dc0b0ca"
BUA_SERVICE = "BUA_2022_GB"

EW_POP_URL = "https://www.nomisweb.co.uk/output/census/2021/census2021-ts001.zip"
EW_POP_FILE = "census2021-ts001.zip"
SC_POP_YEAR = 2021
SC_POP_URL = ("https://www.opendata.nhs.scot/api/3/action/datastore_search?resource_id=c505f490-c201-44bd-abd1-"
              "1bd7a64285ee&filters=%7B%22Year%22%3A2021%2C%22Sex%22%3A%22All%22%7D&fields=DataZone%2CAllAges"
              "&limit=10000")
SC_POP_FILE = "dz2011_population_mid2021.json"
SC_LOOKUP_URL = ("https://www.opendata.nhs.scot/dataset/9f942fdb-e59e-44f5-b534-d6e17229cc7b/resource/"
                 "395476ab-0720-4740-be07-ff4467141352/download/dz2011_codes_and_labels_21042020.csv")
SC_LOOKUP_FILE = "dz2011_codes_and_labels.csv"
NI_POP_YEAR = 2020
NI_POP_URL = "https://www.nisra.gov.uk/system/files/statistics/SAPE20-SA-Totals.xlsx"
NI_POP_FILE = "SAPE20-SA-Totals.xlsx"
OA21_LSOA21 = "OA_LSOA_MSOA_EW_DEC_2021_LU_v3"
BRES_YEAR = 2024
# Nomis BRES open access (NM_189_1): employment (status 4: employees plus working owners), all industries, a count.
BRES_URL = ("https://www.nomisweb.co.uk/api/v01/dataset/NM_189_1.data.csv?geography={geo}&date={year}"
            "&industry=37748736&employment_status=4&measure=1&measures=20100&select=geography_code,obs_value"
            "&recordoffset={offset}")
BRES_PAGE = 25000  # Nomis's row limit per anonymous call
BRES_GEOS = {"lsoa21": "2092957703TYPE151", "dz11": "2092957701TYPE231"}  # E&W 2021 LSOAs; Scottish 2011 data zones


class Ttwa(Source):
    info = SourceInfo(
        id="ttwa",
        title="Travel to Work Areas (2011), small-area lookups, populations and workplace jobs (BRES), and "
        "built-up areas (2022)",
        publisher="Office for National Statistics (Open Geography Portal, Nomis, BRES); National Records of Scotland "
        "and Public Health Scotland; NISRA",
        homepage="https://www.ons.gov.uk/methodology/geography/ukgeographies/labourmarketgeography/travelworkareas",
        license="Open Government Licence v3.0. Contains OS data © Crown copyright and database right; contains "
        "ONS, NRS and NISRA data © Crown copyright; Scottish population and lookup data © Public Health Scotland",
        description="The 228 Travel to Work Areas of 2011 (the UK's nearest equivalent of US metro areas), the "
        "small-area populations and lookups that share each district's figures out to the TTWAs it overlaps "
        "(Census 2021 output areas in England and Wales, mid-2021 data zone estimates in Scotland, mid-2020 Small "
        "Area estimates in Northern Ireland), the workplace jobs that share district GDP out instead (Business Register "
        f"and Employment Survey {BRES_YEAR}, by 2021 LSOA and 2011 data zone; Great Britain only), and the 2022 "
        "built-up areas of Great Britain, which place each city.",
        used_for=["Cities (Travel to Work Areas)", "Sharing district figures out to cities",
                  "Sharing district GDP out by workplace jobs", "City positions"],
    )

    def fetch(self, force=False):
        self.download(query_url(TTWA_SERVICE, fields="TTWA11CD,TTWA11NM,LABX,LABY", geometry=True), TTWA_FILE,
                      force=force)
        fetch_table(self, LSOA11_TTWA, "lsoa11_ttwa11", fields="LSOA11CD,TTWA11CD", order_by="LSOA11CD", page=2000,
                    force=force)
        fetch_table(self, OA21_TTWA, "oa21_ttwa11_lad22", fields="OA21CD,TTWA11CD,LAD22CD", order_by="OA21CD",
                    page=2000, force=force)
        fetch_table(self, LAD22_LAD23, "lad22_lad23", fields="LAD22CD,LAD23CD", order_by="LAD22CD", force=force)
        fetch_table(self, NI_SA_LOOKUP, "ni_sa11_lsoa11_lad18", fields="SA11CD,LSOA11CD,LAD18CD", order_by="SA11CD",
                    page=2000, force=force)
        fetch_table(self, BUA_SERVICE, "bua22_gb", fields="BUA22CD,BUA22NM,LONG,LAT,Shape__Area", order_by="BUA22CD",
                    force=force)
        for url, rel in ((EW_POP_URL, EW_POP_FILE), (NI_POP_URL, NI_POP_FILE)):
            path = self.download(url, rel, force=force, expect_binary=True)
            if path.read_bytes()[:2] != b"PK":
                self.discard(rel)
                raise RuntimeError(f"{rel}: not a zip/xlsx file (the server may have sent an error page)")
        self.download(SC_POP_URL, SC_POP_FILE, force=force)
        self.download(SC_LOOKUP_URL, SC_LOOKUP_FILE, force=force)
        fetch_table(self, OA21_LSOA21, "oa21_lsoa21", fields="OA21CD,LSOA21CD", order_by="OA21CD", page=2000,
                    force=force)
        for key in BRES_GEOS:
            self._fetch_bres(key, force)

    def _fetch_bres(self, key: str, force: bool) -> list[str]:
        """One BRES geography in pages of BRES_PAGE rows; returns the cached files' rel paths (in order)."""
        rels, offset = [], 0
        while True:
            rel = f"bres{BRES_YEAR}_{key}_{offset:06d}.csv"
            url = BRES_URL.format(geo=BRES_GEOS[key], year=BRES_YEAR, offset=offset)
            path = self.download(url, rel, force=force)
            text = path.read_text(encoding="utf-8-sig")
            if not text.startswith('"GEOGRAPHY_CODE","OBS_VALUE"'):
                self.discard(rel)
                raise RuntimeError(f"{rel}: not a BRES CSV (the server may have sent an error page)")
            rels.append(rel)
            if len(text.strip().splitlines()) - 1 < BRES_PAGE:
                return rels
            offset += BRES_PAGE

    def _bres(self, key: str) -> tuple[dict[str, int], list[str]]:
        rels = sorted(p.name for p in self.raw_dir.glob(f"bres{BRES_YEAR}_{key}_*.csv"))
        jobs: dict[str, int] = {}
        for rel in rels:
            with open(self.raw_dir / rel, encoding="utf-8-sig", newline="") as f:
                for r in csv.DictReader(f):
                    if r["OBS_VALUE"] not in ("", None):
                        jobs[r["GEOGRAPHY_CODE"]] = int(float(r["OBS_VALUE"]))
        if not jobs:
            raise RuntimeError(f"BRES {key}: no rows (run fetch)")
        return jobs, rels

    def _table(self, prefix: str) -> tuple[list[dict], list[str]]:
        rels = sorted(p.name for p in self.raw_dir.glob(f"{prefix}_*.json"))
        return table_rows(self.raw_dir, rels), rels

    def process(self):
        ttwas = []
        for f in json.loads((self.raw_dir / TTWA_FILE).read_text())["features"]:
            p = f["properties"]
            ttwas.append({"code": p["TTWA11CD"], "name": p["TTWA11NM"], "rings": geojson_rings(f["geometry"])})
        ttwas.sort(key=lambda t: t["code"])
        known = {t["code"] for t in ttwas}

        lsoa11, f1 = self._table("lsoa11_ttwa11")
        oa21, f2 = self._table("oa21_ttwa11_lad22")
        lad23_rows, f3 = self._table("lad22_lad23")
        ni_sa, f4 = self._table("ni_sa11_lsoa11_lad18")
        bua_rows, f5 = self._table("bua22_gb")
        ttwa_of_lsoa11 = {r["LSOA11CD"]: r["TTWA11CD"] for r in lsoa11}
        lad23 = {r["LAD22CD"]: r["LAD23CD"] for r in lad23_rows}

        # (district, TTWA) → small-area population (parts) and workplace jobs (job_parts).
        parts: dict[tuple[str, str], float] = {}
        job_parts: dict[tuple[str, str], float] = {}
        unmatched: dict[str, int] = {}

        def add(lad, ttwa, pop, nation, into=parts):
            if not lad or ttwa not in known:
                unmatched[nation] = unmatched.get(nation, 0) + 1
                return
            into[(lad, ttwa)] = into.get((lad, ttwa), 0) + pop

        # England and Wales: Census 2021 output areas.
        with zipfile.ZipFile(self.raw_dir / EW_POP_FILE) as z, z.open("census2021-ts001-oa.csv") as f:
            reader = csv.reader(io.TextIOWrapper(f, encoding="utf-8-sig"))
            next(reader)
            oa_pop = {row[2]: int(row[3]) for row in reader}
        for r in oa21:
            add(lad23.get(r["LAD22CD"], r["LAD22CD"]), r["TTWA11CD"], oa_pop.get(r["OA21CD"], 0), "E&W")

        # England and Wales jobs: each 2021 LSOA's BRES employment, spread over its output areas by residents.
        oa_lsoa_rows, f6 = self._table("oa21_lsoa21")
        lsoa_of_oa = {r["OA21CD"]: r["LSOA21CD"] for r in oa_lsoa_rows}
        lsoa_oas: dict[str, list] = {}
        for r in oa21:
            lsoa = lsoa_of_oa.get(r["OA21CD"])
            if lsoa:
                lsoa_oas.setdefault(lsoa, []).append(
                    (lad23.get(r["LAD22CD"], r["LAD22CD"]), r["TTWA11CD"], oa_pop.get(r["OA21CD"], 0)))
        ew_jobs, b1 = self._bres("lsoa21")
        straddling = 0
        for lsoa, n in ew_jobs.items():
            oas = lsoa_oas.get(lsoa)
            if not oas:
                unmatched["E&W jobs"] = unmatched.get("E&W jobs", 0) + 1
                continue
            straddling += len({(lad, t) for lad, t, _ in oas}) > 1
            residents = sum(p for *_, p in oas)
            for lad, t, p in oas:
                add(lad, t, n * (p / residents if residents else 1 / len(oas)), "E&W jobs", job_parts)
        # Scotland: 2011 data zones, mid-2021 estimates.
        with open(self.raw_dir / SC_LOOKUP_FILE, encoding="utf-8-sig", newline="") as f:
            ca_of_dz = {r["DataZone"]: r["CA"] for r in csv.DictReader(f)}
        sc = json.loads((self.raw_dir / SC_POP_FILE).read_text())["result"]["records"]
        for r in sc:
            dz = r["DataZone"]
            if dz.startswith("S01"):
                add(ca_of_dz.get(dz), ttwa_of_lsoa11.get(dz), float(r["AllAges"] or 0), "Scotland")
        sc_jobs, b2 = self._bres("dz11")
        for dz, n in sc_jobs.items():
            add(ca_of_dz.get(dz), ttwa_of_lsoa11.get(dz), n, "Scotland jobs", job_parts)
        # Northern Ireland: 2011 Small Areas, mid-2020 estimates.
        ni_pop = {}
        for r in xlsx_records(self.raw_dir / NI_POP_FILE, "Area_Code", "Tabular"):
            if r.get("Area_Code", "").startswith("N00"):
                ni_pop[r["Area_Code"]] = float(r.get(str(NI_POP_YEAR)) or 0)
        for r in ni_sa:
            add(r["LAD18CD"], ttwa_of_lsoa11.get(r["LSOA11CD"]), ni_pop.get(r["SA11CD"], 0), "NI")

        shares, job_shares = to_shares(parts), to_shares(job_parts)
        missing = sorted(set(shares) - set(job_shares) - {lad for lad in shares if lad.startswith("N")})
        if missing:
            raise RuntimeError(f"BRES: no workplace jobs for GB districts {missing}")

        # Built-up areas: assign each centroid to the TTWA that contains it.
        shapes = [Shape(t["rings"]) for t in ttwas]
        buas: dict[str, list] = {}
        for r in bua_rows:
            lon, lat = r["LONG"], r["LAT"]
            for t, s in zip(ttwas, shapes):
                if s.contains(lon, lat):
                    buas.setdefault(t["code"], []).append(
                        {"code": r["BUA22CD"], "name": r["BUA22NM"].strip(), "lon": round(lon, 5), "lat": round(lat, 5),
                         "area_km2": round(r["Shape__Area"] / 1e6, 2)})
                    break
        for v in buas.values():
            v.sort(key=lambda b: -b["area_km2"])

        print(f"    {len(ttwas)} TTWAs; {len(shares)} districts split into {len(parts)} district × TTWA parts "
              f"({sum(1 for s in shares.values() if len(s) > 1)} districts in more than one TTWA); "
              f"{sum(len(v) for v in buas.values()):,} of {len(bua_rows):,} built-up areas placed in a TTWA"
              + f"; BRES {BRES_YEAR}: {sum(ew_jobs.values()) + sum(sc_jobs.values()):,} jobs in {len(job_shares)} "
              f"districts ({sum(1 for s in job_shares.values() if len(s) > 1)} split; {straddling} LSOAs straddle a "
              f"TTWA boundary)"
              + (f"; small areas without a district or TTWA: {unmatched}" if unmatched else ""))
        return {
            "vintage": "TTWA 2011; small-area populations: Census 2021 (E&W), mid-2021 (Scotland), mid-2020 (NI); "
                       f"workplace jobs: BRES {BRES_YEAR} (GB); BUA 2022 (GB)",
            "_files": [TTWA_FILE, EW_POP_FILE, SC_POP_FILE, SC_LOOKUP_FILE, NI_POP_FILE, *f1, *f2, *f3, *f4, *f5, *f6,
                       *b1, *b2],
            "ttwas": ttwas,
            "shares": shares,
            "job_year": BRES_YEAR,
            "job_shares": job_shares,
            "buas": buas,
        }


def to_shares(parts: dict[tuple[str, str], float]) -> dict[str, dict[str, float]]:
    """(district, TTWA) → amount, as district → {TTWA: share of the district}, rounded to 6 places; zero parts dropped."""
    total: dict[str, float] = {}
    for (lad, _), v in parts.items():
        total[lad] = total.get(lad, 0) + v
    shares: dict[str, dict[str, float]] = {}
    for (lad, ttwa), v in sorted(parts.items()):
        if v > 0 and total[lad] > 0:
            shares.setdefault(lad, {})[ttwa] = round(v / total[lad], 6)
    return shares
