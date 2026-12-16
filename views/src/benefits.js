// What RDF, the ontology and the Cube Schema add, each shown by running something in the browser over only the
// partitions it needs. Every demonstration returns the query it ran (or the shapes it applied) and its result,
// so the claim can be checked on the page.

import { GRAPH, NS, iri, select } from './partitions.js';
import * as q from './queries.js';

const YEAR = 'http://reference.data.gov.uk/id/year/';
const ukd = (local) => NS.ukd + local;
const latestSlice = (parts, kind, period) =>
  parts.slices(ukd(kind), period).filter((p) => p.graph === GRAPH.latest);

async function run(parts, query, files = []) {
  await parts.load(files);
  return { query, rows: select(parts.store, query) };
}

export const DEMOS = [
  {
    id: 'provenance',
    title: 'Every figure leads back to its file',
    claim: 'Click any figure and one query gives the release, the version, the build and the downloaded file, with its URL, size and sha256 (DCAT, PROV and SPDX).',
    contrast: 'In a spreadsheet, provenance is a note on a tab, if anyone wrote one.',
    async run(parts) {
      const pay = await q.cubeStructure(parts, ukd('ashe/cube/pay'));
      const [uk] = (await q.observations(parts, pay, [`${YEAR}2026`])).filter((o) => o.area === ukd('area/K02000001'));
      const { query, rows } = await q.receipt(parts, uk.obs);
      return { query, rows: rows.map(({ value, versionTitle, name, url, bytes, sha, fetched, licence }) =>
        ({ value, versionTitle, name, url, bytes, sha, fetched, licence })) };
    },
  },
  {
    id: 'revisions',
    title: 'Releases sit side by side, so revisions are a query',
    claim: 'Each version is its own named graph, so two releases of regional GDP can be compared directly. Here, how much each region’s 2023 GDP was revised between the 1998 to 2023 and 1998 to 2024 releases.',
    contrast: 'Usually the earlier file has been overwritten, and with it the revision.',
    async run(parts) {
      const older = ukd('ons_gdp/1998to2023/v1');
      const newer = ukd('ons_gdp/1998to2024/v1');
      const files = [older, newer].flatMap((v) => parts.slices(`${v}/cube/gdp`, `${YEAR}2023`));
      await parts.load(parts.graph(GRAPH.latest));
      return run(parts, `SELECT ?name ?earlier ?later ((?later - ?earlier) AS ?revision) WHERE {
  GRAPH ${iri(older)} { ?a ukv:period year:2023 ; ukv:area ?area ; ukv:gdp ?earlier . }
  GRAPH ${iri(newer)} { ?b ukv:period year:2023 ; ukv:area ?area ; ukv:gdp ?later . }
  GRAPH ukg:latest {
    VALUES ?type { ukv:Country ukv:Itl1Region }
    ?area a ?type ; skos:prefLabel ?name . FILTER (LANG(?name) = "en")
  }
} ORDER BY DESC(?revision)`, files);
    },
  },
  {
    id: 'joins',
    title: 'Shared identifiers join publishers without lookup tables',
    claim: 'Regional GDP (ONS regional accounts) and population (ONS, NRS and NISRA mid-year estimates) use the same area IRIs and placetime periods, so GDP per head is one join.',
    contrast: 'Joining the two workbooks needs a code lookup and a rule for matching “2024” to “mid-2024”.',
    async run(parts) {
      const files = [...latestSlice(parts, 'ons_gdp/cube/gdp', `${YEAR}2024`),
        ...latestSlice(parts, 'ons_mye/cube/population', 'http://reference.data.gov.uk/id/gregorian-instant/2024-06-30T00:00:00'),
        ...parts.graph(GRAPH.latest)];
      return run(parts, `SELECT ?name ?gdp ?population (ROUND(?gdp / ?population) AS ?gdpPerHead) WHERE {
  GRAPH ukg:latest {
    ?g ukv:period year:2024 ; ukv:area ?area ; ukv:gdp ?gdp .
    ?p ukv:period <http://reference.data.gov.uk/id/gregorian-instant/2024-06-30T00:00:00> ;
       ukv:area ?area ; ukv:population ?population .
    ?area a ukv:Itl1Region ; skos:prefLabel ?name . FILTER (LANG(?name) = "en")
  }
} ORDER BY DESC(?gdpPerHead)`, files);
    },
  },
  {
    id: 'hierarchy',
    title: 'The geography is data, so totals check against their parts',
    claim: 'Districts are linked to their region with gist:isGeoContainedIn, so one query adds up each region’s districts and compares the sum with the region’s published GDP, allowing the ONS’s rounding of £0.5m a district.',
    contrast: 'The district list for each region would otherwise be hard-coded, and go out of date at the next boundary change.',
    async run(parts) {
      const files = [...latestSlice(parts, 'ons_gdp/cube/gdp', `${YEAR}2024`), ...parts.graph(GRAPH.latest)];
      return run(parts, `SELECT ?name ?published (SUM(?d) AS ?districts) (SUM(?d) - ?published AS ?difference)
       (COUNT(?d) AS ?n) (ABS(SUM(?d) - ?published) <= COUNT(?d) * 500000 AS ?withinRounding) WHERE {
  GRAPH ukg:latest {
    ?r ukv:period year:2024 ; ukv:area ?region ; ukv:gdp ?published .
    ?region a ukv:Itl1Region ; skos:prefLabel ?name . FILTER (LANG(?name) = "en")
    ?district gist:isGeoContainedIn ?region ; a ukv:LocalAuthorityDistrict .
    ?o ukv:area ?district ; ukv:period year:2024 ; ukv:gdp ?d .
  }
} GROUP BY ?name ?published ORDER BY ?name`, files);
    },
  },
  {
    id: 'shapes',
    title: 'The rules travel with the data',
    claim: 'Each cube carries its own SHACL shape (Cube Schema). The browser takes ASHE 2026’s shape from the version graph and validates the observations against it, then again with one figure typed as text, as a spreadsheet import might leave it.',
    contrast: 'Validation rules usually live in the code that loads the data, not with the data.',
    async run(parts, engine) {
      const version = ukd('ashe/2026/provisional');
      const cube = `${version}/cube/pay`;
      await parts.load([...parts.graph(version), ...parts.slices(cube)]);
      const shapes = parts.store.query(`CONSTRUCT { ?s ?p ?o } WHERE { GRAPH ${iri(version)} { ?s ?p ?o FILTER (isBlank(?s) || ?s = ${iri(`${cube}/shape`)}) } }`);
      const data = parts.store.query(`PREFIX ukv: <${NS.ukv}> CONSTRUCT { ?s ?p ?o } WHERE { GRAPH ${iri(version)} { ?s ukv:period ?t ; ?p ?o } }`);
      const target = `${iri(`${cube}/shape`)} <http://www.w3.org/ns/shacl#targetClass> <https://cube.link/Observation>`;
      const nt = (lines) => lines.map((l) => `${l} .\n`).join('');
      const validator = engine.Validator.fromText(nt([...shapes, target]), 'ntriples');
      const check = (lines) => {
        const report = validator.validateText(nt(lines), 'ntriples');
        const first = report.length ? report.results[0] : null;
        const local = (s) => String(s ?? '').split(/[#/]/).pop();
        const out = { conforms: report.conforms, results: report.length,
          finding: first ? `${local(first.component)} on ${local(first.path)}: "${first.value}"` : '' };
        report.free?.();
        return out;
      };
      const i = data.findIndex((l) => l.includes('/medianGrossAnnualPayFullTime>') && l.includes('XMLSchema#integer'));
      const broken = [...data];
      broken[i] = broken[i].replace(/"(\d+)"\^\^<http:\/\/www\.w3\.org\/2001\/XMLSchema#integer>/, (_, n) => `"${Number(n).toLocaleString('en-GB')}"`);
      const rows = [
        { data: `${data.filter((l) => l.endsWith('<https://cube.link/Observation>')).length} observations as published`, ...check(data) },
        { data: 'the same, one figure as text', ...check(broken) },
      ];
      validator.free?.();
      return { query: `# The shape (${shapes.length} triples) from ${version}, plus a target:\n${target} .`, rows };
    },
  },
  {
    id: 'generic',
    title: 'One view works for every cube',
    claim: 'Each cube’s shape names its key dimensions, its measure and the measure’s unit (QUDT), so the missing-values view needs no code for any particular cube.',
    contrast: 'Without the structure as data, each table needs its own parser and its own view.',
    async run(parts) {
      const cubes = await q.latestCubes(parts);
      const rows = [];
      for (const c of cubes) {
        const s = await q.cubeStructure(parts, c.kind);
        rows.push({ cube: c.title, keys: ['area', 'period', ...s.extra.map((e) => e.split('/').pop())].join(', '),
          measure: s.measure.split('/').pop(), unit: s.unit });
      }
      return { query: '# For each cube in the latest graph: its newest version’s shape (cube:KeyDimension, cube:MeasureDimension, qudt:hasUnit)', rows };
    },
  },
  {
    id: 'licences',
    title: 'Licences and attribution are data too',
    claim: 'Every series and version states its licence and the attribution to use, and the catalogue states the licence of ukciv’s own additions, so this page writes its attribution line from the data it loaded.',
    contrast: 'Attribution is usually copied by hand, and is easy to get wrong.',
    async run(parts) {
      await q.loadCore(parts);
      return run(parts, `SELECT ?title ?licence ?attribution WHERE {
  GRAPH ukg:catalogue {
    { ?s a dcat:DatasetSeries ; dct:title ?title ; dct:license ?licence ; ukv:attributionStatement ?attribution }
    UNION
    { ?s a dcat:Catalog ; dct:title ?title ; dct:license ?licence ; dct:rights/skos:prefLabel ?attribution }
  }
} ORDER BY ?title`);
    },
  },
];
