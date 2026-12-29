# Phase 2: features, links and the remaining figures

Started on 16 December 2026 (revised_proposal.md, section 12). Phase 2 is done when every example question
in section 3.2 is answered and the derived figures match the site's. It is large, so it goes in slices; each
slice ends with its acceptance questions passing and is squash-merged into `main` on its own. A question that
passes before the phase is complete goes in `config.AHEAD`, so it must keep passing.

## Slices

| Slice | Work | Acceptance questions |
|---|---|---|
| **2a. Population detail and derived figures** | MYE2 (population by single year of age) and MYE5 (land area). The ONS's own GDP per head (Table 7). The derived graph `ukg:derived`, with a PROV plan for each method: GDP per head, population growth, median age and density, by the site's methods. Each cube records the files it was made from. The two Phase 1 questions left: GDP per head by region 1998 to 2024, and figures that changed between two releases. | `district_gdp_per_head`, `district_growth`, `district_median_age`, `region_gdp_per_head_series`, `changes_between_releases` |
| **2b. Housing and labour** | UK HPI with its full history (restating, monthly), private rents (PIPR) with Scotland's rental-area weighting, unemployment (model-based estimates and the APS). Rent ÷ pay. Release dates in the catalogue. | `district_house_price`, `district_rent_burden`, `house_price_history` |
| **2c. More figures by area, and caveats** | Gigabit broadband (Ofcom), the four deprivation indices, census industry (residents in work by SIC section). Each measure's caveat and comparability scope; the site's 13 lens notes. | `lens_caveats` |
| **2d. Cities** | The weights cube (output areas, data zones and small areas to TTWAs; BRES jobs), city figures with largest-remainder rounding, and simplified boundaries as `geo:wktLiteral`. | `count_ttwa_metro` |
| **2e. Features and links** | World Heritage Sites, national parks, universities (HESA), ports (DfT), airports (CAA), fishing ports (MMO), as gist features with GeoSPARQL points, placed in their districts; links to Wikidata, OurAirports and UNESCO with method and confidence. Needs decision 6 (NSTA and CAA). | `world_heritage`, `national_parks`, `top_universities`, `port_tonnage`, `airport_passengers` |
| **2f. Energy** | REPD at every planning status, DUKES, NSTA fields, BM units, and the unit crosswalk as RDF 1.2 annotated statements; the site's selection rules. | `metered_items`, `mapped_resources`, `operational_capacity` |
| **2g. Land cover** | The per-district MODIS shares as a cube (aggregates only). | `district_land_cover` |

## Progress

### 2a. Population detail and derived figures: done

All five of its acceptance questions pass. The three Phase 2 ones are in `config.AHEAD`, and the two left from
Phase 1 now pass as Phase 1 questions. `uv run pytest` gives 130 passed: the 12 other Phase 2 questions and a
SemOps canary are expected failures, and 3 questions wait for sources not yet pinned.

**Built:**
- **Mid-year estimates:** four cubes from the one workbook. The totals (MYE4); the latest year by single year
  of age (MYE2, 91 age groups as `ukx:age-0` to `ukx:age-90-and-over`); land area in km² (MYE5); and the ONS's
  own density for every year (MYE5), loaded rather than derived.
- **Regional GDP:** the ONS's GDP per head (Table 7) in both releases, for the UK, the regions and every
  district. Northern Ireland's 2023 figures in the older release are `[u]`, "suppressed due to uncertainty"
  because NI's population estimates weren't out; they are `cube:Undefined` with status suppressed.
  Extra-Regio's `[z]` (not applicable) is left out.
- **The derived graph `ukg:derived`:** GDP per head over the latest population estimates (375 areas,
  2011 to 2024), growth from mid-2021 to mid-2025, and median age at mid-2025. Each derived observation links
  to the published observations it came from. Each cube has a `prov:Plan` with a definition and the SPARQL
  that selects its inputs, and the activity that ran it. Growth and median age run the site's own functions
  (`rate()` and `median_age()`); GDP per head repeats the site's one-line calculation.
- **The catalogue** records, for every cube, the files it was made from (`prov:wasDerivedFrom`), and its
  shape requires it. The browser's receipts now list a cube's own files: 12 workbooks for GVA by industry, 2
  for GDP.
- The partitions grew to 434 files and 14.7 MB.

**Findings:**
- **The site's median ages leave out everyone aged 90 and over.** Its code reads MYE2's oldest column as
  "90+"; the workbook says "90 and over", so those residents count as 0. Every district's figure is 0.1 to
  0.8 years low. The graph has the correct median. The acceptance question now uses the full distribution,
  `tests/test_oracle.py` records the site's discrepancy, and the outreach draft reports it.
- **HOLOS 0.35 returns empty aggregates over a join under `FROM`.** This gives wrong answers with no error;
  two Phase 1 queries passed only because they had a `FILTER NOT EXISTS`. Aggregating queries now use
  `GRAPH`, a test enforces that, and a strict expected failure flags the fix
  (`docs/semops-findings.md`, item 6). Fixed in SemOps System 0.37.1, after this phase.
- **The City of London's population rose 80% from mid-2021 to mid-2025**, beyond the site's 25% sanity limit,
  so its growth is "not derived", as on the site.
- **Every figure for the UK, Extra-Regio and the regions changed between the two GDP releases:** all 364 of
  them, for 1998 to 2023.

**Choices:**
- **Derived figures are kept out of the latest graph,** which holds published figures only. A query names
  `GRAPH ukg:derived`. GDP per head exists both as the ONS published it and as the site derives it; the two
  differ when population estimates have been revised since the GDP release.
- **A total carries no breakdown dimension.** The totals and the age groups share `ukv:population`, as the
  GVA total and GVA by industry share `ukv:gva`, so a query for a total excludes `ukv:ageGroup`. Derivations
  choose their inputs by the cube's observation set instead, which needs no such filter.
- **Derivation queries read the latest graph with `FROM` and don't aggregate.** That's several times faster
  than `GRAPH` in HOLOS 0.35, and aggregating under `FROM` is the bug above.

**Not done:** release dates in the catalogue (moved to 2b); the latest graph now takes about 48 seconds of the
build, up from 26, and may want batching by cube.
