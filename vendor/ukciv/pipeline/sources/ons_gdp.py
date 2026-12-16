"""GDP: ONS regional gross domestic product (balanced), for the ITL regions and for every local authority.

Two workbooks, Table 5 of each (GDP at current market prices, £ million, 1998 … latest year). The UK total includes
Extra-Regio (activity that cannot be assigned to a region, mostly the offshore oil and gas fields), so the 12 ITL1
regions add up to "UK less Extra-Regio", not to the UK. The local authority figures add up to their ITL1 region.

Industry: ONS publishes balanced GVA (at basic prices) by industry for every local authority, one workbook per ITL1
region (Table 3, current prices, £ million). GVA is GDP before taxes less subsidies on products, so builders use each
authority's industry shares of GVA to split its GDP. Sections A and B are published together (AB), D and E together.
"""

from __future__ import annotations

from ._resource_util import xlsx_records
from ..core.source import Source, SourceInfo

YEAR = 2024
BASE = "https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets"
ITL_URL = (f"{BASE}/regionalgrossdomesticproductallnutslevelregions/1998to{YEAR}/"
           "regionalgrossdomesticproductgdpbyallinternationalterritoriallevelitlregions.xlsx")
LA_URL = f"{BASE}/regionalgrossdomesticproductlocalauthorities/1998to{YEAR}/regionalgrossdomesticproductgdplocalauthorities.xlsx"
ITL_FILE = f"regional_gdp_itl_1998to{YEAR}.xlsx"
LA_FILE = f"regional_gdp_la_1998to{YEAR}.xlsx"
SHEET = "Table 5"
IND_BASE = f"{BASE}/regionalgrossvalueaddedbalancedbyindustrylocalauthoritiesbyitl1region"
IND_SHEET = "Table 3"  # current prices, £ million
# ITL1 region → (dataset folder, file stem) as published (the East of England file is "tlheast", not "tlheastofengland").
IND_REGIONS = {
    "TLC": ("tlcnortheast", "tlcnortheast"), "TLD": ("tldnorthwest", "tldnorthwest"),
    "TLE": ("tleyorkshireandthehumber", "tleyorkshireandthehumber"), "TLF": ("tlfeastmidlands", "tlfeastmidlands"),
    "TLG": ("tlgwestmidlands", "tlgwestmidlands"), "TLH": ("tlheastofengland", "tlheast"),
    "TLI": ("tlilondon", "tlilondon"), "TLJ": ("tljsoutheast", "tljsoutheast"), "TLK": ("tlksouthwest", "tlksouthwest"),
    "TLL": ("tllwales", "tllwales"), "TLM": ("tlmscotland", "tlmscotland"),
    "TLN": ("tlnnorthernireland", "tlnnorthernireland"),
}
# SIC07 codes as published (section letter and division range) → industry key, matching the jobs keys where the
# sections line up. A+B and D+E come as one figure each.
IND_CODES = {
    "AB (1-9)": "agri_mining", "C (10-33)": "manufacturing", "DE (35-39)": "utilities", "F (41-43)": "construction",
    "G (45-47)": "retail", "H (49-53)": "transportation", "I (55-56)": "accommodation", "J (58-63)": "information",
    "K (64-66)": "finance", "L (68)": "real_estate", "M (69-75)": "professional", "N (77-82)": "admin",
    "O (84)": "public_admin", "P (85)": "education", "Q (86-88)": "health", "R (90-93)": "arts",
    "S (94-96)": "other", "T (97-98)": "other",
}
# Published subtotals that pin down figures withheld for confidentiality ("[c]"): A-E and G-T. F stands alone.
IND_GROUPS = {
    "A-E": ["agri_mining", "manufacturing", "utilities"],
    "G-T": ["retail", "transportation", "accommodation", "information", "finance", "real_estate", "professional",
            "admin", "public_admin", "education", "health", "arts", "other"],
}
GDP_INDUSTRIES = {
    "agri_mining": "Agriculture, mining & quarrying (incl. forestry & fishing)",
    "manufacturing": "Manufacturing",
    "utilities": "Energy & water supply, sewerage & waste",
    "construction": "Construction",
    "retail": "Wholesale & retail trade, motor repair",
    "transportation": "Transport & storage",
    "accommodation": "Accommodation & food services",
    "information": "Information & communication",
    "finance": "Finance & insurance",
    "real_estate": "Real estate (incl. owner-occupiers' imputed rent)",
    "professional": "Professional, scientific & technical",
    "admin": "Administrative & support services",
    "public_admin": "Public administration & defence",
    "education": "Education",
    "health": "Health & social work",
    "arts": "Arts, entertainment & recreation",
    "other": "Other services & households as employers",
    "extra_regio": "Offshore & Extra-Regio (mostly North Sea oil & gas)",
}


def ind_file(itl: str) -> str:
    return f"gva_by_industry_la_{IND_REGIONS[itl][1]}_1998to{YEAR}.xlsx"


def ind_url(itl: str) -> str:
    folder, stem = IND_REGIONS[itl]
    return f"{IND_BASE}/{folder}/regionalgrossvalueaddedbalancedbyindustrylocalauthorities{stem}.xlsx"
FIRST_SERIES_YEAR = 2015  # years kept in the interim (enough for growth panels; the map shows the latest)


