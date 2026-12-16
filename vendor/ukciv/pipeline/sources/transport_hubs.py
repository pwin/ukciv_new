"""Airports and ports for the transport layer: CAA airport traffic, OurAirports positions and DfT port freight.

* `caa_airports`: the CAA's 2025 annual airport tables. Table 09 gives terminal passengers (arriving plus departing,
  transit excluded) for 2025 and 2024; Table 13.2 gives freight in tonnes, 2015 to 2025. The Channel Islands and the
  Isle of Man (group "Non UK Reporting Airports") are dropped. Not OGL: the CAA asks for citation and forbids selling
  its statistics on.
* `ourairports`: OurAirports (public domain), pinned to a commit of its data repository, for each airport's position
  and IATA code. Joined on the ICAO code in AIRPORT_ICAO.
* `dft_ports`: DfT PORT0101, major ports' freight tonnage by direction, with positions from the DfT's own port list
  ("rough location for mapping purposes"). The list gives 27 of the major ports a position; PORT_PLACES places the
  rest by hand (the harbour, to about a kilometre) and moves London from the city centre to Tilbury.
"""

from __future__ import annotations

import csv
import re

from ._resource_util import num, ods_rows
from ..core.source import Source, SourceInfo

YEAR = 2025

# --- airports -----------------------------------------------------------------------------------------------------

CAA_BASE = "https://www.caa.co.uk/Documents/Download/24007/87fb7670-4e10-4aeb-942d-509238aa25a1"
CAA_TABLES = {"pax": (17551, "caa_2025_table09_terminal_passengers.csv"),
              "freight": (17515, "caa_2025_table13_2_freight.csv")}
NON_UK_GROUP = "Non UK Reporting Airports"

# CAA reporting name → ICAO code (checked against OurAirports). Doncaster Sheffield, Scatsta and Coventry are closed
# and carried no traffic in 2025; they are left out.
AIRPORT_ICAO = {
    "ABERDEEN": "EGPD", "BARRA": "EGPR", "BELFAST CITY (GEORGE BEST)": "EGAC", "BELFAST INTERNATIONAL": "EGAA",
    "BENBECULA": "EGPL", "BIGGIN HILL": "EGKB", "BIRMINGHAM": "EGBB", "BLACKPOOL": "EGNH", "BOURNEMOUTH": "EGHH",
    "BRISTOL": "EGGD", "CAMBRIDGE": "EGSC", "CAMPBELTOWN": "EGEC", "CARDIFF WALES": "EGFF",
    "CITY OF DERRY (EGLINTON)": "EGAE", "DUNDEE": "EGPN", "EAST MIDLANDS INTERNATIONAL": "EGNX",
    "EDINBURGH": "EGPH", "EXETER": "EGTE", "FARNBOROUGH": "EGLF", "GATWICK": "EGKK", "GLASGOW": "EGPF",
    "GLOUCESTERSHIRE": "EGBJ", "HEATHROW": "EGLL", "HUMBERSIDE": "EGNJ", "INVERNESS": "EGPE", "ISLAY": "EGPI",
    "ISLES OF SCILLY (ST.MARYS)": "EGHE", "KIRKWALL": "EGPA", "LANDS END (ST JUST)": "EGHC",
    "LEEDS BRADFORD": "EGNM", "LERWICK (TINGWALL)": "EGET", "LIVERPOOL (JOHN LENNON)": "EGGP", "LONDON CITY": "EGLC",
    "LUTON": "EGGW", "LYDD": "EGMD", "MANCHESTER": "EGCC", "NEWCASTLE": "EGNT", "NEWQUAY": "EGHQ", "NORWICH": "EGSH",
    "OXFORD (KIDLINGTON)": "EGTK", "PRESTWICK": "EGPK", "SHOREHAM": "EGKA", "SOUTHAMPTON": "EGHI",
    "SOUTHEND": "EGMC", "STANSTED": "EGSS", "STORNOWAY": "EGPO", "SUMBURGH": "EGPB",
    "TEESSIDE INTERNATIONAL AIRPORT": "EGNV", "TIREE": "EGPU", "WICK JOHN O GROATS": "EGPC",
}
CLOSED = {"DONCASTER SHEFFIELD", "SCATSTA", "COVENTRY"}
AIRPORT_NAME = {  # display names where title case of the CAA name reads badly
    "CARDIFF WALES": "Cardiff", "EAST MIDLANDS INTERNATIONAL": "East Midlands",
    "ISLES OF SCILLY (ST.MARYS)": "Isles of Scilly (St Mary's)", "LANDS END (ST JUST)": "Land's End (St Just)",
    "TEESSIDE INTERNATIONAL AIRPORT": "Teesside", "WICK JOHN O GROATS": "Wick John o' Groats",
}
_SMALL = {"of", "and", "the"}


