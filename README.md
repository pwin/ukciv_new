# ukciv knowledge graph

The data behind the [ukciv map](https://christiandwood.com/experiments/ukciv/) as a versioned knowledge
graph. It's built on gist 14.1.0, Zazuko's Cube Schema, DCAT 3 and PROV-O, and uses SemOps System for
loading, querying and validation. Every figure traces back to a downloaded file and its checksum. Each
release of each source lives in its own named graph, and the graph keeps the history the map leaves out.

- [revised_proposal.md](revised_proposal.md): the design and the plan. It revises
  [initial_proposal.md](initial_proposal.md).
- [docs/decisions/](docs/decisions/): decisions, open and made.
- [docs/outreach/](docs/outreach/): drafts of messages to people outside the project.

## Status

**Phase 1 (the reference layer and three cubes) is done**; see
[docs/phases/phase-1.md](docs/phases/phase-1.md). The graph holds:

- the UK's districts, ITL1 regions, nations and travel to work areas
- the mid-year population estimates
- ASHE pay from 2002 to 2026
- regional GDP in two releases, with GVA by industry.

Each file behind these is pinned by sha256. All 13 Phase 1 acceptance questions give the site's figures.
Phase 2 adds the feature registers, the links across sources and the remaining figures, a slice at a time
([docs/phases/phase-2.md](docs/phases/phase-2.md)). Slice 2a is done: population by age, land area and density,
the ONS's GDP per head, and a graph of derived figures (GDP per head, growth, median age), each with its
method and inputs. Decisions 1 and 10
are made, and Phase 1 went ahead on the recommendations for decisions 2, 4 and 9
([docs/decisions/0001-open-decisions.md](docs/decisions/0001-open-decisions.md)).

**In a browser:** the graph is also exported as a few hundred static files that a page loads as it needs them, into
SemOps System's triplestore running in the browser ([docs/design/partitions.md](docs/design/partitions.md)).
[views/](views/README.md) is that page: every release, where figures are missing and why, a receipt for every
figure, and seven demonstrations of what RDF adds.

## Setup

You need [uv](https://docs.astral.sh/uv/), which installs Python 3.13 and `semops-system` for you.

```sh
uv sync                          # create .venv with semops-system and pytest
uv run ukciv-kg fetch            # download the publishers' files (about 20 MB) and check them against their pins
uv run ukciv-kg build            # build the store in build/store (under a minute)
uv run pytest                    # the test suite (the graph tests need the store)
uv run ukciv-kg status           # namespace, completed phase, pin, store
```

## Commands

```sh
uv run ukciv-kg fetch [series]   # download each series' files; a file that no longer matches its pin is refused
uv run ukciv-kg build            # every pinned version -> validated graphs -> catalogue -> latest graph
uv run ukciv-kg vendor fetch     # download the pinned ukciv-source.zip, check its sha256, extract vendor/ukciv
uv run ukciv-kg vendor verify    # check vendor/ukciv against the pin and its file record
uv run ukciv-kg oracle           # rebuild the expected answers (tests/fixtures/site) from the site's data
uv run ukciv-kg oracle --check   # report fixtures that are out of date
uv run ukciv-kg export           # partition the store into views/public/data for loading on demand in a browser
```

## Layout

```
src/ukciv_kg/        the package
  config.py          paths, namespaces (https://www.semantechs.co.uk/ns/…/ukciv/), completed phase
  sources/           one module per series: its releases, versions and files, and how they map to RDF
  fetch.py           downloads pinned by sha256 (releases/<series>.json)
  site.py            the site's pipeline code, imported for its URLs, tables and xlsx reader
  cube.py            cube.link cubes: observations and one SHACL shape per cube
  catalogue.py       DCAT 3 series, releases, versions and distributions, with PROV
  latest.py          the latest graph, computed with SPARQL
  derive.py          the derived figures, by the site's methods, with their provenance
  build.py           the whole build, and consolidations resolved at query time
  validate.py        SHACL with SemOps, graded FAIL, WARN, NOTE as the site's checks are
  vendor.py          pins and extracts the site's code
  oracle.py          the acceptance questions and their expected answers, from the site's data
  acceptance.py      compares query results with expected answers
  graph.py           opens the HOLOS store and runs queries with the project's prefixes
  export.py          writes the store as partitions with an RDF index (docs/design/partitions.md)
ontology/            the ukciv extension of gist 14.1.0, and its code lists
shapes/              catalogue, reference-layer and consolidation-manifest shapes
manifests/           pinned consolidations (owl:imports of version IRIs)
releases/            the pins: every publisher file's URL, sha256, size and retrieval time
tests/
  queries/           one SPARQL query per acceptance question (see its README)
  fixtures/site/     expected answers, generated by `ukciv-kg oracle`
  test_acceptance.py the graph against the site's answers
  test_graph.py      revisions, series behaviours, missing values, the catalogue, consolidations
  test_export.py     the committed partitions match the store
  test_*.py          the pin, the fixtures, the comparator, query parsing, the harness, the ontology
views/               the browser page (see its README); public/data holds the partitions (in git)
vendor/ukciv/        the site's code and built data at the pinned version (MIT; see vendor/README.md)
docs/                decisions, design notes, phase notes, outreach drafts, SemOps findings
data/                downloads (not in git)
build/               the store (not in git)
```

## How the acceptance tests work

The site's own published data is the oracle: the graph must give the figures the map shows.
`src/ukciv_kg/oracle.py` lists 33 questions, taken from the fixed figures and the site's advisors. Each one
names the phase whose graph should answer it, a SPARQL query, and where its answer lies in the site's data.
`uv run ukciv-kg oracle` writes 28 of them as fixtures. The other five have no answer in the site's data,
so their answers will come from publishers' files when those are pinned; until then they're skipped.

A test marked for a phase later than `COMPLETED_PHASE` (in `config.py`) is expected to fail, and an
unexpected pass counts as a failure. Finishing a phase therefore means raising that number, after which its
tests must pass. A missing figure must be present in the graph as
`cube:Undefined`: never 0, and never left out.

## Licences

Each part follows the licence of what it is built on (decision 10).

| Part | Licence | Why |
|---|---|---|
| The code: `src/`, `tests/` and the scripts | MIT OR Apache-2.0, at your option ([LICENSE-MIT](LICENSE-MIT), [LICENSE-APACHE](LICENSE-APACHE)) | The same as SemOps System, which it runs on |
| The ontology, taxonomy, shapes and manifests: `ontology/`, `shapes/`, `manifests/` | CC BY 4.0 ([LICENSE-CC-BY-4.0](LICENSE-CC-BY-4.0)) | The same as gist, which the ontology extends. The ontology and taxonomy also say so with `gist:license`, as gist does |
| The page in `views/` | MIT OR Apache-2.0 | Like the code. The Semantechs emblem it shows is a mark, not covered by these licences |
| The site's code and data in `vendor/ukciv/` | MIT, copyright Andrej Karpathy ([vendor/ukciv/LICENSE](vendor/ukciv/LICENSE)) | Kept as published in the site's source zip. The test fixtures in `tests/fixtures/site/` are extracts of its data |
| The figures in the graph | Each publisher's licence, with its attribution statement | Recorded on every series and version in the catalogue (`dct:license`, `ukv:attributionStatement`). Every source so far is under the Open Government Licence v3.0 |
| ukciv's own additions to the data: identifiers, the catalogue, cube structures, the latest graph's choices and derived figures | CC BY 4.0 | Compatible with OGL v3. The catalogue's `dcat:Catalog` carries this licence |

The partitions in `views/public/data` are this data, under the same terms. Republishing the data needs both attributions: ukciv's, and the statement of each series it includes. Sources
that the proposal adds later under other terms (NSTA's non-commercial use only, the CAA's no selling on) stay
out of anything published under the "open" licence profile (decision 6). The site's own derived and hand-made
data (the TTWA split, port placements, the unit crosswalk) has no stated data licence yet (decision 3), so the
graph does not republish it.
