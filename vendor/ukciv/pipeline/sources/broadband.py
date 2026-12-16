"""Gigabit-capable broadband by local authority: Ofcom Connected Nations 2026 (data as at July 2026).

The fixed broadband coverage download is a zip of CSVs; `202607_fixed_laua_coverage_r1.csv` has one row per local
authority (all premises, residential and business). The share is the published count of premises with gigabit
availability ÷ all premises (the "% premises" column is the same figure rounded to 0.1). Ofcom uses the 2025 codes
for Barnsley and Sheffield, mapped back to the map's December 2024 codes.
"""

from __future__ import annotations

import csv
import io
import zipfile

from ._area_codes import lad_code
from ..core.source import Source, SourceInfo

PERIOD = "July 2026"
URL = ("https://www.ofcom.org.uk/siteassets/resources/documents/research-and-data/multi-sector/"
       "infrastructure-research/connected-nations-2026/202607-fixed-broadband-coverage.zip")
ZIP_FILE = "connected_nations_2026_fixed_coverage_202607.zip"
MEMBER = "202607_fixed_laua_coverage_r1.csv"


class Broadband(Source):
    info = SourceInfo(
        id="broadband",
        title=f"Connected Nations 2026: fixed broadband coverage by local authority ({PERIOD})",
        publisher="Ofcom",
        homepage="https://www.ofcom.org.uk/phones-and-broadband/coverage-and-speeds/data-downloads-2026",
        license="Open Government Licence (Ofcom provides the Connected Nations data on an open basis under the OGL)",
        description=f"Share of premises (homes and businesses) where gigabit-capable broadband is available, by "
        f"local authority, {PERIOD}: Ofcom's count of premises with gigabit availability ÷ all premises. "
        "Availability, not take-up.",
        used_for=["Gigabit broadband lens", "Local authority table", "Knowledge advisor"],
    )

    def fetch(self, force=False):
        self.download(URL, ZIP_FILE, force=force, expect_binary=True)

    def process(self):
        with zipfile.ZipFile(self.raw_dir / ZIP_FILE) as z:
            name = next((n for n in z.namelist() if n.endswith(MEMBER)), None)
            if name is None:
                raise RuntimeError(f"{ZIP_FILE}: no {MEMBER}")
            text = z.read(name).decode("utf-8-sig")
        areas = {}
        for r in csv.DictReader(io.StringIO(text)):
            code = lad_code((r.get("laua") or "").strip())
            if not code:
                continue
            total = float(r["All Premises"])
            have = float(r["Number of premises with Gigabit availability"])
            pct = float(r["Gigabit availability (% premises)"])
            share = have / total if total else None
            if share is not None and abs(share * 100 - pct) > 0.06:
                raise RuntimeError(f"{MEMBER}: {code} count share {share:.4f} disagrees with {pct}%")
            areas[code] = {"name": r["laua_name"].title(), "gigabit": round(share, 4) if share is not None else None,
                           "premises": int(total)}
        if len(areas) != 361:
            raise RuntimeError(f"{MEMBER}: expected 361 local authorities, found {len(areas)}")
        vals = [a["gigabit"] for a in areas.values()]
        print(f"    {len(areas)} local authorities; gigabit-capable {min(vals):.1%} to {max(vals):.1%} of premises")
        return {"vintage": f"Connected Nations 2026, {PERIOD}", "_files": [ZIP_FILE], "period": PERIOD,
                "areas": areas}