def airport_name(caa: str) -> str:
    if caa in AIRPORT_NAME:
        return AIRPORT_NAME[caa]
    words = caa.title().split(" ")
    return " ".join(w.lower() if i and w.lower() in _SMALL else w for i, w in enumerate(words))


def _caa_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            name = (r.get("rpt_apt_name") or "").strip()
            if name and (r.get("rpt_apt_grp_name") or "").strip() != NON_UK_GROUP:
                yield name, r


class CaaAirports(Source):
    info = SourceInfo(
        id="caa_airports",
        title=f"UK airport data {YEAR}: terminal passengers (Table 09) and freight (Table 13.2)",
        publisher="Civil Aviation Authority",
        homepage="https://www.caa.co.uk/data-and-analysis/uk-aviation-market/airports/uk-airport-data/"
                 "uk-airport-data-2025/annual-2025/",
        license="CAA statistics: free to use with the CAA cited as the source; the CAA forbids selling its "
                "statistical data on to a third party and gives no warranty (not OGL)",
        description=f"Terminal passengers at each UK reporting airport in {YEAR} and {YEAR - 1} (arriving plus "
        "departing, transit passengers excluded: each journey through an airport counts once on the way in and once "
        f"on the way out) and freight set down and picked up, in tonnes. Channel Islands and Isle of Man airports "
        "are left out.",
        used_for=["Airports on the map", "Commerce advisor"],
    )

    def fetch(self, force=False):
        for doc_id, name in CAA_TABLES.values():
            self.download(f"{CAA_BASE}/{doc_id}", name, force=force)

    def process(self):
        out: dict[str, dict] = {}
        for name, r in _caa_rows(self.raw_dir / CAA_TABLES["pax"][1]):
            out.setdefault(name, {})["passengers"] = num(r["term_pax_tp"])
            out[name]["passengers_prev"] = num(r["term_pax_lp"])
        for name, r in _caa_rows(self.raw_dir / CAA_TABLES["freight"][1]):
            out.setdefault(name, {})["freight_t"] = num(r["yr11"])
            out[name]["freight_t_prev"] = num(r["yr10"])
        unknown = sorted(n for n in out if n not in AIRPORT_ICAO and n not in CLOSED)
        if unknown:
            raise RuntimeError(f"caa_airports: no ICAO code for {unknown}; add them to AIRPORT_ICAO")
        airports = []
        for name, v in out.items():
            if name in CLOSED:
                continue
            pax, fr = v.get("passengers"), v.get("freight_t")
            if not (pax or fr):
                continue  # no traffic in the year (Oxford, Cambridge ...)
            airports.append({"caa_name": name, "icao": AIRPORT_ICAO[name], "name": airport_name(name),
                             "passengers": int(pax) if pax is not None else None,
                             "passengers_prev": int(v["passengers_prev"]) if v.get("passengers_prev") is not None
                             else None,
                             "freight_t": round(fr, 1) if fr is not None else None,
                             "freight_t_prev": round(v["freight_t_prev"], 1) if v.get("freight_t_prev") is not None
                             else None})
        airports.sort(key=lambda a: -(a["passengers"] or 0))
        total = sum(a["passengers"] or 0 for a in airports)
        print(f"    {len(airports)} airports, {total / 1e6:.1f}m terminal passengers in {YEAR}")
        return {"vintage": f"CAA airport data {YEAR}", "year": YEAR,
                "_files": [name for _, name in CAA_TABLES.values()], "airports": airports}


