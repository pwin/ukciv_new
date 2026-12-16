# Porting usaciv to the UK

Working notes for turning this fork of Karpathy's usaciv (MIT, imported unchanged from
`karpathy.ai/usaciv/usaciv-source.zip` on 7 Dec 2026) into a UK map. Read `README.md` and
`docs/DATA_CONTRACTS.md` first: the architecture is documented there and we keep it.

## Baseline (Phase 0, verified 7 Dec 2026)

- Python is standard library only, so `uv` is optional: `python3 -m pipeline …` works with Python 3.11+ (3.13 here).
- `python3 -m unittest discover -s tests`: 176 tests, OK.
- `python3 -m pipeline check` on the shipped US data: 51 pass, 1 warn (cities with a yield of exactly 0), 0 fail.
- Served locally, it matches the live site: Miami 6,391,072 people, $575B GDP; national 342M people, $29.3T.
- Not done: a full US rebuild from source (`pipeline all`, about 500 MB of downloads). It isn't needed for the port.

## How it fits together

`source → data/interim/<id>.json → builder → web/data/*.json`. Sources know nothing about hexes; builders put
them on the grid; `catalog` writes `sources.json` (the Almanac) from each source's `SourceInfo` and download
manifest; `check` gates the output.

**The app needs only seven files to boot:** `world`, `cities`, `nation`, `states`, `lenses`, `resources`, `sources`.
Everything else (`counties`, `citizens`, `districts`, `disasters`, `infrastructure`, `military`, `trade`, `wonders`)
is optional: the app and `check` work without them. So Phase 1 is just the first seven.

Build order and inputs (from `python3 -m pipeline list`):

| Builder | US inputs | UK inputs (planned source ids) |
|---|---|---|
| world | census_boundaries, natural_earth, etopo, nlcd | `ons_boundaries` (ITL1 + LAD 2024), natural_earth, `dem` (ETOPO 2022 30″ or OS Terrain 50), `landcover` (ESA WorldCover) |
| cities (+ nation) | census_gazetteer, acs_1yr, acs_5yr, cbsa_delineation, bea_gdp, pep_population | `ttwa_2011` (+ LSOA lookup), `bua_2022` (placement), `census_industry` (E&W, Scotland, NI), `ons_gdp_la`, `bres`, `ons_mye`, `ashe`, `uk_hpi`, `pipr`, `aps` |
| states | census_boundaries, acs_1yr, bea_gdp, pep_population, resources.json | ITL1 aggregates of the same |
| lenses | census_gazetteer, acs_5yr, usrc_2020, cdc_places, fema_declarations | `ons_mye`, Census topic tables (age, birthplace, qualifications, tenure, religion, health, veterans), `ons_wellbeing`, `ofcom_cn`, `uk_hpi`, `ashe` |
| resources | eia_860m, eia_coal, msha_mines, eia_shale_plays | `repd`, `dukes_511`, later `nsta_fields`, `mmo_landings` |

## US hard-coding to change

Most of the ~1,800 US-term hits in `web/js` are labels or the field names `state`, `county`, `fips`. The ones that
matter structurally:

- **Projection.** `pipeline/core/geo.py` `Albers()` defaults are the USGS lower-48 parallels. Use the same class
  with UK parameters (about lat1 50, lat2 58, lat0 54, lon0 -2), which keeps the map equal-area. `AlbersEllipsoid` is
  only for NLCD's raster lookup, so it goes when NLCD goes.
- **Hex size.** `pipeline/build/world.py` `HEX_RADIUS_KM = 25.0` is real kilometres. At 25 km the UK is about 160
  land hexes and London is one or two. **Use about 8 km**. The build gives a 66 × 123 grid with 1,481 UK land hexes (the US map has 10,530). The figure of about 6,500 hexes first given here was a miscount.
  Mirror it in `web/js/hex.js` if anything there is hard-coded (it reads `world.grid`). Rules written for 25 km hexes
  need retuning: relief thresholds (elevation standard deviation inside a hex), the ~2 km land-cover lattice, city
  footprints, and the copy "each hex is about 1,600 km²" in `web/js/ui/pedia.js`.