def _pounds(v: str) -> int | None:
    """£ million (as published) → £; None for blanks and markers."""
    try:
        return round(float(v) * 1_000_000)
    except (TypeError, ValueError):
        return None


def _series(r: dict) -> dict[str, int | None]:
    return {str(y): _pounds(r.get(str(y))) for y in range(FIRST_SERIES_YEAR, YEAR + 1)}


class OnsGdp(Source):
    info = SourceInfo(
        id="ons_gdp",
        title="Regional gross domestic product: ITL regions and local authorities, 1998 to 2024",
        publisher="Office for National Statistics",
        homepage="https://www.ons.gov.uk/economy/grossdomesticproductgdp/bulletins/regionaleconomicactivitybygrossdomesticproductuk/latest",
        license="Open Government Licence v3.0. Source: Office for National Statistics licensed under the Open "
        "Government Licence v3.0",
        description=f"Gross domestic product at current market prices (balanced regional accounts), {YEAR}, for "
        "the UK, the ITL1 regions and the 361 local authorities. GDP is counted where the work is done (workplace "
        "based). The UK total includes Extra-Regio (mostly offshore oil and gas), which belongs to no region.",
        used_for=["Gold (GDP)", "GDP per head", "GDP by industry"],
    )

    def fetch(self, force=False):
        files = [(ITL_URL, ITL_FILE), (LA_URL, LA_FILE)] + [(ind_url(itl), ind_file(itl)) for itl in IND_REGIONS]
        for url, rel in files:
            path = self.download(url, rel, force=force, expect_binary=True)
            if path.read_bytes()[:2] != b"PK":
                self.discard(rel)
                raise RuntimeError(f"{rel}: not an xlsx file (the server may have sent an error page)")

    def process(self):
        itl, uk = {}, {}
        for r in xlsx_records(self.raw_dir / ITL_FILE, "ITL code", SHEET):
            code, level = r.get("ITL code"), r.get("ITL")
            if not code:
                continue
            if code in ("UK", "UKX", "TLZ"):
                uk[code] = {"name": r["Region name"], "gdp": _series(r)}
            elif level == "ITL1":
                itl[code] = {"name": r["Region name"], "gdp": _series(r)}
        lads = {}
        for r in xlsx_records(self.raw_dir / LA_FILE, "LA code", SHEET):
            code = r.get("LA code")
            if code:
                lads[code] = {"name": r["LA name"], "region": r["ITL1 Region"], "gdp": _series(r)}
        # GVA by industry per authority (current prices, YEAR).
        y = str(YEAR)
        for itl_code in IND_REGIONS:
            rel = ind_file(itl_code)
            for r in xlsx_records(self.raw_dir / rel, "LA code", IND_SHEET):
                code, sic = r.get("LA code"), (r.get("SIC07") or "").strip()
                if not code or code not in lads:
                    continue
                v = _pounds(r.get(y))
                if sic == "Total":
                    lads[code]["gva"] = v
                elif sic in IND_GROUPS:
                    lads[code].setdefault("gva_groups", {})[sic] = v
                elif sic in IND_CODES:
                    ind = lads[code].setdefault("gva_by_industry", {})
                    key = IND_CODES[sic]
                    ind[key] = None if v is None or ind.get(key, 0) is None else ind.get(key, 0) + v
        no_ind = sorted(code for code, la in lads.items() if not la.get("gva_by_industry") or not la.get("gva"))
        if no_ind:
            raise RuntimeError(f"GVA by industry: {len(no_ind)} local authorities missing, e.g. {no_ind[:5]}")
        withheld = sorted(la["name"] for la in lads.values() if None in la["gva_by_industry"].values())
        off = [(code, la["gva"], sum(la["gva_by_industry"].values())) for code, la in lads.items()
               if None not in la["gva_by_industry"].values()]
        off = [o for o in off if abs(o[1] - o[2]) > max(2_000_000, 0.002 * o[1])]
        if off:
            raise RuntimeError(f"GVA by industry: {len(off)} authorities' industries miss their total, e.g. {off[:3]}")
        print(f"    GVA by industry for {len(lads)} local authorities; figures withheld for confidentiality in "
              f"{len(withheld)}: {', '.join(withheld)}")
        if len(itl) != 12 or "UK" not in uk:
            raise RuntimeError(f"{ITL_FILE}: expected the UK and 12 ITL1 regions, found {sorted(itl)} {sorted(uk)}")
        print(f"    UK GDP {YEAR}: £{uk['UK']['gdp'][y] / 1e9:,.1f}bn; {len(itl)} ITL1 regions, {len(lads)} local "
              "authorities")
        return {
            "vintage": f"ONS regional GDP (balanced), {YEAR}, current prices",
            "_files": [ITL_FILE, LA_FILE, *(ind_file(itl) for itl in IND_REGIONS)],
            "industries": GDP_INDUSTRIES,
            "industry_groups": IND_GROUPS,
            "year": YEAR,
            "unit": "GBP",
            "uk": uk["UK"]["gdp"],
            "uk_less_extra_regio": uk.get("UKX", {}).get("gdp"),
            "extra_regio": uk.get("TLZ", {}).get("gdp"),
            "itl1": itl,
            "lads": lads,
        }
