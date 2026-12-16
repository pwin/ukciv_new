# Acceptance queries (drafts)

One SPARQL query per acceptance fixture in `../fixtures/site/`. The test harness prepends a `PREFIX` line
for every prefix in `src/ukciv_kg/config.py`, so the queries declare none. The fixture names the query, the
variables that key the answer, and the expected answer (see `src/ukciv_kg/acceptance.py`).

Phase 1 settled the model for the reference layer, the catalogue and the three Phase 1 cubes, and the Phase 1
queries run against the built graph. The Phase 2 queries still record what each question needs; Phase 2 settles
their terms. Every query parses and runs on SemOps HOLOS (`tests/test_queries.py`).

## The model the queries assume

| Term | As built (Phase 1) |
|---|---|
| `ukg:latest` | The current reference layer (LAD December 2024, TTWA 2011), the taxonomy, and for each series-level cube the observations from the newest release that has each key. Queried as `FROM ukg:latest`. |
| `ukg:catalogue` | DCAT 3 and PROV: series, releases, versions, distributions with `spdx:checksum`, fetches and builds. |
| `ukg:ontology`, `ukg:taxonomy` | `ontology/ukciv.ttl` and `ontology/ukciv-taxonomy.ttl`. |
| Area types | `ukv:Country` (the UK), `ukv:Nation`, `ukv:Itl1Region`, `ukv:LocalAuthorityDistrict`, `ukv:TravelToWorkArea`, `ukv:ExtraRegio`. Wales, Scotland and Northern Ireland are both `ukv:Nation` and `ukv:Itl1Region`. Phase 2 adds `ukv:NationalPark`. |
| Area IRIs | `ukd:area/<GSS code>`; Extra-Regio is `ukd:area/TLZ`. |
| Identifiers | `gist:ID`s of a scheme class, text in `gist:uniqueText`: `ukv:GssCode`, `ukv:ItlCode`. Phase 2 adds `ukv:PortCode`, `ukv:IcaoCode`, `ukv:Ukprn`, `ukv:WhsId`, `ukv:SiteItemId`. |
| Observations | `cube:Observation` with `ukv:area` and `ukv:period` (Phase 2 adds `ukv:feature`). |
| Periods | placetime URIs: `year:2024` for a calendar year, `instant:2025-06-30T00:00:00` for mid-year population. |
| Money | Whole pounds (decision 9). The ONS publishes £ million, so the conversion is exact. |
| GDP and GVA | `ukv:gdp` (GDP at current market prices: UK, Extra-Regio, ITL1 regions, districts); `ukv:gva` (GVA at current basic prices: district totals, and by `ukv:industry` for the 18 sections and the subtotals A-E and G-T). Totals carry no `ukv:industry`. |
| Missing values | `""^^cube:Undefined`, always with `ukv:status`: `ukx:status-missing`, `-suppressed`, `-disclosive` (Nomis) or `-withheld` (the ONS's `[c]`). Never 0, never absent. |
| Code list entries | `gist:Category` instances with `skos:notation` (the publisher's code). Phase 2 adds the site's short names. |

`extra_regio_site.rq` computes Extra-Regio as the site does (UK less the regions); `extra_regio_gdp.rq` reads
the ONS's published figure, which is £1m more.