- **Elevation resolution.** ETOPO1 is sampled every ~9 km, which is coarser than an 8 km hex. Use ETOPO 2022
  (15″/30″) or OS Terrain 50 (GB only; NI then needs ETOPO).
- **Lower-48 filters.** `world.py` `CONUS_EXCLUDE`, `cities.py` `NON_CONUS`, the lower-48 rules in `military.py`,
  `wonders.py`, `states.py`, and `yieldReport.js` (the "Alaska and Hawaii not shown" note). UK equivalent: the Channel
  Islands and Isle of Man are outside UK statistics; Shetland, Orkney, the Hebrides and Scilly are in.
- **Capitals.** `districts.py` state-capital list → London, Edinburgh, Cardiff, Belfast.
- **Money and numbers.** `web/js/format.js` and `web/js/ext/cityView/fmt.js` hard-code `"$"` and `en-US`: switch
  to `"£"` and `en-GB`. DATA_CONTRACTS says money is US dollars: change it to pounds and keep the key names.
- **URL state.** `main.js` `#state=` accepts FIPS codes, postal codes or names: accept ITL1 codes (`TLC`…`TLN`) or names.
- **Site identity.** Per the README: `web/index.html` social tags, `SITE_URL` in `web/js/app/share.js`,
  `web/dev/trailer/storyboard.js`, and `NAME` in `pipeline/package.py`.

**Field names: keep them for Phase 1.** Put ITL1 codes where `fips`/`state` go and LAD codes where `county` goes,
and change only what the user sees. Renaming the schema touches ~40 JS files for no visible gain. Revisit once the
UK data is in.

## Yields (SIC 2007 sections)

| Yield | US (NAICS, ACS C24030) | UK (SIC 2007 sections, Census industry) |
|---|---|---|
| Food | Agriculture, forestry, fishing & hunting | A |
| Production | Manufacturing, construction, mining | B, C, F |
| Gold | GDP (BEA) | GDP, balanced, by LA and industry (ONS) |
| Science | Professional/scientific/technical + information | M + J |
| Culture | Arts, entertainment & recreation | R |

## Cities

The 228 Travel to Work Areas (2011; ONS hasn't replaced them, because Census 2021 commuting was distorted by
lockdown). They are built from LSOAs and don't nest in local authorities. Nomis publishes Census, APS and BRES by
TTWA directly. GDP is apportioned from LA-by-industry GDP with BRES jobs by LSOA and industry (NI by population),
and flagged with the existing `gdp_estimated` field. Each city is placed at the centroid of its TTWA's largest
built-up area.

## Phase 1 order

1. `ons_boundaries` + `dem` + `landcover` + natural_earth → `world` builder with UK projection and 8 km hexes. Get
   a correct-looking empty map first.
2. `ons_mye` + `census_industry` + `ons_gdp_la` → `states` + `nation`.
3. `ttwa_2011` + `bua_2022` + `bres` → `cities` (start with population + yields + GDP; add the housing panel next).
4. `repd` → `resources` (wind, solar, hydro, storage, biomass) + `dukes_511` (gas, nuclear).
5. Lenses one at a time, each with its caveat.
6. Front end: £/en-GB, labels, start view, the Almanac and help copy. Drop US-only advisor panels until their data exists.

## Phase 1 progress (7 Dec 2026)

Done, in commits `a75862d` (world), `f6596e5` (regions, nation, cities), `fc35dae` (resources), `00156c7`
(lenses) and the front-end commit after them.

| Step | Source ids | Result |
|---|---|---|
| 1 world | `ons_boundaries`, `dem`, `landcover`, `natural_earth` | Albers (50°, 58°, 54° N, 2° W), 8 km hexes, 66 × 123 grid, 1,481 UK land hexes |
| 2 regions + nation | `ons_mye`, `ons_gdp`, `census_industry` | 12 ITL1 regions; UK 69,483,939 people (mid-2025), GDP £2,884,006m (2024) |
| 3 cities | `ttwa` (+ the above) | 228 TTWAs; sums equal the district totals exactly |
| 4 resources | `repd`, `dukes` | 206 sites and clusters |
| 5 lenses | `ons_mye`, `ons_gdp`, `unemployment`, `uk_hpi`, `pipr`, `ashe`, `landcover` | density, median age, growth, GDP per head, unemployment, house price, rent and rent ÷ pay (council level; NI has house prices only), forest, farmland, built-up; each has a `note` |
| 6 front end | — | £ and en-GB; regions, travel to work areas and UK comparisons in the panels, reports, City View, search, help and Almanac |

