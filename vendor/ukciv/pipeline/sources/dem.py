"""Elevation and sea depth: ETOPO 2022 (15 arc-second) via NOAA's ERDDAP server, sampled every 1 arc-minute.

The window covers the whole map rectangle (the UK plus the map margin into Ireland, France, Norway and the seas).
"""

import csv

from ..core.source import Source, SourceInfo

DATASET = "ETOPO_2022_v1_15s"
STRIDE = 4  # every 4th 15″ cell = 1 arc-minute: ~1.9 km north-south, ~1.1 km east-west, ~80 samples per 8 km hex
LAT, LON = (48.4, 62.6), (-13.0, 6.0)
URL = (
    f"https://coastwatch.pfeg.noaa.gov/erddap/griddap/{DATASET}.csv"
    f"?z%5B({LAT[0]}):{STRIDE}:({LAT[1]})%5D%5B({LON[0]}):{STRIDE}:({LON[1]})%5D"
)
FILE = f"etopo2022_15s_lat{LAT[0]}_{LAT[1]}_lon{LON[0]}_{LON[1]}_stride{STRIDE}.csv"


class Dem(Source):
    info = SourceInfo(
        id="dem",
        title="ETOPO 2022 global relief model (15 arc-second)",
        publisher="NOAA National Centers for Environmental Information (via ERDDAP)",
        homepage="https://www.ncei.noaa.gov/products/etopo-global-relief-model",
        license="Public domain (U.S. Government work); cite NOAA NCEI ETOPO 2022, doi:10.25921/fd45-gt74",
        description="Land elevation and sea depth, sampled every arc-minute (about 1 by 2 km, some 80 samples per "
        "hex). Each hex's relief (flat, hills, mountains, peaks) comes from the mean and spread (standard deviation) "
        "of the land samples inside it.",
        used_for=["Relief (hills, mountains)", "Hill-shading", "Sea depth"],
    )

    def fetch(self, force=False):
        self.download(URL, FILE, force=force)

    def process(self):
        lat, lon, alt = [], [], []
        with open(self.raw_dir / FILE, newline="") as f:
            rows = csv.reader(f)
            next(rows), next(rows)  # header + units
            for la, lo, al in rows:
                if al == "NaN":
                    continue
                lat.append(round(float(la), 4))
                lon.append(round(float(lo), 4))
                alt.append(int(round(float(al))))
        return {
            "vintage": "ETOPO 2022, 15 arc-second, sampled every arc-minute",
            "_files": [FILE],
            "lat": lat,
            "lon": lon,
            "alt": alt,
        }
