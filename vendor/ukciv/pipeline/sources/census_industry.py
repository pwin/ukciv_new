"""Residents in employment by industry (SIC 2007 sections), from the three UK censuses.

* England and Wales, Census 2021, TS060 "Industry (current)" (ONS, via Nomis bulk download): regions, countries and
  local authorities. Sections A-Q are published as such. R, S, T and U are published only as one group, so each is
  the sum of its 2-digit divisions (R = 90-93, S = 94-96, T = 97-98, U = 99). Census 2021 local authorities are on
  2022 boundaries, so the 17 districts merged in April 2023 (Cumberland, Westmorland and Furness, North Yorkshire,
  Somerset) are summed into their new councils using ONS's LAD 2022 → LAD 2023 lookup.
* Scotland, Census 2022, UV605 "Industry" (National Records of Scotland), by 2022 data zone, summed to council
  areas with Public Health Scotland's data zone lookup. NRS writes "-" for zero.
* Northern Ireland, Census 2021, industry (current) by 2-digit division (NISRA flexible table builder), per Local
  Government District, summed into sections.

Every census applies its own disclosure control (small random adjustments), so areas do not always add up exactly
to their totals. The two census years (2021 and 2022) differ, which the Almanac says.
"""

from __future__ import annotations

import csv
import io
import zipfile

from ._ons_geo import fetch_table, table_rows
from ..core.source import Source, SourceInfo

SECTIONS = {
    "A": "Agriculture, forestry and fishing", "B": "Mining and quarrying", "C": "Manufacturing",
    "D": "Electricity, gas, steam and air conditioning supply",
    "E": "Water supply; sewerage, waste management and remediation", "F": "Construction",
    "G": "Wholesale and retail trade; repair of motor vehicles", "H": "Transport and storage",
    "I": "Accommodation and food service activities", "J": "Information and communication",
    "K": "Financial and insurance activities", "L": "Real estate activities",
    "M": "Professional, scientific and technical activities", "N": "Administrative and support service activities",
    "O": "Public administration and defence; compulsory social security", "P": "Education",
    "Q": "Human health and social work activities", "R": "Arts, entertainment and recreation",
    "S": "Other service activities", "T": "Activities of households as employers",
    "U": "Activities of extraterritorial organisations and bodies",
}
# SIC 2007 division ranges of each section (first, last).
DIVISIONS = {
    "A": (1, 3), "B": (5, 9), "C": (10, 33), "D": (35, 35), "E": (36, 39), "F": (41, 43), "G": (45, 47),
    "H": (49, 53), "I": (55, 56), "J": (58, 63), "K": (64, 66), "L": (68, 68), "M": (69, 75), "N": (77, 82),
    "O": (84, 84), "P": (85, 85), "Q": (86, 88), "R": (90, 93), "S": (94, 96), "T": (97, 98), "U": (99, 99),
}


# NISRA's industry classification adds one code that is not a SIC division: 48 "Wholesale and retail not otherwise
# specified" (section G).
EXTRA_DIVISIONS = {48: "G"}


def section_of(division: int) -> str | None:
    if division in EXTRA_DIVISIONS:
        return EXTRA_DIVISIONS[division]
    for s, (a, b) in DIVISIONS.items():
        if a <= division <= b:
            return s
    return None


EW_URL = "https://www.nomisweb.co.uk/output/census/2021/census2021-ts060.zip"
EW_FILE = "census2021-ts060.zip"
EW_LEVELS = ["ctry", "rgn", "ltla"]
LAD_CHANGES_SERVICE = "LAD22_LAD23_UK_LU_v1"

SC_URL = "https://www.scotlandscensus.gov.uk/media/zz8620251217_10_04_asdfsfgbsdtbbjutiui465in/Datazone2022.zip"
SC_FILE = "scotland_census2022_datazone2022.zip"
SC_TABLE = "Table UV605 - Industry.csv"
SC_LOOKUP_URL = ("https://www.opendata.nhs.scot/dataset/9f942fdb-e59e-44f5-b534-d6e17229cc7b/resource/"
                 "4ba68159-7373-4f73-9429-bf4018b00357/download/dz2022_codes_and_labels_20261005.csv")