Where the build differs from the plan above:

- **Elevation** is ETOPO 2022 15″ sampled every arc-minute, not OS Terrain 50. One source covers GB and NI alike.
- **Land cover** is MODIS MCD12Q1 2024 (500 m), not ESA WorldCover. Its legend caveats say what 500 m misses.
- **City GDP** is split by BRES 2024 workplace jobs by small area in Great Britain (LSOA 2021, data zone 2011), and
  by population in Northern Ireland, which BRES doesn't cover. It is total employment, not by industry, so a district's
  GDP per job is assumed the same across its TTWAs. (Done after Phase 1; it moved Chester +16% and Newbury −16%, and
  the big cities by under 3%.)
- **Scotland's census industry** comes from Scotland's Census 2022 UV605 by data zone, summed to council areas.
  NISRA's industry division 48 ("wholesale and retail not otherwise specified") is counted in section G.
- **Northern Ireland cities** have no BUA 2022, so they sit on their most built-up hex. Belfast is about one hex
  (8 km) from the city centre.
- **Hydro** comes from DUKES (large hydro of 20 MW or more), because REPD lacks the older Scottish schemes.
- **Biomass** uses REPD (30 MW or more) with a new `r-biomass` icon.
- **Names.** Member districts are called "local authorities" in the UI, because the City View's "districts" are
  industry districts.

Verified (8 Dec 2026): `python3 -m pipeline check` 37 pass, 0 warn, 0 fail. 216 unit tests OK (1 skipped). UK and ITL1
population and GDP equal the ONS tables. City population and GDP sum back to the district totals. London,
Manchester, Glasgow, Cardiff and Belfast are spot-checked by hand. The local preview loads
with no console errors.

### Follow-ups

1. **GDP by industry** (done 8 Dec 2026): `ons_gdp` reads the ONS GVA (balanced) by industry tables for local
   authorities; each district's GDP is split by its GVA mix, and cities take their districts' parts by the same
   BRES job shares as their GDP total (`IndustryGdp` in `pipeline/build/yields.py`). Left: the split uses all jobs,
   not BRES jobs by industry, so a city sharing a district gets that district's industry mix.
2. **Housing and labour panel** (done after Phase 1: sources `ashe`, `uk_hpi`, `pipr`, `unemployment`; builder
   helper `housing.py`). Left: NI council-level pay, rents and unemployment aren't published, so NI cities show
   house prices only. Was: ASHE pay, UK HPI prices, PIPR rents and APS unemployment, which fill
   `median_income`, `home_value`, `median_rent`, `unemployment` and `rent_burden`.
2a. **Local authority table** (done 8 Dec 2026, Phase 2 step 2): `counties.json` from `pipeline/build/counties.py`;
   cities carry `county_shares` and `land_km2` so the browser rolls authority figures up by share.
3. **NI placement**: place NI cities on NISRA settlement centroids.
4. **More lenses**: deprivation and broadband done 8 Dec 2026 (Phase 2 step 3: sources `deprivation`, `broadband`).
   Left: qualifications, tenure, health. SIMD 2026 (due January 2027, on 2022 data zones) will replace SIMD 2020v2.
5. **Advisors** (done 8 Dec 2026, Phase 2 step 1): UK copy and sources; Military, Commerce and Culture are hidden
   (`needs` in `ext/advisors/index.js`) until their data files are built.
