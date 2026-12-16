# Acceptance queries (drafts)

One SPARQL query per acceptance fixture in `../fixtures/site/`. The test harness prepends a `PREFIX` line
for every prefix in `src/ukciv_kg/config.py`, so the queries declare none. The fixture names the query, the
variables that key the answer, and the expected answer (see `src/ukciv_kg/acceptance.py`).

The queries are written against the model sketched in `revised_proposal.md`. Phase 1 settles the model
and updates these queries with it. Until then, they record what each question needs from the graph. Every
query already parses on SemOps HOLOS (`tests/test_queries.py`).

## Assumptions to settle in Phase 1

| Assumption | Used as |
|---|---|
| `ukg:latest` holds the current reference layer, the latest observations and the derived figures | `FROM ukg:latest` |
| `ukg:catalogue` holds DCAT and PROV; `ukg:ontology` holds the extension ontology and measure metadata | `FROM ukg:catalogue`, `FROM ukg:ontology` |
| Area types | `ukv:Country` (the UK), `ukv:Nation`, `ukv:Itl1Region`, `ukv:LocalAuthorityDistrict`, `ukv:TravelToWorkArea`, `ukv:ExtraRegio`, `ukv:NationalPark` |
| Identifiers are `gist:ID`s of a scheme class, with the text in `gist:uniqueText` | `ukv:GssCode`, `ukv:ItlCode`, `ukv:PortCode`, `ukv:IcaoCode`, `ukv:Ukprn`, `ukv:WhsId`, `ukv:SiteItemId` (the map's own ids, kept for cross-checking) |
| Observations | `cube:Observation` with `ukv:area` (or `ukv:feature`) and `ukv:period` |
| Periods | placetime URIs: `year:2024`, `month:2026-09`, `instant:2025-06-30T00:00:00`, `interval:2021-06-30T00:00:00/P4Y` |
| Money | whole pounds, as the site holds it (the ONS publishes £ million) |
| Totals and breakdowns share a measure | GDP is `ukv:gdp`; a breakdown adds `ukv:industry`, so totals filter on `FILTER NOT EXISTS { ?obs ukv:industry [] }` |
| Status of a value | `ukv:status`, for example `ukx:status-withheld` |
| Code list entries carry the site's short names | `skos:notation`, for example "forest", "research_councils", "nuclear" |