SC_LOOKUP_FILE = "dz2022_codes_and_labels.csv"
SC_COUNTRY = "S92000003"

NI_URL = "https://build.nisra.gov.uk/en/custom/table.csv?d=PEOPLE&v=LGD14&v=INDUSTRY_CURRENT_2_DIGIT"
NI_FILE = "nisra_census2021_lgd14_industry_current_2digit.csv"
NI_COUNTRY = "N92000002"


def _blank() -> dict:
    return {"total": 0, **dict.fromkeys(SECTIONS, 0)}


def _add(into: dict, row: dict) -> None:
    for k, v in row.items():
        into[k] = into[k] + v


def _ew(zpath) -> dict[str, dict]:
    """GSS code → {total, A..U} for E&W countries, regions and (2022) local authorities."""
    out = {}
    with zipfile.ZipFile(zpath) as z:
        for level in EW_LEVELS:
            name = f"census2021-ts060-{level}.csv"
            with z.open(name) as f:
                reader = csv.reader(io.TextIOWrapper(f, encoding="utf-8-sig"))
                header = next(reader)
                cols: dict[int, tuple[str, str]] = {}  # column → ("total"|"section"|"division", key)
                for i, h in enumerate(header):
                    label = h.split(": ", 1)[1] if h.startswith("Industry (current): ") else None
                    if label is None:
                        continue
                    if label.startswith("Total"):
                        cols[i] = ("total", "total")
                    elif len(label) > 2 and label[1] == ":" and label[0] in SECTIONS:
                        cols[i] = ("section", label[0])
                    elif label[:2].isdigit():
                        cols[i] = ("division", label[:2])
                for row in reader:
                    rec = _blank()
                    for i, (kind, key) in cols.items():
                        v = int(row[i])
                        if kind == "total":
                            rec["total"] = v
                        elif kind == "section":
                            rec[key] = v
                        elif section_of(int(key)) in ("R", "S", "T", "U"):
                            rec[section_of(int(key))] += v
                    out[row[2]] = rec
    return out