6. **Phase 2 layers**: transport done 8 Dec 2026 (Phase 2 step 4: `infrastructure.json` from Natural Earth roads
   and rail, DfT major ports and CAA airports; the Commerce advisor shows ports and airports, the Map menu shows
   only switches whose file is built). Natural Earth was kept over OS Open Roads: at 8 km hexes it reads well, and
   OS Open Roads is GB-only. Wonders done 8 Dec 2026 (Phase 2 step 5: World Heritage Sites from Wikidata,
   national parks from ONS, new castle, standing stones, radio telescope, moorland and Roman wall motifs).
   Universities done 9 Dec 2026 (`hesa_research`: the 10 with the most research grants and contracts income in
   2024/25, HESA Finance Table 5, downloaded by hand and pinned by sha256; positions from Wikidata by UKPRN, kept
   in the source because the Wikidata query service was rate-limiting scripts during an outage). Fishing ports done 8 Dec 2026 (Phase 2 step 6: `mmo_landings`, MMO
   UK Sea Fisheries Statistics 2025 Table 2.13; the 21 UK ports where UK vessels landed £5m or more, placed at
   their towns by hand). Oil and gas fields done 8 Dec 2026 (`nsta_fields`: the 43 offshore fields that produced
   300,000 tonnes or more in 2025, by mass). The NSTA's data is under its own user agreement, not OGL: non-commercial
   use only, with its attribution statement wherever the data shows; Christian approved using it on that basis.
   Left: disasters. Take each layer out of main.js
   `UNBUILT_DATA` when built.
7. **check.py** (done 8 Dec 2026, `65daeff`): the UK wording is in. What's left is US-only and inert: `CONUS_EXCLUDE`
   (US state codes, which UK GSS codes never match) and the "+ DC" label for a states file that has DC.
8. **Site identity** (done 7 Dec 2026): the map lives at christiandwood.com/experiments/ukciv/; `web/index.html`
   has its absolute social-card URLs and `SITE_URL` in `web/js/app/share.js` is set. `og-image.png` is a UK card
   rendered by the share image code.

## Phase 3: live electricity (started 14 Dec 2026)

Christian chose a Cloudflare Pages Function over an hourly snapshot or the browser calling Elexon: the site's rule is
zero external requests from the browser, and its Content-Security-Policy blocks them anyway.

- **Function**: `edge/live.json.js`, packaged to `dist/functions/experiments/ukciv/live.json.js` and copied to the
  site's `functions/` folder; Wrangler compiles it on deploy and routes only `/experiments/ukciv/live.json` to it. It
  asks Elexon's Insights API (public, no key) for the latest FUELINST reading and the physical notifications of the
  mapped units for that settlement period, adds them up per map item, and keeps the answer five minutes at the edge.
  Tests: `node --test edge/live.test.js` (run by `tests/test_edge.py` when Node is installed).
- **Crosswalk**: `pipeline/sources/_bmu_sites.py`, keyed by DUKES or REPD row (`resources.py` now gives each item a
  stable `id` and saves the rows behind it as interim `_resource_members`). `pipeline/build/live.py` checks each unit
  exists in Elexon's list with a fuel type that fits, and writes `live_units.json`.
- **Licence**: Elexon's BMRS open data licence allows any reuse with the statement "Contains BMRS data © Elexon
  Limited copyright and database right [year]" and, where possible, a link to the licence. The function names the
  year of each reading (`credit()`); the unit list's credit names its snapshot's year. The licence is linked
  from the Almanac's Sources page (`license_url` in sources.json) and under the Energy advisor's credit.
- **Front end**: a ring round each power site's icon (output now as a share of the capacity its units stand for,
  capped at the station's nameplate; blue anticlockwise when storage charges), a "Now … MW" line in its tooltip, and "Great Britain's electricity now" in
  the Energy advisor (mix, interconnectors, busiest stations). `main.js` refreshes every five minutes while visible.
- **Preview locally**: `node edge/snapshot.js > web/live.json` (not committed or packaged), then open the map
  with `?live` in the URL: on localhost it asks for live data only then, so the site's Lighthouse run sees no 404.
- **Limits**: physical notifications are what units told the grid they would do, before balancing actions; metered
  output (B1610) follows days later. Northern Ireland is outside Elexon's market. Embedded stations, most solar farms
  among them, have no units.