OA_COMMIT = "69874f68af39c46adab0c81217c8d0ce9cd39285"
OA_URL = f"https://raw.githubusercontent.com/davidmegginson/ourairports-data/{OA_COMMIT}/airports.csv"
OA_FILE = f"airports_{OA_COMMIT[:7]}.csv"


class OurAirports(Source):
    info = SourceInfo(
        id="ourairports",
        title="OurAirports airport data",
        publisher="OurAirports",
        homepage="https://ourairports.com/data/",
        license="Public domain",
        description="Each UK airport's position and IATA code, joined to the CAA tables by ICAO code. Pinned to "
        f"commit {OA_COMMIT[:7]} of the ourairports-data repository (the live file is regenerated daily).",
        used_for=["Airports on the map"],
    )

    def fetch(self, force=False):
        self.download(OA_URL, OA_FILE, force=force)

    def process(self):
        want = set(AIRPORT_ICAO.values())
        found = {}
        with open(self.raw_dir / OA_FILE, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if r["ident"] in want and r["iso_country"] == "GB":
                    found[r["ident"]] = {"name": r["name"], "iata": r["iata_code"] or None,
                                         "lat": round(float(r["latitude_deg"]), 5),
                                         "lon": round(float(r["longitude_deg"]), 5),
                                         "municipality": r["municipality"] or None}
        missing = sorted(want - set(found))
        if missing:
            raise RuntimeError(f"ourairports: {missing} not found")
        print(f"    {len(found)} UK airports placed")
        return {"vintage": f"OurAirports, commit {OA_COMMIT[:7]}", "_files": [OA_FILE], "airports": found}


# --- ports --------------------------------------------------------------------------------------------------------

PORT0101_URL = "https://assets.publishing.service.gov.uk/media/6a62202b2dc18ebe4c3b2b06/port0101.ods"
PORT0101_FILE = "port0101_2025.ods"
PORT_LIST_URL = ("https://assets.publishing.service.gov.uk/media/6888c795048fff613a4d5ae9/"
                 "Major_and_Minor_Port_List_for_Freight_Statistics.ods")
PORT_LIST_FILE = "major_and_minor_port_list.ods"
DIRECTIONS = {"tonnes": "port0101_(both_directions)", "inwards": "port0101_(inwards)",
              "outwards": "port0101_(outwards)"}
_NOTE = re.compile(r"\s*\[Note[^\]]*\]", re.I)

# Positions for the major ports the DfT list leaves without one (lat, lon of the main harbour), and London, which the
# list places in the City: most of the Port of London's tonnage is handled downstream (Tilbury, London Gateway).
PORT_PLACES = {
    "Belfast": (54.620, -5.895), "Boston": (52.970, -0.020), "Cairnryan": (54.975, -5.018),
    "Cardiff": (51.458, -3.163), "Dover": (51.127, 1.333), "Felixstowe": (51.955, 1.305),
    "Fishguard": (52.012, -4.986), "Fowey": (50.345, -4.640), "Glensanda": (56.568, -5.535),
    "Heysham": (54.033, -2.915), "Holyhead": (53.312, -4.625), "Ipswich": (52.045, 1.162),
    "Kilroot Power Station Jetty": (54.725, -5.763), "Larne": (54.851, -5.794), "Loch Ryan": (54.957, -5.034),
    "London": (51.456, 0.355), "Londonderry": (55.038, -7.262), "Newhaven": (50.790, 0.057),
    "Poole": (50.711, -1.991), "Port Talbot": (51.573, -3.810), "Portsmouth": (50.811, -1.088),
    "Ramsgate": (51.326, 1.421), "Sunderland": (54.908, -1.360), "Swansea": (51.615, -3.925),
    "Warrenpoint": (54.099, -6.255),
}


def port_name(text: str) -> str:
    return _NOTE.sub("", text).replace(" and ", " & ").strip()


def _port_table(path, sheet):
    """{port name: {year: thousand tonnes}} for the major ports in one PORT0101 sheet."""
    rows = iter(ods_rows(path, sheet))
    header = next(r for r in rows if r.get("A") == "Ports")
    years = {col: int(m.group()) for col, h in header.items() if (m := re.match(r"\d{4}", _NOTE.sub("", h).strip()))}
    out = {}
    for r in rows:
        if r.get("C") != "Major Port" or not r.get("A") or r["A"].startswith("Total"):
            continue
        out[port_name(r["A"])] = {"group": r.get("B"), **{y: num(r.get(col)) for col, y in years.items()}}
    return out


class DftPorts(Source):
    info = SourceInfo(
        id="dft_ports",
        title=f"Port freight statistics {YEAR}: PORT0101 (major ports' tonnage by direction) and the port list",
        publisher="Department for Transport",
        homepage="https://www.gov.uk/government/statistical-data-sets/port-and-domestic-waterborne-freight-"
                 "statistics-port",
        license="Open Government Licence v3.0",
        description=f"Freight tonnage through each major UK port in {YEAR} and {YEAR - 1}, inwards and outwards "
        "(domestic and international traffic together), placed at the DfT's rough mapping location or, where it "
        "gives none, by hand at the main harbour.",
        used_for=["Ports on the map", "Commerce advisor"],
    )

    def fetch(self, force=False):
        self.download(PORT0101_URL, PORT0101_FILE, force=force, expect_binary=True)
        self.download(PORT_LIST_URL, PORT_LIST_FILE, force=force, expect_binary=True)

    def process(self):
        tables = {k: _port_table(self.raw_dir / PORT0101_FILE, sheet) for k, sheet in DIRECTIONS.items()}
        places, codes = {}, {}
        for r in ods_rows(self.raw_dir / PORT_LIST_FILE, "Major_Ports_List"):
            if r.get("A") and r.get("A") == r.get("C") and r.get("D"):
                name = port_name(r["D"])
                codes[name] = r["A"]
                lat, lon = num(r.get("H")), num(r.get("I"))
                if lat is not None and lon is not None:
                    places[name] = (round(lat, 5), round(lon, 5))
        places.update(PORT_PLACES)
        ports = []
        for name, both in tables["tonnes"].items():
            t = both.get(YEAR)
            if t is None or t <= 0:
                continue  # "z": closed or merged (Fleetwood, Stranraer)
            if name not in places or name not in codes:
                raise RuntimeError(f"dft_ports: no position or code for {name!r}")
            k = lambda key, y=YEAR: (round(v * 1000) if (v := tables[key].get(name, {}).get(y)) is not None else None)
            lat, lon = places[name]
            ports.append({"id": codes[name], "name": name, "group": both.get("group"),
                          "tonnes": k("tonnes"), "tonnes_prev": k("tonnes", YEAR - 1),
                          "inwards": k("inwards"), "outwards": k("outwards"),
                          "lat": lat, "lon": lon, "hand_placed": name in PORT_PLACES})
        ports.sort(key=lambda p: -p["tonnes"])
        for i, p in enumerate(ports, 1):
            p["rank"] = i
        print(f"    {len(ports)} major ports, {sum(p['tonnes'] for p in ports) / 1e6:.1f} million tonnes in {YEAR}")
        return {"vintage": f"DfT port freight {YEAR}", "year": YEAR, "_files": [PORT0101_FILE, PORT_LIST_FILE],
                "ports": ports}
