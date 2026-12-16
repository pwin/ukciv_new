# ukciv views

A page that explores the ukciv knowledge graph in the browser. It loads the graph's partitions
(`public/data`, written by `ukciv-kg export`) into HOLOS, the triplestore in SemOps System, compiled to
WebAssembly (`semops-wasm`), and fetches only the files each view needs. [../docs/design/partitions.md](../docs/design/partitions.md)
explains the partitions.

- **Releases.** Every release of every series over the years it covers, coloured by how the series behaves.
  Click one for its files, sizes and checksums.
- **Missing values.** Every figure of a cube, area by period (or by industry, for one year). Published figures
  are shaded; missing ones are coloured by the reason the graph records. Click a cell for its receipt: the
  release, version, build and files it came from, the file it was loaded from here, and the same figure in
  every other release.
- **What RDF adds.** Seven demonstrations, each run in the page: provenance, revisions, joins across
  publishers, totals checked against the geography, SHACL shapes travelling with the data, one view for every
  cube, and licences as data.

## Run it locally

Node 22 or later.

```sh
npm install
npm test            # the views' queries over the partitions, on semops-wasm-node
npm run dev         # http://localhost:5173
npm run smoke       # build, then click through every view in headless Edge or Chrome; screenshots in smoke/
```

After a new build of the graph, run `uv run ukciv-kg export` in the repository root first.

## Put it on the Semantechs site

```sh
npm run site              # the page only; it loads the data from GitHub (raw.githubusercontent.com, main)
npm run site:with-data    # the page and the data, about 20 MB
```

Both build, then copy `dist/` into `../../semantechs/ukciv`, emptying it first. The script refuses any target
that isn't a folder called `ukciv` in a site root, as RelFinder's does. `.env.github` sets where the page looks
for its data; `?data=<URL of an index.trig>` overrides it on any copy of the page.

## Licences

The code is MIT OR Apache-2.0, like the rest of the repository. The Semantechs emblem is a mark, not covered
by those licences. The data the page loads keeps its own licences: the figures are under the Open Government
Licence v3.0, and ukciv's additions under CC BY 4.0. The page shows the attribution from the data.