def _scotland(zpath, lookup_path) -> dict[str, dict]:
    """Council area code (and Scotland) → {total, A..U}, summed from 2022 data zones."""
    ca = {}
    with open(lookup_path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            ca[r["DataZone"]] = r["CA"]
    order = list(SECTIONS)
    expect = {0: "Agriculture", 2: "Manufacturing", 5: "Construction", 17: "Arts", 20: "Extra-Territorial"}
    out: dict[str, dict] = {}
    with zipfile.ZipFile(zpath) as z, z.open(SC_TABLE) as f:
        reader = csv.reader(io.TextIOWrapper(f, encoding="utf-8-sig"))
        dz_rows: dict[str, list] = {}
        for row in reader:
            if len(row) != 3 or not row[0].startswith("S01"):
                continue
            dz_rows.setdefault(row[0], []).append((row[1], row[2]))
    missing = sorted(set(dz_rows) - set(ca))
    if missing:
        raise RuntimeError(f"{len(missing)} data zones not in the lookup, e.g. {missing[:3]}")
    for dz, cells in dz_rows.items():
        if len(cells) != 22 or not cells[0][0].startswith("All people"):
            raise RuntimeError(f"UV605 {dz}: expected a total and 21 sections, got {len(cells)} rows")
        for i, word in expect.items():
            if word.lower() not in cells[i + 1][0].lower():
                raise RuntimeError(f"UV605: row {i + 1} is {cells[i + 1][0]!r}, expected section {order[i]}")
        vals = [0 if v.strip() == "-" else int(v) for _, v in cells]
        rec = {"total": vals[0], **{s: vals[i + 1] for i, s in enumerate(order)}}
        for code in (ca[dz], SC_COUNTRY):
            _add(out.setdefault(code, _blank()), rec)
    return out


def _ni(path) -> dict[str, dict]:
    """LGD code (and Northern Ireland) → {total, A..U}, from 2-digit divisions."""
    out: dict[str, dict] = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            label = r["Industry (Current) Label"]
            if not label[:2].isdigit():
                continue  # "No code required": not in employment, or under 16
            s = section_of(int(label[:2]))
            if s is None:
                raise RuntimeError(f"NISRA industry {label!r} is in no SIC section")
            n = int(r["Count"])
            for code in (r["Local Government District 2014 Code"], NI_COUNTRY):
                rec = out.setdefault(code, _blank())
                rec[s] += n
                rec["total"] += n
    return out


class CensusIndustry(Source):
    info = SourceInfo(
        id="census_industry",
        title="Industry of residents in employment: Census 2021 (England, Wales, Northern Ireland) and Scotland's "
        "Census 2022",
        publisher="Office for National Statistics (Nomis); National Records of Scotland; NISRA; Public Health "
        "Scotland (data zone lookup)",
        homepage="https://www.nomisweb.co.uk/sources/census_2021_bulk",
        license="Open Government Licence v3.0. Contains ONS, National Records of Scotland and NISRA census data "
        "© Crown copyright; data zone lookup © Public Health Scotland",
        description="Usual residents aged 16 and over in employment in the week before the census, by the "
        "industry they work in (SIC 2007 sections), counted where they live. England, Wales and Northern Ireland "
        "are from Census 2021 (March 2021, during the pandemic, when many people were furloughed), Scotland from "
        "its Census 2022 (March 2022). Aggregated to local authorities, regions and the UK.",
        used_for=["Food, Production, Science and Culture yields", "Workers by industry", "Employed residents"],
    )

    def fetch(self, force=False):
        for url, rel in ((EW_URL, EW_FILE), (SC_URL, SC_FILE)):
            path = self.download(url, rel, force=force, expect_binary=True)
            if path.read_bytes()[:2] != b"PK":
                self.discard(rel)
                raise RuntimeError(f"{rel}: not a zip file (the server may have sent an error page)")
        self.download(SC_LOOKUP_URL, SC_LOOKUP_FILE, force=force)
        self.download(NI_URL, NI_FILE, force=force)
        fetch_table(self, LAD_CHANGES_SERVICE, "lad22_lad23_lookup", fields="LAD22CD,LAD22NM,LAD23CD,LAD23NM",
                    order_by="LAD22CD", force=force)

    def process(self):
        lookup_files = sorted(p.name for p in self.raw_dir.glob("lad22_lad23_lookup_*.json"))
        lad23 = {r["LAD22CD"]: r["LAD23CD"] for r in table_rows(self.raw_dir, lookup_files)}
        ew = _ew(self.raw_dir / EW_FILE)
        areas: dict[str, dict] = {}
        merged = 0
        for code, rec in ew.items():
            new = lad23.get(code, code) if code[:3] in ("E06", "E07", "E08", "E09", "W06") else code
            if new != code:
                merged += 1
                _add(areas.setdefault(new, _blank()), rec)
            else:
                areas[code] = rec
        areas.update(_scotland(self.raw_dir / SC_FILE, self.raw_dir / SC_LOOKUP_FILE))
        areas.update(_ni(self.raw_dir / NI_FILE))
        print(f"    {len(areas)} areas ({merged} 2022 districts merged into 2023 councils); employed residents: "
              f"E&W {areas['K04000001']['total']:,}, Scotland {areas[SC_COUNTRY]['total']:,}, "
              f"NI {areas[NI_COUNTRY]['total']:,}")
        return {
            "vintage": "Census 2021 (England, Wales, Northern Ireland) and Scotland's Census 2022",
            "_files": [EW_FILE, SC_FILE, SC_LOOKUP_FILE, NI_FILE, *lookup_files],
            "years": {"E": 2021, "W": 2021, "S": 2022, "N": 2021},
            "sections": SECTIONS,
            "areas": areas,
        }
