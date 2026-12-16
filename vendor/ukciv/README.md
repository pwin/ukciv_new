# ukciv: the United Kingdom as a strategy game, built from real data

A UK port of **[usaciv](https://karpathy.ai/usaciv) by Andrej Karpathy** (MIT licence, see [LICENSE](LICENSE)). It
keeps his static site and his standard-library Python pipeline, and rebuilds the data from UK public sources. The
code is his; the UK sources, builders and copy are new. His original README follows below, and most of it still
applies.

**Status: Phase 1.** The seven files the app needs to boot are built from UK data. The map is not published
anywhere yet. Progress notes and the remaining work are in [docs/UK_PORT.md](docs/UK_PORT.md).

## What the UK map has

- **The map.** The UK in Albers equal-area (standard parallels 50° and 58° N, centred on 54° N 2° W), cut into
  8 km hexes (66 × 123). Terrain comes from ETOPO 2022 and land cover from MODIS. The Republic of Ireland, the Isle of
  Man and France are drawn under fog.
- **Regions.** The twelve ITL1 regions and nations: England's nine regions, plus Wales, Scotland and Northern Ireland.
- **Cities.** The 228 travel to work areas (ONS, 2011), each placed at its largest built-up area (ONS, 2022).
- **Yields.** Food, Production, Science and Culture count residents in work by SIC 2007 section (A; B, C and F; J
  and M; R) from Census 2021 (England, Wales, Northern Ireland) and Scotland's Census 2022. Gold is ONS regional GDP,
  2024, in pounds.
- **Lenses.** Population density, median age, population growth since 2021, GDP per head, unemployment, house
  prices, private rent, rent ÷ pay, gigabit broadband and deprivation by local authority (hover a hex for its
  council's figure), forest, farmland and built-up land. Each lens's legend shows its main caveat; the four nations'
  deprivation indices are not comparable with each other.
- **Resources.** Nuclear and large gas stations (DUKES 5.11), offshore wind farms, clusters of onshore wind, solar
  and battery storage, hydro, pumped storage and biomass (the Renewable Energy Planning Database), the 43 offshore
  oil and gas fields that produced 300,000 tonnes or more in 2025 (NSTA), and the 21 fishing ports where UK vessels
  landed £5m or more in 2025 (MMO).
- **Live electricity.** Great Britain's generation mix every five minutes, interconnector flows, and each mapped
  power station's output now, drawn as a ring around its icon (Elexon). The map's own server fetches it (a Cloudflare
  Pages Function, `edge/live.json.js`), so the browser asks no other host. Northern Ireland is not in Elexon's market,
  and stations on local networks, most solar farms among them, have no live figure.
- **Transport.** Motorways, major roads and railways (Natural Earth), the 51 major ports by freight tonnage (DfT)
  and 45 airports by passengers and freight (CAA). Turn them on and off from the **Map** menu.
- **Wonders.** Every World Heritage Site in the UK (positions from Wikidata), the 15 national parks of Great
  Britain (ONS boundaries) and the 10 universities with the most research grants and contracts income in 2024/25
  (HESA).
- **Advisors.** Energy & Resources, Economy, People, Prosperity & Housing, Knowledge, Land, Commerce (ports and
  airports), Culture (wonders) and the Explorer, in UK terms with their sources. Military is left out.

- **Housing and labour.** Median full-time pay (ASHE 2026, provisional), average house prices (UK HPI), average
  private rents (PIPR) and unemployment (ONS model-based estimates and the APS) in the city and region panels and
  the top bar. Northern Ireland's councils have no published pay, rent or unemployment, so NI cities show house
  prices only.

Not in yet: industry districts in the City View, citizens, and the military, trade and disasters layers.

## How the UK figures are made

- **Population** is the ONS mid-year estimate for mid-2025, which includes the NRS and NISRA figures. UK total:
  69,483,939.
- **GDP** is ONS regional GDP (balanced), 2024, at current prices: £2,884.0bn for the UK. Of that, £25.1bn is
  Extra-Regio (mostly offshore oil and gas), which belongs to no region. So the regions and local authorities add
  up to £2,858.9bn.
- **Cities.** Travel to work areas don't follow local authority borders. So each authority's population and
  workers are split across the areas it touches, in proportion to where its residents live. The weights are small-area
  populations: 2021 output areas in England and Wales, 2011 data zones (mid-2021) in Scotland, and 2011 small areas
  (mid-2020) in Northern Ireland. GDP is counted where the work is done, so it is split by where the authority's jobs
  are instead: BRES 2024 workplace employment by 2021 LSOA (England and Wales) and 2011 data zone (Scotland). BRES
  doesn't cover Northern Ireland, whose GDP is split by population. The splits are rounded by largest remainder, so the
  cities add back exactly to each authority's published total. A city with any split authority has
  `gdp_estimated: ["total"]`, shown as ≈ (217 of 228).
- **Money** is in pounds sterling (unit `gbp`).
- **Missing data stays missing.** It is null, never 0.

## Run it

```bash
python3 -m pipeline serve        # http://127.0.0.1:8765
python3 -m pipeline all          # download (cached) → process → build → check
python3 -m unittest discover -s tests
```

Every download goes through `Source.download()`, which records it in `data/raw/<id>/manifest.json` with its URL,
date and size. The Almanac's *Sources* page lists them all.

## UK data sources

| Data | Publisher | Licence |
|---|---|---|
| LAD (December 2024) boundaries, LAD to ITL lookup | ONS Open Geography Portal | OGL v3.0; contains OS data © Crown copyright and database right |
| Travel to work areas (2011), small-area lookups, built-up areas (2022) | ONS, NRS, Public Health Scotland, NISRA | OGL v3.0; contains OS data © Crown copyright and database right |
| Mid-year population estimates, mid-2025 | ONS (with NRS and NISRA) | OGL v3.0 |
| Regional GDP by ITL region and local authority, 1998 to 2024 | ONS | OGL v3.0 |
| Industry of residents in employment: Census 2021 and Scotland's Census 2022 | ONS (Nomis), NRS, NISRA | OGL v3.0 |
| Business Register and Employment Survey, 2024 (open access) | ONS (Nomis) | OGL v3.0 |
| Annual Survey of Hours and Earnings, resident analysis, 2026 | ONS (Nomis) | OGL v3.0 |
| Model-based unemployment estimates; Annual Population Survey | ONS (Nomis) | OGL v3.0 |
| UK House Price Index | HM Land Registry, Registers of Scotland, LPS, ONS | OGL v3.0; contains HM Land Registry data © Crown copyright and database right |
| Price Index of Private Rents | ONS | OGL v3.0 |
| Broad Rental Market Areas; 2011 data zone centroids (to weight Scotland's rents) | Scottish Government | OGL; © Scottish Government, contains OS data © Crown copyright and database right |
| Connected Nations 2026: fixed broadband by local authority | Ofcom | OGL |
| Indices of multiple deprivation: England 2025, Wales 2025, Scotland 2020v2, Northern Ireland 2017 | MHCLG, Welsh Government, Scottish Government, NISRA | OGL v3.0 |
| Renewable Energy Planning Database, Q3 2026 | DESNZ | OGL v3.0 |
| Power stations in the UK, May 2026 (DUKES 5.11) | DESNZ | OGL v3.0 |
| Offshore hydrocarbon fields; field production returns (PPRS), 2025 | North Sea Transition Authority | NSTA User Agreement: non-commercial use, with its attribution statement (not OGL) |
| UK Sea Fisheries Statistics 2025, landings by port (Table 2.13) | Marine Management Organisation | OGL v3.0 |
| Port freight statistics 2025 (PORT0101) and the port list | Department for Transport | OGL v3.0 |
| UK airport data 2025 (Tables 09 and 13.2) | Civil Aviation Authority | Free to use citing the CAA; not to be sold on (not OGL) |
| Airport positions | OurAirports | Public domain |
| World Heritage Site positions | Wikidata | CC0 1.0 |
| National Parks (December 2022) boundaries, GB | ONS | OGL v3.0; contains OS data © Crown copyright and database right |
| Research grants and contracts income, 2024/25 (Finance Table 5) | HESA / OfS | CC BY 4.0 (downloaded by hand: HESA serves it only to browsers) |
| University positions, by UK Provider Reference Number | Wikidata | CC0 1.0 |
| Balancing mechanism units; generation by fuel (FUELINST) and physical notifications, live | Elexon (BMRS) | BMRS open data licence, with its attribution statement |
| Which units belong to which power station (evidence for the hand-checked crosswalk) | OSUKED Power Station Dictionary | MIT |
| ETOPO 2022 global relief model | NOAA NCEI | Public domain |
| MODIS land cover (MCD12Q1), 2024 | NASA LP DAAC | NASA open data |
| Natural Earth 1:10m | Natural Earth | Public domain |

Contains public sector information licensed under the Open Government Licence v3.0. Contains ONS, NRS and NISRA
data © Crown copyright. Contains information provided by the North Sea Transition Authority and/or other third
parties. University research income: HESA / OfS, Finance Table 5, CC BY 4.0. Contains BMRS data © Elexon Limited copyright and database right 2026 (the live feed names the year of each
reading). The US sources in the original README below are not used by the UK build. Their code is
archived in `pipeline/sources/us/` and `pipeline/build/us/`.

---

# The original usaciv README

*Karpathy's README for the US map, unchanged except for this heading. Its screenshots (`docs/images`) are left out of
ukciv-source.zip to keep it small; usaciv-source.zip has them.*

## usaciv: the United States as a strategy game, built from real data

**Live: [karpathy.ai/usaciv](https://karpathy.ai/usaciv)** · Source code:
[usaciv-source.zip](https://karpathy.ai/usaciv/usaciv-source.zip) (also linked from the in-app help, `?`)

![The lower 48 drawn as a 4X strategy map: painted hex terrain, rivers, state names and bronze city banners](docs/images/hero.jpg)

A visualizer (not a game) that draws the **real** United States like a turn-based strategy map. Hex terrain comes
from elevation and land-cover data. Cities have yield banners built from GDP and job counts. Resources are real
power plants, mines and shale plays. Roads, railroads, ports, forts and wonders sit on the tiles. There are lenses,
a City View with citizens and districts, and a council of Advisors for slicing the data. Every number traces back
to a public source in the in-app **Almanac**.

It is a static site: plain ES modules and Canvas 2D, with no framework, no npm and no build step. The data is built
by a small Python pipeline that uses only the standard library, from public downloads that need no API keys.

<table>
  <tr>
    <td><img src="docs/images/east-coast.jpg" alt="The Northeast at mid zoom: Interstates and railroads between city tiles, ports, universities and the city banners of New York, Philadelphia, Baltimore and Washington"></td>
    <td><img src="docs/images/california.jpg" alt="Central California up close: the snowy Sierra, Central Valley farmland and the coast from San Luis Obispo to Los Angeles"></td>
  </tr>
  <tr>
    <td><img src="docs/images/rockies.jpg" alt="The Rockies and the Colorado Plateau: snow-capped ranges, mesas, the Great Basin, Denver and Salt Lake City"></td>
    <td><img src="docs/images/lens-income.jpg" alt="The income lens: every county coloured by median household income"></td>
  </tr>
</table>

## What's in it

- **The map.** Painted hex terrain: forests, crop patchwork, wooded hills, snowy ranges, Great Basin ranges and
  playas, Colorado Plateau mesas, marsh and suburbs. Coasts and lakes are smoothed. There are rivers and state
  colours. Cities grow from villages into skylines across several hexes. All art is drawn in code.
- **Yields.** The top bar and the city banners show Food, Production, Gold, Science and Culture. Gold is GDP from BEA.
  The others are job counts by industry from the ACS. Click a yield for a report with leaderboards.
- **Tile improvements.** Interstates and major highways, railroads, the principal ports (ranked by tonnage) and the
  busiest airports. Turn them on and off from the **Map** menu.
- **Military.** DoD installations are drawn as forts, one glyph per service, and the largest ranges as restricted
  ground. The Military advisor has troops and defense dollars by state.
- **Wonders.** 52 wonders, each chosen by a published rule: the most-visited national parks, the R1 universities
  with the most R&D, and a set of landmarks.
- **Trade routes.** The largest interstate freight flows between metro areas (FAF5) are drawn as caravan arcs.
- **Lenses.** Colour every county by income, degrees, poverty, growth, broadband, homeownership, land cover, faith,
  wellbeing, disasters, veterans and more. The legend is a histogram you can brush, and it states the caveats.
- **City View.** Click a city:
  - Its **citizens** appear as rows of little figures by occupation, age, commute, education and origin, so
    San Jose's row looks different from Elkhart's.
  - Its **districts** come from real industry specialisation (BLS QCEW location quotients): Campus, Commercial hub,
    Industrial zone, Harbor, Theater square, Aerodrome and others. It gets a city-type badge such as
    "Tech city" or "Motor city".
  - It also shows GDP by industry, the workforce, resource sites, peer cities and the metro's hexes on the map.
- **Advisors.** Docked dashboards for Energy & Resources, Economy, People, Prosperity & Housing, Knowledge, Land,
  Military, Commerce and Culture, each linked both ways with the map. The **Explorer** turns any column of
  states, metros or 3,100+ counties into a table and a scatter plot, and highlights your selection on the map.
- **Sharing and navigation.**
  - Every view has a link (the URL hash holds it), and share images are rendered off-screen.
  - Search with `/`; press `?` for keyboard help.
  - Works on phones.
- **Art gallery** at `/dev/art.html`: every terrain, city, water, icon, banner and map-layer specimen at four zoom
  levels, for working on the art.
- **Trailer maker** at `/dev/trailer.html`: renders a 30-second 1080p MP4 trailer of the map frame by frame,
  entirely in the browser (WebCodecs H.264 and AAC, and a small hand-written MP4 writer, with no tools to install).
  Its soundtrack is an original score synthesised in code with the Web Audio API and timed to the cuts
  (`web/dev/trailer/score.js`). The shots, captions, title and URL are in `web/dev/trailer/storyboard.js`.

## Quick start

You need [uv](https://docs.astral.sh/uv/), which fetches a suitable Python for you (3.11+). Nothing else needs
installing.

```bash
uv run python -m pipeline serve        # http://127.0.0.1:8765
```

The built data (`web/data/`, about 6 MB) is included, so that is all it takes to run it. `web/` is a self-contained
static site that you can upload to any static host (Netlify, S3, GitHub Pages…).

To make a deploy package:

```bash
uv run python -m pipeline package      # → ukciv.zip: one file to upload
```

`ukciv.zip` unzips to a `ukciv/` folder: `web/` without the dev pages, plus `ukciv-source.zip`: this whole project,
minus downloads and caches, which the in-app help links to. This copy is published at
christiandwood.com/experiments/ukciv/. If you publish your own, change that address in `web/index.html` (the
social-card tags) and in `SITE_URL` in `web/js/app/share.js` (printed on share images).

To rebuild the data from the original publishers:

```bash
uv run python -m pipeline all          # download (cached) → process → build web/data/*.json → check
```

The first full run downloads about 500 MB into `data/raw/` (not included in the source zip). Later runs reuse the cache.

## How it works

```
pipeline/
  core/       shared plumbing: cached downloads with a provenance manifest (fetch.py), the Source base class,
              projection (geo.py), hex grid (hexgrid.py), atomic JSON IO (store.py)
  sources/    one module per data source: fetch() raw files, process() → data/interim/<id>.json
  build/      builders that put the sources onto the hex map → web/data/*.json
  check.py    validates web/data against docs/DATA_CONTRACTS.md and prints a data-quality report
tests/        unittest suite (standard library only)
web/
  js/         main.js (app shell), camera, hex grid (mirrors pipeline/core/hexgrid.py),
              render/ (map layers, banners, off-screen snapshots) and render/art/ (all the tile art),
              ui/ (panels, lenses, Almanac, minimap), app/ (app API, search, sharing, URL state),
              ext/ (extensions: City View, Advisors, map layers)
  data/       the generated JSON the browser loads
  dev/        the art gallery
docs/         DATA_CONTRACTS.md: the shape of every web/data file, shared by pipeline and browser
```

The flow is always **source → interim → builder → web/data**:

- **Sources** know nothing about hexes or the UI. Each one turns a publisher's files into tidy JSON. Any `Source`
  subclass with a `SourceInfo` is discovered automatically.
- **Builders** put that data onto the shared 25 km hex grid (an Albers equal-area projection). They declare
  `REQUIRES` and `PRODUCES`, run in dependency order and are skipped when they are up to date. A builder may define
  `check(web_dir)` to add its own lines to the data-quality report.
- **`catalog`** writes `sources.json` from the source registry and the download manifests (URL, sha256, size and
  date of every file). That is the Almanac's bibliography, so provenance stays accurate automatically.
- **`check`** is the gate: every line is PASS, NOTE, WARN or FAIL, and any FAIL exits 1.

The browser side has a small app API (`web/js/app/api.js`, documented in `docs/DATA_CONTRACTS.md`). The City View,
the Advisors and the map layers are all **extensions** built on it, and so can anything you add:
- `registerStaticLayer` draws into the cached map.
- `registerOverlay` draws per frame.
- `registerMode` and `ui.dock` give you a docked screen.
- `addMapToggle` adds a switch to the Map menu.
- `loadData` lazy-loads a data file.
- `setHighlight` links a view to the map.

### Commands

```bash
uv run python -m pipeline list                        # sources and builders (in build order)
uv run python -m pipeline fetch [source …]            # download raw files (cached; --force re-downloads)
uv run python -m pipeline process [source …]          # raw → data/interim/<source>.json
uv run python -m pipeline build [builder …]           # interim → web/data; up-to-date builders are skipped
uv run python -m pipeline build cities --deps         # …also run the builders `cities` depends on
uv run python -m pipeline build --force               # rebuild everything
uv run python -m pipeline check                       # validate web/data + data-quality report (exit 1 on FAIL)
uv run python -m pipeline all [--offline]             # fetch + process + build + check
uv run python -m pipeline serve [--port 8765]         # serve web/
uv run python -m pipeline package                     # usaciv.zip: the site to upload, with the source inside
uv run python -m unittest discover -s tests           # tests
```

`--offline` never touches the network: it uses the newest complete cached release of each source.

### Adding a data source

1. Create `pipeline/sources/<name>.py` with a `Source` subclass. Give it a `SourceInfo` (title, publisher,
   license, description, what it's used for), a `fetch()` that calls `self.download(url, filename)`, and a
   `process()` that returns a dict.
2. Use it from a builder: extend an existing one or add a module to `pipeline/build/` with `REQUIRES`, `PRODUCES`
   and `build()`. A new lens is just another entry in `lenses.json`. Document any new file shape in
   `docs/DATA_CONTRACTS.md`.
3. Run `uv run python -m pipeline fetch <name> && uv run python -m pipeline process <name> && uv run python -m pipeline build --deps <builder> && uv run python -m pipeline check`.

## Data sources

All are public and none needs an API key: 31 sources in all. The Almanac (open it from the top bar) lists the exact
files, URLs, checksums and caveats.

| Source | Publisher | Used for |
|---|---|---|
| Cartographic boundaries 2023, 1:20M | U.S. Census Bureau | Land vs. water, state borders, county lookup |
| Gazetteer 2024 | U.S. Census Bureau | City locations, county land area |
| CBSA delineation files, July 2023 | Census / OMB | Metro member counties, principal cities |
| American Community Survey 1-year (2025) | U.S. Census Bureau | City and state yields and panels, citizens, the national top bar |
| American Community Survey 5-year (2024) | U.S. Census Bureau | County lenses, veterans |
| Population estimates (vintage 2025) | U.S. Census Bureau | Population growth, yearly metro population |
| CAGDP2, GDP by county and industry | Bureau of Economic Analysis | Gold yield (GDP), GDP by industry |
| ETOPO1 via ERDDAP | NOAA NCEI | Relief, hill-shading, ocean depth |
| NLCD 2021 | USGS / MRLC | Land cover |
| Natural Earth 1:50m and 1:10m | Natural Earth | Neighbouring countries, lakes, rivers, roads, railroads |
| EIA-860M generator inventory | Energy Information Administration | Power plants |
| Mine-level coal production | Energy Information Administration | Coal mines |
| Mines data set | Mine Safety and Health Administration | Mine locations, metal mines |
| Tight oil & shale gas plays | Energy Information Administration | Oil and gas resources |
| QCEW annual averages by county | Bureau of Labor Statistics | Districts and city-type badges |
| Principal Ports of the United States | U.S. Army Corps of Engineers | Ports |
| Enplanements, all-cargo data, NASR | Federal Aviation Administration | Airports |
| Freight Analysis Framework FAF5 | FHWA / BTS | Trade routes |
| MIRTA installations and ranges, FY2025 | Department of Defense | Forts, restricted ground |
| Personnel by duty state | Defense Manpower Data Center | Troops by state |
| Defense Spending by State | DoD Office of Local Defense Community Cooperation | Defense dollars by state |
| Park boundaries; Visitor Use Statistics | National Park Service | Park wonders, protected land |
| National Historic Landmarks | National Park Service | Landmark wonders |
| IPEDS directory and enrollment | NCES, Department of Education | Universities |
| HERD Survey | National Science Foundation (NCSES) | Universities ranked by R&D |
| 2020 U.S. Religion Census | ASARB, distributed by ARDA | Faith lenses |
| PLACES county data | CDC | Wellbeing lens |
| Disaster Declarations Summaries | FEMA (OpenFEMA) | Disasters lens |
| Billion-Dollar Weather and Climate Disasters | NOAA NCEI | Billion-dollar disasters by state |

### Reading the map honestly

The map is drawn to be fun, but the numbers are real, so it is worth knowing where the game metaphor stops:

- **Yields are names given to real figures.** Gold is GDP. Food, Production, Science and Culture are job counts by
  industry, counted where people live.
- **Positions are schematic.** Each hex is about 1,600 km² and shows the place it covers. District plaques show
  what a metro specialises in, not where in the metro those jobs are. Roads and rail are generalised line work.
- **Missing data stays missing:** it is null, never 0. Where a publisher suppresses a figure, the map says so or
  marks the estimate (≈).
- **Selections are rules, not opinions.** Wonders, forts and trade routes are picked by rules that are published
  inside the data files and shown in the app.
- **Every lens states its caveat.** For example, the Religion Census counts congregations' adherents, not what
  residents believe, and covers about half the population.

### Credits and terms

The code is MIT-licensed (see [LICENSE](LICENSE)). That licence covers the code only, not the data. Most of the
data comes from U.S. federal agencies and is in the public domain. Natural Earth is public domain. The faith lenses
are figures derived from the 2020 U.S. Religion Census (© 2022 ASARB). They are used under the ARDA usage terms,
which ask for credit to the Association of Statisticians of American Religious Bodies and the Association of
Religion Data Archives. Please keep that credit if you reuse them.

The look is inspired by turn-based 4X strategy games, but every glyph, icon and texture here is original and drawn
in code. This project is not affiliated with or endorsed by any game publisher.

## Ideas

- A county-level elections lens.
- Alaska and Hawaii insets, so the whole country is on the map.
- USDA crops as agricultural resources.
- A county "Specialisation" lens from `districts.json`.
- A time slider: yearly population (2020 onwards) is already in `cities.json`, and BEA has GDP history.

Forks and experiments are welcome.
