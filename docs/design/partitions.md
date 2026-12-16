# Partitions: the graph as static files, loaded on demand in a browser

The question: can the data be partitioned so that it can be stored as files on GitHub and brought into a
browser's triplestore as a view needs it? Yes. `ukciv-kg export` writes it, `views/` uses it, and the tests on
both sides check it.

## The partitions

Every named graph in the store is written as gzipped N-Quads, under `views/public/data/`:

| Graph | Files |
|---|---|
| A graph without observations: ontology, taxonomy, catalogue, manifests, each reference edition | One file, `graphs/catalogue.nq.gz`, `versions/ttwa/2011/v1.nq.gz` |
| A version graph | `structure.nq.gz` (cubes, shapes, observation sets) and one file per cube and period: `versions/ons_gdp/1998to2024/v1/gva-by-industry/year-2024.nq.gz` |
| The latest graph | `structure.nq.gz` (the current reference layer and taxonomy) and one file per series-level cube and period: `graphs/latest/ashe/pay/year-2026.nq.gz` |

One cube and one period per file is the unit because it is what a view asks for: a map or a table of one
period, or a run of periods for one cube. Measured on the Phase 1 store:

- 303 files, 11.5 MB gzipped, holding the store's 2,756,883 quads exactly
- the largest file is 176 KB (GVA by industry for one year, 43,350 quads); it loads into semops-wasm in about
  a quarter of a second
- the releases view needs 2 files (17 KB); the pay matrix across 25 years, 29 files (277 KB); all seven "what
  RDF adds" demonstrations together, 12 files (110 KB).

After Phase 2's slice 2a, with the derived graph and the population and GDP-per-head cubes added, the
export is 434 files and 14.7 MB.

The latest graph repeats observations that are also in the version graphs. Keeping both costs 5.6 MB and
means a browser holds the same graphs as the server, so the same SPARQL runs in both.

## The index

`index.trig` describes every file as a `ukv:Partition` (a `dcat:Distribution`) in the graph
`ukg:partitions`: the graph it holds, its cube and period where it has them, its quad count and size, and two
sha256 checksums, of the file and of its content uncompressed (`ukv:contentChecksum`). Its file IRIs are
relative. A client loads the index with its own URL as the base, so the IRIs become the URLs to fetch,
wherever the files are: beside the page, on GitHub, or on a CDN. A view asks the index with SPARQL which files
it needs; the loader fetches only those, checks each against its checksum, and loads it.

The content checksum is there because some servers, Vite's preview server among them, send `.gz` files with
`Content-Encoding: gzip`. The browser then decompresses them before the page sees them, and only the content
can be checked.

## Stable files

The files are deterministic: lines sorted, gzip without a timestamp, and blank nodes relabelled from their
place in the graph (HOLOS names them afresh on each load). Two builds from the same pinned files give
byte-identical partitions, except the catalogue, which records each build's time, and the index, which lists
the catalogue's checksum. So git stores an unchanged partition once, a new release adds its own files, and a
restating release changes only its own cube's files: the git history of `views/public/data` is the history of
the data.

## Hosting

Measured on 16 December 2026, both of these send `Access-Control-Allow-Origin: *`, so a page on any site can
load the files:

- `https://raw.githubusercontent.com/pwin/ukciv_new/<ref>/views/public/data/index.trig`, cached for five
  minutes. With a commit hash as `<ref>`, the page shows the data exactly as of that commit.
- `https://cdn.jsdelivr.net/gh/pwin/ukciv_new@<ref>/views/public/data/index.trig`, cached for longer.

`npm run build:github` (in `views/`) builds the page to load from the first, so the Semantechs site needs only
the page itself (about 7.5 MB, most of it the engine). `npm run build` copies the files in instead, for a
page that needs nothing else. Any page can also be pointed elsewhere with `?data=<URL of an index.trig>`.

## Limits and next steps

- Restating monthly series, UK HPI above all, will add a few MB a release. If the repository grows too large,
  the same files can go on a `data` branch or in GitHub Pages without changing the page.
- The browser keeps everything it loads in memory. A view of every GVA year would load 27 files and about
  1.2 million quads; the views avoid that by asking for one period at a time.
- A client could keep files in the Cache API keyed by checksum, so a revisit fetches only what changed.
