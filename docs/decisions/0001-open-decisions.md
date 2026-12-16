# 0001. Decisions open at the start of Phase 0

Status: open, 16 December 2026. Decision 1 was made the same day; Phase 1 went ahead on the recommendations
for decisions 2, 4 and 9, which are still open for confirmation. Each decision has a recommendation. Record the choice here, with its date,
when it is made. Decisions 1 and 3 are needed before Phase 1 starts. The others can be made during Phase 1.

The list comes from `revised_proposal.md` §14, plus decisions 9 and 10, which arose while setting up the
project and writing the Phase 0 tests.

| # | Decision | Recommendation | Status |
|---|---|---|---|
| 1 | Namespace and domain | Follow SemOps placetime's pattern (decision 0007 there): `https://www.semantechs.co.uk/ns/ontology/ukciv/`, `…/ns/taxonomy/ukciv/`, `…/ns/data/ukciv/`, `…/ns/shapes/ukciv/` (as placetime has `…/ns/shapes/placetime/`), plus `…/ns/graph/ukciv/` for graphs. Resolving IRIs can wait until publishing (decision 8). | **Decided** 16 December 2026: as recommended. |
| 2 | Area IRIs: our own, or the ONS and statistics.gov.scot IRIs | Mint our own, linked with `owl:sameAs`. Our descriptions are versioned (validity dates, a graph per geography vintage), and we can't rely on third-party IRIs resolving. | Applied in Phase 1 as recommended: `ukd:area/<GSS code>`, with `owl:sameAs` the statistics.data.gov.uk IRI. Open for confirmation. |
| 3 | Contact the site's author | Yes, now. A draft message is in `docs/outreach/site-author.md`. The answer decides whether the derived and hand-made data can be republished, and whether Phase 4 happens. | Open |
| 4 | How far back to back-fill | ASHE 2002 to 2026 from Nomis (cheap: the same query with other dates). The restating sources already carry their history in each file: GDP 1998 to 2024, mid-year estimates 2011 to 2025, UK HPI from 1968 for nations and from 1995 for districts. Of earlier releases, load only the previous GDP release, to test revisions in Phase 1. | Applied in Phase 1, with a correction: on today's district boundaries Nomis has ASHE district figures from 2008 only (2002 to 2007 are all "missing"), so districts go back to 2008, and regions and nations to 2002. GDP: releases 1998 to 2023 and 1998 to 2024. MYE4 covers mid-2011 to mid-2025, not mid-2020. Open for confirmation. |
| 5 | Retention of monthly releases of restating series (UK HPI, rents) | Keep every release until the store passes about 50 million triples, then thin to one release a quarter for anything older than a year. Each UK HPI release is about 150,000 observations. | Open |
| 6 | Whether the default build includes the non-OGL sources (NSTA, CAA) | Include them in the full build, and make the "open" licence profile the default for anything published. | Open |
| 7 | Whether to also write schema.org version terms for Zazuko's tools | Not now. Add `schema:hasPart`, `schema:version` and `schema:expires` only if a Zazuko tool is going to read the graph. | Open. Phase 1 ran Zazuko's profiles on SemOps: every version passes `basic-cube-constraint`; `standalone-cube-constraint` asks for the schema.org metadata this decision is about, plus `cube:observedBy` on every observation and `schema:name` on every property shape. |
| 8 | Publishing: endpoint, dumps or both | Dumps first (TriG for each version, N-Quads for the latest and each consolidation). Add a `holos-server` endpoint in Phase 3. | Open |
| 9 | Money units | Whole pounds with a GBP unit, as the site holds them. The ONS publishes £ million, so the conversion is exact. The acceptance queries already assume whole pounds. | Applied in Phase 1 as recommended. Open for confirmation. |
| 10 | The project's own licence | MIT OR Apache-2.0, as SemOps System uses. This covers the code, ontology and shapes, not the data. | Decided 16 December 2026: each part follows what it is built on. The code is MIT OR Apache-2.0, like SemOps System. The ontology, taxonomy, shapes and manifests are CC BY 4.0, like gist. The figures keep their publishers' licences (OGL v3 so far), and ukciv's own additions to the data are CC BY 4.0. README.md, "Licences", has the table. |

## Findings from Phase 0 that bear on these

- **The pin holds.** The live `ukciv-source.zip` still matches the pinned sha256 (`638e47d6…`, retrieved 15
  December 2026). The `sources.json` inside it is byte-identical to the live one.
- **GDP sums need a rounding tolerance.** The site's districts sum to £2,858,866m, while its regions sum to
  £2,858,867m. The ONS rounds each figure to £1m, so the invariant "districts sum to their region" must
  allow £0.5m per district. *Corrected in Phase 1:* the ONS publishes Extra-Regio 2024 as £25,140m, and its
  own "UK less Extra-Regio" (£2,858,866m) equals the districts' sum. The site's Extra-Regio (£25,139m) is
  derived as UK less the regions, so "regions plus Extra-Regio equals UK GDP" is exact only on the site's
  figures; on the published ones it is £1m over. The graph holds the published figure.
- **One World Heritage Site is not mapped.** The site's code lists 31 World Heritage Sites, but `wonders.json`
  maps 30. The missing one is UNESCO 1613, The Great Spa Towns of Europe (2021), whose UK part is Bath,
  already mapped as the City of Bath. This is a question for the site's author (decision 3).
