# ukciv knowledge graph: revised proposal

Draft, 16 December 2026. This revises [initial_proposal.md](initial_proposal.md), which stays as the original brief.

## 1. Summary

The original brief asks for a knowledge graph built from the data behind the ukciv map
(<https://christiandwood.com/experiments/ukciv/>), with these features:

- based on gist 14.1.0, PROV-O and DCAT, using RDF 1.2 where sensible
- releases in versioned named graphs
- consolidations of chosen versions made with `owl:imports`
- a way to update
- SemOps System tooling throughout, and uv to set up the folder.

This revision keeps all of that and makes four changes:

1. **Scope by data type.** The sources hold ten kinds of data, and each gets a pattern. Three of them
   (rasters, line work and live readings) stay out of the graph, except as catalogue entries.
2. **Statistics as cubes.** Figures by area and by feature use Zazuko's Cube Schema
   ([cube.link](https://cube.link/)), in which one SHACL shape describes each cube's structure. gist models
   the things the figures are about: areas, organisations, features and code lists.
3. **Releases and versions follow DCAT 3.** Each source is a dataset series, each release is a dataset, and
   each revision is a version with its own named graph.
   - A "latest" graph is rebuilt after every update.
   - Pinned consolidations remain `owl:imports` manifests. They resolve trivially, because a version's
     graph IRI is its version IRI.
4. **More than a conversion.** The graph also does four things the map does not:
   - keeps the history the site discards
   - records as data the knowledge the site holds in code: caveats, selection rules, derivations and
     crosswalks
   - uses the site's published figures and checks as acceptance tests
   - finds new releases at the publishers rather than following the site.

## 2. Background

### 2.1 The site

ukciv draws the UK as a turn-based strategy map. It is a UK port, made in December 2026, of Andrej
Karpathy's [usaciv](https://karpathy.ai/usaciv), and its code is under the MIT licence. Its pipeline is
standard-library Python, run with uv, in three steps:

1. Each source module downloads a publisher's files and parses them into tidy JSON keyed by GSS code
   (`data/interim/<id>.json`).
2. Builders place that data on an 8 km hex grid.
3. The output goes to `web/data/*.json`, which the browser loads.

A `catalog` step writes `sources.json`, and a `check` step grades the output PASS, NOTE, WARN or FAIL.

The facts that matter for this proposal:

- **Sources.** There are 26 sources, with 387 files totalling 451 MB.
  - `sources.json` gives each file's URL, sha256, size and retrieval time.
  - For each source it gives the publisher, the licence as free text, and a vintage.
  - Only one of the 26 sources has a licence URL.
- **A snapshot, not a series.** Each build uses the latest release of each source.
- **Knowledge held in code.** Much of what the site knows lives in its Python code:
  - 13 lens caveats
  - selection thresholds for wonders and resources
  - the mapping of game "yields" to SIC sections
  - the split of district figures across travel-to-work areas
  - a hand-checked crosswalk of 275 grid units to 119 map items
  - hand-placed ports
  - fixes for changed area codes.
- **Documentation.** `docs/DATA_CONTRACTS.md` in the source zip documents the `web/data` files, but not the
  interim JSON.
- **Still changing.** The README calls the data layer "Phase 1". It was built between 7 and 14 December 2026.

### 2.2 The tooling

SemOps System 0.35.0 covers what the graph needs:

- the HOLOS store, with named graphs (TriG, N-Quads, `Store.load(graph=...)`)
- RDF 1.2 triple terms and annotations
- SPARQL 1.2 query and update
- GeoSPARQL
- RDFS and OWL RL entailment
- SHACL 1.0 and 1.2, including SHACL-SPARQL
- `semops check` (61 ontology quality checks) and `semops diff`
- `holos-server`, which serves placetime URIs described in gist 14.1.0.

From Python, the `semops-system` package gives `so.holos`, `so.shacl`, `so.tarka` and `so.check`.

gist 14.1.0 is bundled byte for byte in `crates/semops-placetime/ontology/gist/`. Decision record 0007
("placetime in gist") is a worked example of a gist extension in Semantic Arts' house style.

One gap: no SemOps engine follows `owl:imports`. The graph layout in §7.3 means none needs to.

## 3. What the graph is for

### 3.1 Aims

- A sound, versioned, queryable record of the figures and features behind the map, each traceable to a
  downloaded file and its checksum.
- The history that the map leaves out.
- The site's built-in knowledge (caveats, rules, derivations, crosswalks) as data.
- A geography backbone and links between sources, both useful beyond ukciv.
- Updates that find and check new releases with little hand work.

### 3.2 Example questions

These are taken from the site's advisors. Each becomes a test with an expected answer (§8).

| Advisor | Example questions |
|---|---|
| Economy | GDP per head by region, 1998 to 2024, from the latest release. Which districts' GDP by industry is withheld, and how was it estimated? |
| People | Population change by district, mid-2021 to mid-2025. Median age by district. |
| Prosperity & Housing | Average house price for a district since 1995. Rent as a share of pay, where both are published. |
| Energy & Resources | Operational capacity by technology and region. REPD projects consented but not built, and how that changed from quarter to quarter. Which stations have metered grid units. |
| Knowledge | Universities ranked by research income from UK research councils, 2024/25. |
| Land | Forest, farmland and built-up shares by district. National parks by area. |
| Commerce | Ports by freight tonnage, 2024 and 2025. Airports by terminal passengers. |
| Culture | World Heritage Sites by nation and year of inscription. |
| Explorer and provenance | Which file, release and build a figure came from. Which caveats apply to it. Which figures changed between two releases. |

### 3.3 Not aims

The graph will not:

- re-implement the map, its hex grid or its art
- store raster or line data as triples
- store live electricity readings.

## 4. Vocabularies and their roles

| Vocabulary | Role |
|---|---|
| gist 14.1.0 | The reference layer: areas (`gist:GovernedGeoRegion`, `gist:isGeoContainedIn`), identifiers (`gist:ID`, `gist:isIdentifiedBy`, `gist:uniqueText`), organisations (`gist:GovernmentOrganization`), features, code lists (`gist:Category`), and points (`gist:GeoPoint` with `geo:asWKT`, as placetime does). |
| Cube Schema (`cube:`, `meta:`) | Observations: `cube:Cube`, `cube:ObservationSet`, `cube:Observation`. Each cube's structure is one SHACL shape (`cube:observationConstraint`), using `cube:KeyDimension` and `cube:MeasureDimension`. `cube:Undefined` marks missing values, `meta:dimensionRelation` links standard errors, and shared dimensions hold areas and codes. |
| DCAT 3 | The catalogue: `dcat:DatasetSeries`, `dcat:Dataset`, `dcat:Distribution`; `dcat:inSeries`, `dcat:prev`, `dcat:last`; `dcat:hasVersion`, `dcat:hasCurrentVersion`, `dcat:previousVersion`; `spdx:checksum`. |
| StatDCAT-AP 3.0.0 (draft) | A few catalogue terms for statistics: `dimension`, `measure`, `attribute`, `statUnitMeasure` and `numSeries`, in `http://data.europa.eu/s1n/`. Also `dqv:hasQualityAnnotation` for caveats. The last final release, 1.0.1 (2019), uses an older namespace, so follow the draft and track it. |
| PROV-O | Fetches, builds, derivations (`prov:wasDerivedFrom`), the agents behind hand-made facts, and superseded versions (`prov:invalidatedAtTime`). |
| RDF 1.2 | Annotations on single statements made by hand or by matching: crosswalk links, hand placements and code aliases. It is not used for release provenance, which named graphs carry. |
| GeoSPARQL | Points and simplified boundaries; point-in-polygon placement. |
| QUDT | Units on measure dimensions, as cube.link expects. |
| ukciv extension | Dimension and measure properties, a few classes, and code lists, written in gist's style: one `skos:prefLabel` and one `skos:definition` each, and gist's split into ontology, taxonomy and data namespaces. Each dimension and measure property is also typed `qb:DimensionProperty` or `qb:MeasureProperty`, so StatDCAT-AP records can point at it. |

Why not the alternatives:

- **gist alone for statistics.** gist has `Magnitude`, `Aspect`, `UnitOfMeasure`, `hasAccuracy` and
  `isCategorizedBy`. Nothing in it ties a value to its reference period or to the release it came from, so
  we would have to invent an observation pattern.
- **RDF Data Cube in full.** It needs a structure definition and component specifications for every dataset,
  `qb:dataSet` on every observation, and normalisation. cube.link gets the same result with one SHACL shape,
  which SemOps validates directly. If a consumer ever needs a Data Cube structure definition, one can be
  generated from the cube.link shape.

## 5. Data types and patterns

"All the data" becomes ten kinds of data, each with its own pattern.

| Type | Examples | Pattern | In the graph? |
|---|---|---|---|
| Figures by area | ASHE, regional GDP, population, UK HPI, rents, unemployment, broadband, deprivation, census industry, BRES | One or more cubes per release version | Yes |
| Registers of features | DUKES, REPD, NSTA fields, DfT ports, CAA airports, HE providers, World Heritage Sites, national parks | gist entities with GeoSPARQL points. Their figures (MW, tonnes, passengers) are cubes keyed by feature | Yes |
| Geographies | LAD December 2024, ITL1, TTWA 2011, BUA 2022, Broad Rental Market Areas, national parks | gist regions with a hierarchy and simplified boundaries | Yes, as the reference layer |
| Lookups and weights | OA and LSOA to TTWA, LAD22 to LAD23, data zone lookups, the TTWA population and job shares | Area-to-area weights as a cube; code succession | Yes |
| Code lists | SIC 2007 sections; the 17 IGBP land-cover classes (from the GIBS colour-map XML); REPD technology and development status; DUKES fuels | `gist:Category` instances in the taxonomy namespace | Yes |
| Rasters | ETOPO 2022, MODIS land cover | None. Only the per-district shares the site already computes go in, as a cube | Aggregates only |
| Line work | Natural Earth roads, railways, rivers, lakes | None. The site itself calls them map art | Catalogue entries only |
| Live feed | Elexon generation by fuel, physical notifications | None. Keep the BM unit list and the crosswalk | Unit list and crosswalk only |
| Hand-made facts | Unit-to-station crosswalk (the site flags "medium" matches), port placements, code aliases, the Scottish rental-area table | Single statements annotated in RDF 1.2 with who, when, method and confidence | Yes |
| External linked data | Wikidata (heritage sites, universities by UKPRN), OurAirports | Links by Wikidata ID or ICAO code; no copying | Links |

## 6. Model

### 6.1 Namespaces

The namespace follows SemOps placetime's pattern on semantechs.co.uk (decision 1, 16 December 2026): one
path segment per kind of term, as gist splits its own, with the project name last.

| Namespace | Prefix | Holds |
|---|---|---|
| `https://www.semantechs.co.uk/ns/ontology/ukciv/` | `ukv:` | Classes, and dimension and measure properties |
| `https://www.semantechs.co.uk/ns/taxonomy/ukciv/` | `ukx:` | Code lists |
| `https://www.semantechs.co.uk/ns/data/ukciv/` | (base) | Series, releases, versions, observations, areas, features |
| `https://www.semantechs.co.uk/ns/shapes/ukciv/` | `uksh:` | SHACL shapes: catalogue, reference, manifest and invariant shapes |
| `https://www.semantechs.co.uk/ns/graph/ukciv/` | | Named graphs that are not version graphs: catalogue, latest, geography vintages |

Making the IRIs resolve can wait until publishing (decision 8).

### 6.2 Reference layer

**Areas**
- One IRI per GSS code:
  - the UK (K02000001), the nations and the English regions (E12…)
  - the districts and the TTWAs
  - built-up areas, rental market areas and national parks.
- The hierarchy runs district, ITL1 region, nation, UK, through `gist:isGeoContainedIn`.
- An English region has two codes, an ITL1 code (TLC to TLN) and a GSS region code (E12…). Both are recorded
  as identifiers of the same region.
- Links to statistics.data.gov.uk and statistics.gov.scot.
- Validity dates.
- Code succession, from the ONS Code History Database. For example, the 2025 Barnsley and Sheffield
  recodes are currently an alias table in the site's `_area_codes.py`.
- Simplified boundaries as `geo:wktLiteral`.
- Each geography vintage (LAD December 2024, TTWA 2011 and so on) has its own versioned graph.

**Weights.** The area-to-area shares form a cube, with from-area, to-area and basis as dimensions and the
share as the measure. They cover district to TTWA (by residents and by workplace jobs), and OA, LSOA and data
zone to TTWA. Any district-level figure can then be rolled up to TTWAs with one query.

**Organisations:** publishers and operators.

**Features**
- DUKES stations, REPD projects, oil and gas fields, ports, airports, HE providers, World Heritage Sites and
  national parks.
- Each keeps the identifiers its sources use: REPD Ref ID, ICAO and IATA codes, UKPRN, Wikidata ID, UNESCO ID
  and BM unit IDs.
- Links across sources:
  - DUKES/REPD rows to BM units, through the crosswalk and the OSUKED Power Station Dictionary
  - CAA to OurAirports by ICAO code, and on to Wikidata
  - HESA providers to Wikidata by UKPRN
  - heritage sites to Wikidata and UNESCO
  - DfT ports to MMO fishing ports.

  Each link records its method and its confidence.
- GeoSPARQL point-in-polygon places each feature in its district, region and TTWA. The same query checks the
  site's own assignments.

**Code lists**
- SIC 2007 sections, the IGBP land-cover classes, REPD technology and development status, DUKES fuels, and
  the four deprivation indices.
- The site's yields, as a scheme mapped to SIC: Food is A; Production is B, C and F; Science is J and M;
  Culture is R; Gold is GDP.

### 6.3 Observations

- **Cubes.** Each version of a release holds one or more cubes, one for each set of dimensions. For example,
  GDP has one cube by area and year, and another for GVA by area, year and industry. A cube's IRI is
  `<version>/cube/<kind>`, and `dct:isVersionOf` links it to the series-level cube `<series>/cube/<kind>`,
  which is what the latest graph and the consolidation rules compare across releases. (The example in §6.7
  makes the version itself the cube, which works only while a version has one cube; Phase 1 uses separate
  cube IRIs.)
- **Key dimensions.** These are the area or feature, the period, and any dimensions the source adds
  (industry, sex, technology and so on).
  - The period is a placetime URI: `http://reference.data.gov.uk/id/year/2024`, `…/id/month/2026-09`, or an
    interval such as `…/id/gregorian-interval/2025-07-01T00:00:00/P1Y` for July 2025 to June 2026.
  - It is the publisher's reference period, which is not always the year in the release's name. ASHE's annual
    pay, for example, covers the tax year to April.
- **Measures** carry QUDT units. A single observation can hold several measures when the source gives them
  together, such as passengers and freight.
- **Missing values** are `cube:Undefined`, with a reason: suppressed, not published for Northern Ireland, or
  withheld. Missing is never written as 0.
- **Quality**
  - The publisher's status flag becomes a dimension.
  - Standard errors link to their measure through `meta:dimensionRelation`.
  - Caveats sit on the measure (`dqv:hasQualityAnnotation` or `skos:scopeNote`).
  - Each measure has a comparability scope. Deprivation indices, for example, compare only within a nation.
  - The site's 13 lens notes and 23 field descriptions are the starting text.

### 6.4 Derived figures

Derived figures are kept apart from published ones, in a graph per build:

- per-head figures and ratios (GDP per head, rent ÷ pay, density)
- district figures split across TTWAs, with largest-remainder rounding so that cities sum exactly to their
  districts
- Scottish council rents, weighted from rental market areas
- estimates for the six districts whose GDP by industry ONS withholds
- land-cover shares from the MODIS samples.

Each one carries:

- `prov:wasDerivedFrom` the observations it used
- the method, as a `prov:Plan` described in the extension
- an `estimated` flag, matching the site's ≈ mark. 217 of the 228 cities have estimated GDP.

Derived figures can be recomputed with SPARQL from the published ones. The site's own numbers are the test
(§8).

### 6.5 Hand-made facts

Statements made by hand or by matching are annotated one by one in RDF 1.2: who made them, when, by what
method and with what confidence. This is where RDF 1.2 earns its place in this graph. See the crosswalk
example below.

### 6.6 Catalogue and provenance

- Each source is a `dcat:DatasetSeries`, each release a `dcat:Dataset`, and each version a `dcat:Dataset`.
- Each downloaded file is a `dcat:Distribution`, carrying the URL, size and sha256 from the fetch
  (`spdx:checksum`).
- A fetch is a `prov:Activity` with its time. A build is a `prov:Activity` that used distributions and
  generated version graphs.
- Licences and attribution statements sit on series and versions (§9).

### 6.7 Example

```trig
PREFIX cube: <https://cube.link/>
PREFIX dcat: <http://www.w3.org/ns/dcat#>
PREFIX dct:  <http://purl.org/dc/terms/>
PREFIX gist: <https://w3id.org/semanticarts/ns/ontology/gist/>
PREFIX owl:  <http://www.w3.org/2002/07/owl#>
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX qudt: <http://qudt.org/schema/qudt/>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX sh:   <http://www.w3.org/ns/shacl#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX spdx: <http://spdx.org/rdf/terms#>
PREFIX xsd:  <http://www.w3.org/2001/XMLSchema#>
PREFIX ukv:  <https://www.semantechs.co.uk/ns/ontology/ukciv/>
PREFIX ukx:  <https://www.semantechs.co.uk/ns/taxonomy/ukciv/>
BASE <https://www.semantechs.co.uk/ns/data/ukciv/>

# Catalogue: one series, one release, one version, one downloaded file
GRAPH <https://www.semantechs.co.uk/ns/graph/ukciv/catalogue> {
  <ashe> a dcat:DatasetSeries ;
    dct:title "ASHE resident analysis: median gross annual pay of full-time employees"@en ;
    dct:publisher <org/ons> ;
    dct:license <http://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/> ;
    ukv:seriesBehaviour ukx:AddingSeries ;
    dcat:last <ashe/2026> .

  <ashe/2026> a dcat:Dataset ;
    dcat:inSeries <ashe> ;
    dcat:prev <ashe/2025> ;
    dcat:hasVersion <ashe/2026/provisional> ;
    dcat:hasCurrentVersion <ashe/2026/provisional> .

  <ashe/2026/provisional> a dcat:Dataset, cube:Cube ;
    dcat:version "provisional" ;
    dcat:distribution <ashe/2026/provisional/file/1> ;
    prov:wasGeneratedBy <build/20261216T093000Z> .

  <ashe/2026/provisional/file/1> a dcat:Distribution ;
    dcat:downloadURL <https://www.nomisweb.co.uk/api/v01/dataset/NM_30_1.data.csv?geography=2092957697TYPE424,2092957697TYPE480,2092957697TYPE499&date=2026&sex=8&item=2&pay=7&measures=20100&select=geography_code,geography_name,obs_value,obs_status> ;
    dcat:byteSize "13851"^^xsd:nonNegativeInteger ;
    spdx:checksum [
      a spdx:Checksum ;
      spdx:algorithm spdx:checksumAlgorithm_sha256 ;
      spdx:checksumValue "4f5822b0add2019a80a7697910b0fa57817e8d2ee31b241b9789a0afe21f3115"^^xsd:hexBinary
    ] .

  <build/20261216T093000Z> a prov:Activity ;
    prov:used <ashe/2026/provisional/file/1> ;
    prov:startedAtTime "2026-12-16T09:30:00Z"^^xsd:dateTime .
}

# The version's own graph: graph IRI = version IRI
GRAPH <ashe/2026/provisional> {
  <ashe/2026/provisional>
    cube:observationConstraint <ashe/2026/provisional/shape> ;
    cube:observationSet <ashe/2026/provisional/observations> .

  <ashe/2026/provisional/observations> a cube:ObservationSet ;
    cube:observation <ashe/2026/provisional/obs/E06000001> .

  <ashe/2026/provisional/obs/E06000001> a cube:Observation ;
    ukv:area <area/E06000001> ;
    ukv:period <http://reference.data.gov.uk/id/year/2026> ;
    ukv:medianGrossAnnualPayFullTime 31500 .             # illustrative value

  <ashe/2026/provisional/shape> a cube:Constraint, sh:NodeShape ;
    sh:closed true ;
    sh:property
      [ sh:path rdf:type ; sh:in ( cube:Observation ) ] ,
      [ a cube:KeyDimension ; sh:path ukv:area ;
        sh:nodeKind sh:IRI ; sh:minCount 1 ; sh:maxCount 1 ] ,
      [ a cube:KeyDimension ; sh:path ukv:period ;
        sh:nodeKind sh:IRI ; sh:minCount 1 ; sh:maxCount 1 ] ,
      [ a cube:MeasureDimension ; sh:path ukv:medianGrossAnnualPayFullTime ;
        qudt:hasUnit <http://qudt.org/vocab/currency/GBP> ;  # confirm the QUDT IRI in Phase 1
        sh:minCount 1 ; sh:maxCount 1 ;
        sh:or ( [ sh:datatype xsd:integer ] [ sh:datatype cube:Undefined ] ) ] .
}

# Reference layer: one district, in the December 2024 geography graph
GRAPH <https://www.semantechs.co.uk/ns/graph/ukciv/geography/lad-2024-12> {
  <area/E06000001> a gist:GovernedGeoRegion ;
    skos:prefLabel "Hartlepool"@en ;
    gist:isIdentifiedBy <area/E06000001/gss> ;
    gist:isGeoContainedIn <area/E12000001> ;          # North East (ITL1 TLC)
    owl:sameAs <http://statistics.data.gov.uk/id/statistical-geography/E06000001> .

  <area/E06000001/gss> a gist:ID ;
    gist:uniqueText "E06000001" ;
    gist:isAllocatedBy <org/ons> .
}

# A hand-made fact, annotated with RDF 1.2
GRAPH <crosswalk/bm-units/2026-12-14> {
  <feature/dukes/heysham-2> ukv:meteredBy <bm-unit/T_HEYM27>
    {| prov:wasAttributedTo <agent/ukciv-author> ;
       ukv:matchConfidence ukx:High ;
       dct:date "2026-12-14"^^xsd:date |} .
}
```

This example was checked with `semops-system` on 16 December 2026. It loads as 80 quads in four named
graphs, and the annotation produces an RDF 1.2 reifier. With `sh:targetClass cube:Observation` added, the
SHACL engine accepts the observation and a `cube:Undefined` value, and rejects a decimal in the integer
measure.

## 7. Releases, versions and named graphs

### 7.1 Terms

| Term | Meaning | DCAT | Example |
|---|---|---|---|
| Series | A source over time | `dcat:DatasetSeries` | ASHE resident analysis |
| Release | One publication in the series | `dcat:Dataset`, `dcat:inSeries` | ASHE 2026 |
| Version | One state of a release; a revision makes a new version | `dcat:Dataset`, `dcat:hasVersion` | ASHE 2026 provisional; later, ASHE 2026 revised |
| Distribution | One downloaded file | `dcat:Distribution` with `spdx:checksum` | The Nomis CSV |

This follows DCAT 3's Example 39, a yearly series with revisions of one year.

### 7.2 How series behave

Releases differ in what they contain, which matters for working out what is "latest". Each series records
its behaviour in the catalogue.

- **Restating.** Each release restates the history, often with revisions.
  - UK HPI: each monthly file holds 152,730 rows for 405 areas, back to April 1968 for nations and regions
    and to 1995 for districts.
  - Regional GDP covers 1998 to 2024, and mid-year population estimates cover 2020 to 2025.
  - REPD and DUKES are each a snapshot of the whole register.
- **Adding.** Each release adds periods.
  - ASHE as fetched: one year per query, from a series Nomis serves for 2002 to 2026.
  - Also model-based unemployment, Connected Nations, and each edition of a deprivation index.
- **Overlapping.** Releases share some periods. The CAA and DfT tables each hold two years, and the MMO
  landings hold five.

### 7.3 Graph layout

- **Version graphs.** There is one named graph per version, and the graph IRI is the version IRI. It holds
  the version's cubes, their shapes and their observations.
- **Reference graphs.** One per geography vintage and one per version of a code list.
- **Derived graphs.** One per build.
- **The catalogue graph:** DCAT, PROV and licences.
- **The latest graph** (§7.5).

### 7.4 Superseded versions

Nothing is deleted. Instead:

- When a revision arrives, the earlier version gets `prov:invalidatedAtTime` and the release's
  `dcat:hasCurrentVersion` moves to the new one.
- When a new release arrives, the series' `dcat:last` moves to it.

Optionally, the graph can also write `schema:expires`, which Zazuko's tools read. Cube Creator marks earlier
versions as expired in the same way.

### 7.5 The latest graph

The latest graph is rebuilt after each update. For each observation key (measure, area or feature, period
and any other dimensions), it holds the value from the newest current version that has that key. The general
rule reduces simply for each kind of series:

- a restating series gives its latest release
- an adding series gives the union of its releases
- an overlapping series takes the newer release for the periods two releases share.

It is built with SPARQL update. The derived figures are then rebuilt from it.

### 7.6 Pinned consolidations

This is the consolidation the original brief asks for. A consolidation is an `owl:Ontology` in its own graph,
with an `owl:versionIRI` and `owl:imports` naming the version IRIs it includes.

Because each version's graph IRI is its version IRI, resolving a consolidation needs no lookup:

- either materialise it into the consolidation's named graph with SPARQL `ADD`
- or pass the list to HOLOS as the default graph at query time (`Store.query(..., default_graph=[...])`).

Phase 1 resolves consolidations at query time: copying one would duplicate over a million quads, and an
`ADD` that large exceeds one HOLOS commit.

SHACL on the manifest checks that:

- every import is a version listed in the catalogue
- no two imported versions give the same observation key
- at most one version of each release is imported
- the licence profile holds (§9).

A natural first consolidation is "as built for the site on 7 December 2026".

## 8. Quality and acceptance tests

**Shapes**
- One constraint shape per cube.
- Shapes for the reference layer.
- Shapes for the catalogue, including required checksums and licences.
- Shapes for consolidation manifests.
- cube.link's own profiles (`basic-cube-constraint`, `standalone-cube-constraint`), run on the SemOps SHACL
  engine. Phase 1 confirms that they run.
- Zazuko's tools add the target for observations at validation time, and we do the same
  (`sh:targetClass cube:Observation`).

**Severities** follow the site's grades: Violation is FAIL, Warning is WARN, Info is NOTE.

**Invariants** carried over from the site's checks, as SHACL-SPARQL:
- missing values are `cube:Undefined`, never 0
- TTWA figures sum exactly to their districts' totals
- districts sum to their region within the ONS rounding of £0.5m per district, and the regions plus
  Extra-Regio sum to UK GDP within rounding. With the ONS's published 2024 figures, the regions plus
  Extra-Regio (£25,140m) are £1m over UK GDP, and the ONS's own "UK less Extra-Regio" (£2,858,866m) equals
  the districts' sum, not the regions' (£2,858,867m). The site derives Extra-Regio as UK less the regions
  (£25,139m), which makes its own figures add up exactly.
- every measure has a caveat wherever the site's lens has one
- Northern Ireland councils have no pay, rent or unemployment values, as the site records.

**Fixed figures**, from the site's README and data:
- UK population, mid-2025: 69,483,939
- UK GDP, 2024: £2,884,006m, of which Extra-Regio is £25.1bn, so regions and districts sum to £2,858.9bn
- 361 districts, 12 ITL1 regions, and 228 TTWAs, of which 147 have 100,000 people or more
- 270 mapped resource items, of 11 types.

**Example questions.** Every question in §3.2 becomes a SPARQL test with an expected answer.

**Ontology checks.** `semops check` runs on the extension ontology with gist loaded.

**Derived figures** must match the site's exactly, for example cities' population and GDP, and rent ÷ pay.

## 9. Licences and attribution

**Licences**
- Each licence text is mapped to an IRI and an attribution statement:
  - OGL v3 for most sources
  - CC BY 4.0 for HESA
  - CC0 for Wikidata
  - public domain for Natural Earth, NOAA and OurAirports
  - NASA open data
  - the NSTA user agreement (non-commercial use only)
  - the CAA's terms (no selling on)
  - the BMRS licence (attribution and a link).
- Series and versions carry `dct:license` and an attribution statement.

**Licence-aware consolidations**
- A licence profile is a SHACL rule on manifests. For example, an "open" profile allows only OGL, CC BY, CC0
  and public domain.
- The open latest graph therefore leaves out the NSTA and CAA graphs.
- The attribution text for any consolidation is generated from the graphs it includes.

**The site's own data.** The site's derived and hand-made data has no stated data licence: the TTWA split,
the port placements, the unit crosswalk and the selection rules. The code is MIT. Ask the site's author before
republishing that data.

## 10. Updates

### 10.1 Finding new releases

| Publisher family | Sources | How |
|---|---|---|
| gov.uk (DESNZ, DfT, MHCLG, MMO) | repd, dukes, dft_ports, mmo_landings, deprivation (England) | The Content API (`https://www.gov.uk/api/content/<path>`) lists the current files on a publication page. Checked for REPD: `/government/publications/renewable-energy-planning-database-quarterly-extract` returns the CSV URL the site uses. |
| Nomis | ashe, unemployment, census_industry, BRES (within ttwa) | Each dataset's list of available dates. Checked for ASHE (NM_30_1): 2002 to 2026. |
| HM Land Registry | uk_hpi | The monthly file is named by month (`Average-prices-YYYY-MM.csv`). |
| ONS Open Geography (ArcGIS) | ons_boundaries, national_parks, ttwa lookups, BUA | Each new vintage is a new service, so search the portal. |
| ONS website | ons_gdp, ons_mye, pipr | The release calendar and dataset pages, confirmed by hand. |
| GitHub | natural_earth, ourairports | Tags and commits. |
| APIs with a period parameter | elexon_units, world_heritage (Wikidata), nsta_fields (by year), landcover (GIBS, by year) | Ask for the new period. |
| Manual | hesa_research (served to browsers only), broadband (Ofcom), caa_airports, devolved deprivation indices, census (one-off), dem (static) | A watch list with expected dates. |

### 10.2 The update flow

1. A watcher proposes a candidate release or revision.
2. Fetch it and record the URL, sha256, size and time, as the site's download manifests do.
3. Parse it, reusing the site's source module where it fits, and map it to a new version graph.
4. Validate it against the cube shapes, the invariants and any fixed figures that apply.
5. Publish it: add the version graph and update the catalogue (`dcat:last`, `dcat:hasCurrentVersion`,
   `prov:invalidatedAtTime`).
6. Rebuild the latest and derived graphs, and re-run the tests.
7. Report new, revised and withdrawn observations against the previous version (by SPARQL), and run
   `semops diff` for any ontology change.

A person approves step 5 until the watchers have proved themselves.

### 10.3 Staleness

Each series records its expected frequency (`dct:accrualPeriodicity`) and its next expected release. A report
flags series that are overdue, and old editions still in use. For example, Northern Ireland's deprivation
index dates from 2017. Scotland's 2026 index is due in January 2027, on 2022 data zones, according to the
site's notes.

### 10.4 The site's sources.json

This becomes a cross-check rather than the driver. Comparing its checksums and vintages with the catalogue
shows where the site and the graph disagree.

## 11. Implementation

### 11.1 Repository

The repository is a uv project in this folder:

```
pyproject.toml, uv.lock   uv; depends on semops-system
ontology/                 the ukciv extension and code lists, in gist style
shapes/                   cube shapes, reference, catalogue, manifest and invariant shapes
sources/                  one module per source: watch(), fetch(), map()
vendor/ukciv/             the site's source modules at a pinned version (MIT)
manifests/                pinned consolidations
tests/                    fixed figures and example questions
```

Raw downloads and the HOLOS store stay out of git. Dumps of each version and consolidation are published as
release assets (§14).

### 11.2 Parsing

The site's 26 source modules, about 3,400 lines of standard-library Python, already parse the spreadsheets,
zips and ArcGIS pages into tidy JSON keyed by GSS code. Reuse them at a pinned version, with
`ukciv-source.zip` identified by its sha256, rather than rewrite them.

Their output keeps only what the map uses. Where the graph needs more, extend or bypass them. Examples are
REPD projects that aren't yet operational, all of DUKES, the HPI history, and other years of ASHE.

Map their output to RDF with Python and SPARQL on `so.holos`. Use tarka for CSV-shaped sources where a TARQL
mapping is simpler. tarka produces RDF 1.1, so a SPARQL 1.2 step adds the annotations.

### 11.3 Serving

`holos-server --placetime` (gist vocabulary) serves the store, with one named graph per version. Dumps are
made for each version and each consolidation.

### 11.4 Size

The latest graph should be in the low millions of triples. Restating monthly series grow fastest:

- a UK HPI release is about 150,000 observations, or roughly a million triples
- keeping every monthly release therefore costs about a million triples a month for HPI alone, and rents
  (PIPR) may be similar.

§14 lists the retention options.

## 12. Phases

Phase 0 was done on 16 December 2026, and so was Phase 1 ([docs/phases/phase-1.md](docs/phases/phase-1.md)). Phase 2 is under way in slices
([docs/phases/phase-2.md](docs/phases/phase-2.md)); the first, 2a, is done.

| Phase | Work | Done when |
|---|---|---|
| 0. Decisions and groundwork | Settle the decisions in §14. Write the fixed figures and example questions as tests, which fail at first. Set up the uv project with `semops-system`. Pin the site's source zip. Ask the site's author about the data licence. | The decisions are recorded and the tests exist. |
| 1. Reference layer and three cubes | Geographies (districts, ITL1, nations, UK, TTWAs) with hierarchy, identifiers and links. Organisations and the code lists needed. Three cubes, one per kind of series: mid-year estimates (restating), ASHE back-filled from 2002 (adding), and regional GDP with two releases (restating, with revisions). The catalogue and provenance, version graphs, the latest graph, one pinned consolidation, and the shapes. | The fixed population and GDP figures pass. The consolidation rules reject a bad manifest. The two ASHE releases and the GDP revisions behave as §7 says. |
| 2. Features, links and the remaining figures | The feature registers, including REPD at every planning status. Cross-source links with method and confidence. GeoSPARQL placement. The crosswalk. Derived figures. The remaining cubes: UK HPI with its full history, rents, unemployment, broadband, the four deprivation indices, census industry and land-cover shares. | Every example question is answered. The derived figures match the site's. |
| 3. Updates and views | Release watchers, the update flow, change reports, staleness reports, licence-aware consolidations and publishing. | A real new release, such as the next monthly UK HPI or the next REPD quarterly extract, goes from detection to the latest graph with no hand edits beyond approval. |
| 4. Optional | Generate the site's `web/data` files and Almanac from the graph. This needs the site's author. | The author agrees, and the site builds from the graph. |

## 13. Risks

| Risk | Mitigation |
|---|---|
| The site's pipeline changes, and its interim JSON is not documented. | Pin a version by checksum. Test the parsed output. Write our own parsers where the site's no longer fit. |
| cube.link is a 2026 draft from one company, and its hierarchies are experimental. | Use only the core. The observations stay plain RDF. A Data Cube structure definition can be generated if needed. Zazuko's LINDAS service uses cube.link at scale. |
| StatDCAT-AP 3.0.0 is still a draft. | Use only a few of its terms, and track the draft. |
| Restating monthly series make storage grow fast. | Choose in Phase 1: keep every release (HOLOS on disk copes with tens of millions of triples), thin to quarterly after a year, or keep the latest release plus annual snapshots. |
| Publishers change spreadsheet layouts. | Parsers fail loudly, and the fixed-figure tests catch silent changes. |
| Some sources are non-commercial or forbid selling on, and the site's derived data has no stated licence. | Licence profiles on consolidations. Ask the site's author. |
| Software outside SemOps has limited RDF 1.2 support. | Keep RDF 1.2 in annotation graphs, and offer RDF 1.1 dumps without them. |
| Boundary reviews and recodes. | Validity dates and code succession in the reference layer, with each geography vintage in its own graph. |
| No SemOps engine follows `owl:imports`. | Because graph IRI = version IRI, resolving a manifest is just reading a list. |

## 14. Decisions needed

1. **The namespace and domain,** and whether the IRIs should resolve. *Decided 16 December 2026:*
   semantechs.co.uk, in SemOps placetime's pattern (§6.1).
2. **Area IRIs:** mint our own and link them to statistics.data.gov.uk and statistics.gov.scot, or reuse those
   IRIs directly.
3. **The site's author:** ask about a licence for the derived and hand-made data, and whether they want
   Phase 4.
4. **How far back to back-fill:** ASHE from 2002, UK HPI districts from 1995 and nations from 1968, GDP for
   all of 1998 to 2024.
5. **Retention** of the monthly releases of restating series (§13).
6. **Non-OGL sources:** whether the default build includes NSTA and CAA.
7. **Zazuko compatibility:** whether to also write schema.org version terms so Zazuko's tools can read the
   graph.
8. **Publishing:** a SPARQL endpoint, file dumps, or both.

## 15. Ideas for later

- Generate the site's `web/data` files and Almanac from the graph, which would give the site a time slider.
  usaciv's own "Ideas" list asks for one. `DATA_CONTRACTS.md` would become SHACL shapes.
- Daily aggregates of the live generation feed, as a cube.
- A standard grid for raster aggregates. SemOps 0.35 added `geof:asDGGS`, in the rHEALPix grid.
- More census topics. The site's notes list qualifications, tenure and health as lenses still wanted.

## Appendix A. Sources

| Source | Publisher | Licence | Type | Series behaviour | Finding releases |
|---|---|---|---|---|---|
| ashe | ONS (Nomis) | OGL v3 | Figures by area | Adding (as fetched) | Nomis dates |
| broadband | Ofcom | OGL | Figures by area | Adding (annual report) | Manual |
| caa_airports | CAA | CAA terms: cite the CAA, no selling on | Figures by feature | Overlapping (two years) | Manual |
| census_industry | ONS, NRS, NISRA, Public Health Scotland | OGL v3 | Figures by area, data zone lookup | One-off per census | None |
| dem | NOAA NCEI | Public domain | Raster | Static | None |
| deprivation | MHCLG, Welsh Government, Scottish Government, NISRA | OGL v3 | Figures by area: four indices that can't be compared | Adding (editions) | gov.uk for England; manual elsewhere |
| dft_ports | DfT | OGL v3 | Register and figures | Overlapping (two years) | gov.uk Content API |
| dukes | DESNZ | OGL v3 | Register | Restating (snapshot) | gov.uk Content API |
| elexon_units | Elexon | BMRS open data licence | Register of BM units; live feed | Restating (snapshot) | API |
| hesa_research | HESA, OfS | CC BY 4.0 | Figures by provider | Adding (academic year) | Manual (served to browsers only) |
| landcover | NASA LP DAAC (via GIBS) | NASA open data | Raster and code list | Adding (yearly) | GIBS time parameter |
| mmo_landings | MMO | OGL v3 | Figures by port | Overlapping (five years) | gov.uk Content API |
| national_parks | ONS | OGL v3 | Geography | Vintages | ONS Open Geography |
| natural_earth | Natural Earth | Public domain | Line work and polygons | Static (pinned to v5.1.2) | GitHub tags |
| natural_earth_roads | Natural Earth | Public domain | Line work | Static (pinned to v5.1.2) | GitHub tags |
| nsta_fields | NSTA | NSTA user agreement: non-commercial use | Register and figures | Adding (year) | ArcGIS query by year |
| ons_boundaries | ONS | OGL v3 | Geography and lookup | Vintages | ONS Open Geography |
| ons_gdp | ONS | OGL v3 | Figures by area | Restating (1998 to 2024) | ONS website |
| ons_mye | ONS, NRS, NISRA | OGL v3 | Figures by area | Restating (2020 to 2025) | ONS website |
| ourairports | OurAirports | Public domain | External register | Restating (regenerated daily) | GitHub commits |
| pipr | ONS (weights: Scottish Government, Public Health Scotland) | OGL v3 | Figures by area; geography for weights | To confirm | ONS website |
| repd | DESNZ | OGL v3 | Register | Restating (quarterly snapshot) | gov.uk Content API (checked) |
| ttwa | ONS, NRS, Public Health Scotland, NISRA; BRES via Nomis | OGL v3 | Geography, lookups, weights, figures | Vintages; BRES adding | ONS Open Geography; Nomis |
| uk_hpi | HM Land Registry, Registers of Scotland, LPS, ONS | OGL v3 | Figures by area | Restating (from 1968; checked) | Monthly file name |
| unemployment | ONS (Nomis) | OGL v3 | Figures by area | Adding (as fetched) | Nomis dates |
| world_heritage | Wikidata | CC0 1.0 | External register | Live | Query |

## Appendix B. Changes from the initial proposal

| Initial proposal | Revised |
|---|---|
| Take all the data | Ten data types, each with a pattern; rasters, line work and live readings stay out of the graph (§5) |
| gist 14.1.0 for the model | gist for the reference layer; Cube Schema for figures (§4, §6) |
| DCAT | DCAT 3 series, releases and versions, with `spdx:checksum`; a few StatDCAT-AP terms (§6.6, §7) |
| PROV-O | Fetches, builds, derivations, hand-made facts and superseded versions (§6) |
| RDF 1.2 where sensible | Annotations on single hand-made or matched statements (§6.5) |
| Releases in named graphs, versioned | One named graph per version; graph IRI = version IRI (§7.3) |
| Consolidations with `owl:imports` | Kept as manifests that resolve without lookup, with rules checked by SHACL, plus an automatic latest graph (§7.5, §7.6) |
| A mechanism for updating | Release watchers per publisher, validation, change and staleness reports (§10) |
| Not in the brief | History and back-fill; acceptance tests from the site's figures and checks; a geography backbone; links across sources; licence-aware views (§3, §8, §9) |

## Appendix C. References

- ukciv: <https://christiandwood.com/experiments/ukciv/>; its sources list,
  <https://christiandwood.com/experiments/ukciv/data/sources.json>; its code,
  <https://christiandwood.com/experiments/ukciv/ukciv-source.zip>
- usaciv: <https://karpathy.ai/usaciv>
- gist 14.1.0: <https://w3id.org/semanticarts/ontology/gistCore14.1.0>, bundled in SemOps System
- SemOps System: <https://github.com/pwin/SemopsSystem>
- DCAT 3: <https://www.w3.org/TR/vocab-dcat-3/>
- PROV-O: <https://www.w3.org/TR/prov-o/>
- Cube Schema: <https://cube.link/>; validation profiles,
  <https://github.com/zazuko/cube-link/tree/main/validation>; Cube Creator,
  <https://github.com/zazuko/cube-creator>
- StatDCAT-AP 3.0.0 (draft): <https://semiceu.github.io/StatDCAT-AP/drafts/3.0.0/>
- RDF Data Cube: <https://www.w3.org/TR/vocab-data-cube/>
- gov.uk Content API: `https://www.gov.uk/api/content/<path>`
- Nomis API: <https://www.nomisweb.co.uk/api/v01/>
