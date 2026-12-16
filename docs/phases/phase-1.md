# Phase 1: the reference layer and three cubes

Done on 16 December 2026 (revised_proposal.md, section 12). `config.COMPLETED_PHASE` is 1, so the Phase 1
tests must pass and the Phase 2 tests are expected to fail.

## Exit criteria

| Criterion | Test |
|---|---|
| The fixed population and GDP figures pass | All 13 Phase 1 acceptance questions match the site's figures (`tests/test_acceptance.py`) |
| The consolidation rules reject a bad manifest | Two releases of a restating series, an unknown import, two versions of one release and two editions of a reference series are each rejected; ASHE 2025 with 2026 passes (`tests/test_graph.py`) |
| The two ASHE releases and the GDP revisions behave as §7 says | The latest pay figures are the union of 25 ASHE releases. Each GDP release keeps its own 2023 figure (£2,720,029m and £2,752,164m), and the latest graph takes the newer (`tests/test_graph.py`) |

## What was built

```sh
uv run ukciv-kg fetch     # 45 publisher files, plus gist and a cube.link profile, each pinned by sha256 in releases/
uv run ukciv-kg build     # build/store: 2.76 million quads in 35 graphs, in about 45 seconds
uv run pytest             # 81 passed, 15 expected failures (Phase 2), 5 skipped (no oracle yet)
```

| Series | Kind | Releases | In the graph |
|---|---|---|---|
| `ons_boundaries` | reference (vintage) | 2024-12 | The UK, 4 nations, 12 ITL1 regions, Extra-Regio and 361 districts, with GSS and ITL identifiers, Welsh names, the hierarchy and `owl:sameAs` links |
| `ttwa` | reference (vintage) | 2011 | 228 travel to work areas |
| `ons_mye` | restating | mid-2025 | Population at 30 June, mid-2011 to mid-2025, for the UK, nations, regions and districts: 5,625 observations |
| `ashe` | adding | 2002 to 2026 | Median full-time pay by area of residence: 9,375 observations, from 2008 for districts |
| `ons_gdp` | restating | 1998to2023, 1998to2024 | GDP 1998 to 2024 by area (both releases), and GVA in total and by industry for every district (1998to2024 only): 224,562 observations |

- **Every file the site also fetched is byte-identical to the site's copy:** 17 files, including ASHE 2026,
  the mid-year estimates, both GDP workbooks, the 12 GVA workbooks and the ITL lookup.
- **Every part is validated before loading:**
  - each cube against its own shape
  - the areas against `shapes/reference.ttl`
  - the catalogue against `shapes/catalogue.ttl`
  - the manifests against `shapes/manifest.ttl`.
- **Every version passes Zazuko's `basic-cube-constraint`.**
- **The ontology adds no SemOps check findings to gist's own.**

## Findings

- **Extra-Regio.** The ONS publishes Extra-Regio 2024 as £25,140m. The site's £25,139m is UK GDP less the
  regions' sum. On the published figures, regions plus Extra-Regio are £1m over UK GDP, and the ONS's own "UK
  less Extra-Regio" equals the districts' sum. This corrects a Phase 0 statement; the fixture now tests the
  site's derivation, and the graph keeps the published figure.
- **ASHE back-fill.** On today's district boundaries, Nomis has ASHE district figures only from 2008
  (decision 4).
- **Mid-year estimates.** MYE4 goes back to mid-2011, not mid-2020 as the site's notes say.
- **A duplicate in the ONS lookup.** The ONS's LAD-to-ITL lookup lists North Ayrshire twice (it has two LAU1
  units); the site's code silently takes one row.
- **Withheld GVA.** The six districts whose GVA by industry the ONS withholds have 810 `[c]` cells between them,
  1998 to 2024. Each is `cube:Undefined` with status withheld.
- **Areas outside the reference layer.** Figures for areas not in the reference layer are not loaded, and the
  build says so: counties and metropolitan counties in the mid-year estimates, and Great Britain and England
  and Wales in ASHE.
- **SemOps System.** Five HOLOS findings and one about cube.link's profile are in
  [../semops-findings.md](../semops-findings.md).

## Choices made in Phase 1

- **Cube IRIs.** A version holds one cube for each set of dimensions, `<version>/cube/<kind>`, linked by
  `dct:isVersionOf` to the series-level cube `<series>/cube/<kind>`. The proposal's example made the version
  itself the cube; that doesn't work once a release has several cubes.
- **The latest graph** is computed with one SPARQL CONSTRUCT per cube, newest release first, each giving the
  keys no newer release has, and is bulk-loaded. One rule covers restating, adding and overlapping series.
- **Consolidations** resolve at query time: their imports are the graph list for `default_graph`
  (`build.query_consolidation`). Copying them into graphs of their own would duplicate 1.4 million quads.
- **Consolidation rule 3** ("no two imports give the same observation key") is checked on the catalogue:
  no two imported cubes of the same series-level cube may have overlapping temporal coverage. It is stricter
  than the key rule, and it needs no observation data.
- **Pins.** Publisher files are pinned by sha256 in `releases/`. A changed file is refused, because it is a new
  version to be added deliberately (Phase 3 automates this). gist and cube.link's profile are pinned the same
  way.
- **The site's code.** It is reused for URLs, sheet names, code tables, area-code aliases and its xlsx reader,
  imported from `vendor/ukciv` with bytecode writing off. Fetching and provenance are the graph's own.

## Not done yet

- **Invariants as SHACL-SPARQL** over the latest graph (section 8). The missing-value invariants are tests
  for now; the regional sums are still to do.
- **Not yet in the reference layer:** ITL2 and ITL3 regions, counties, and validity dates and code succession.
- **Earlier GVA by industry:** GVA by industry for the 1998to2023 release, and the subsections and divisions
  the GVA tables also hold.
- **Dumps** (decision 8) and an endpoint.
