// The views' questions, in SPARQL. Each function says which partitions it needs and loads them first, so a
// view never queries data that isn't there. The same functions run in the browser and in the Node tests.
//
// Patterns inside GRAPH are written selective-first: HOLOS 0.35 evaluates them in the order written.

import { GRAPH, iri, select } from './partitions.js';

/** The catalogue and the code lists: what every view starts from. */
export async function loadCore(parts) {
  await parts.load([...parts.graph(GRAPH.catalogue), ...parts.graph(GRAPH.taxonomy)]);
}

/** Every release of every series, with each cube its current version holds and that cube's coverage. */
export async function timeline(parts) {
  await loadCore(parts);
  return select(parts.store, `
    SELECT ?series ?seriesTitle ?behaviour ?behaviourLabel ?release ?releaseTitle ?version ?versionLabel
           ?cube ?kind ?kindTitle ?start ?end ?count ?attribution
    WHERE {
      GRAPH ukg:catalogue {
        ?series a dcat:DatasetSeries ; dct:title ?seriesTitle ; ukv:seriesBehaviour ?behaviour ;
                ukv:attributionStatement ?attribution .
        ?release dcat:inSeries ?series ; dct:title ?releaseTitle ; dcat:hasCurrentVersion ?version .
        ?version dcat:version ?versionLabel .
        OPTIONAL {
          ?version dct:hasPart ?cube .
          ?cube dct:isVersionOf ?kind ; ukv:observationCount ?count ; dct:temporal ?t .
          ?t dcat:startDate ?start ; dcat:endDate ?end .
          OPTIONAL { ?kind dct:title ?kindTitle }
        }
      }
      OPTIONAL { GRAPH ukg:taxonomy { ?behaviour skos:prefLabel ?behaviourLabel } }
    } ORDER BY ?series ?release ?kind`);
}

/** One release in detail: its versions and the files each was built from. */
export async function releaseFiles(parts, releaseIri) {
  await loadCore(parts);
  return select(parts.store, `
    SELECT ?version ?versionLabel ?current ?file ?name ?url ?bytes ?sha ?fetched ?licence WHERE {
      GRAPH ukg:catalogue {
        ${iri(releaseIri)} dcat:hasVersion ?version .
        ?version dcat:version ?versionLabel ; dct:license ?licence ; dcat:distribution ?file .
        ?file dct:title ?name ; dcat:downloadURL ?url ; dcat:byteSize ?bytes ;
              spdx:checksum/spdx:checksumValue ?sha .
        OPTIONAL { ?file prov:wasGeneratedBy/prov:endedAtTime ?fetched }
        BIND (EXISTS { ${iri(releaseIri)} dcat:hasCurrentVersion ?version } AS ?current)
      }
    } ORDER BY ?version ?name`);
}

/** The series-level cubes the latest graph has observations for. */
export async function latestCubes(parts) {
  await loadCore(parts);
  const cubes = [...new Set(parts.find(`FILTER (?graph = ${iri(GRAPH.latest)} && BOUND(?cube))`).map((p) => p.cube))];
  const titles = select(parts.store, `
    SELECT ?kind ?title ?series ?seriesTitle WHERE {
      GRAPH ukg:catalogue { ?kind dct:title ?title ; dct:isPartOf ?series . ?series dct:title ?seriesTitle }
    }`);
  const byKind = new Map(titles.map((t) => [t.kind, t]));
  return cubes.sort().map((kind) => ({ kind, ...(byKind.get(kind) ?? { title: kind }) }));
}

/** A series-level cube's key dimensions (beyond area and period) and measure, from its newest version's shape. */
export async function cubeStructure(parts, kind) {
  await loadCore(parts);
  const [newest] = select(parts.store, `
    SELECT ?cube ?version WHERE {
      GRAPH ukg:catalogue {
        ?cube dct:isVersionOf ${iri(kind)} . ?version dct:hasPart ?cube . ?release dcat:hasCurrentVersion ?version .
        ?cube dct:temporal/dcat:endDate ?end .
      }
    } ORDER BY DESC(?end) LIMIT 1`);
  await parts.load(parts.graph(newest.version));
  const dims = select(parts.store, `
    SELECT ?path ?type ?unit WHERE {
      GRAPH ${iri(newest.version)} {
        ${iri(newest.cube)} cube:observationConstraint ?shape .
        ?shape sh:property ?p . ?p a ?type ; sh:path ?path .
        OPTIONAL { ?p <http://qudt.org/schema/qudt/hasUnit> ?unit }
        FILTER (?type IN (cube:KeyDimension, cube:MeasureDimension))
      }
    }`);
  const keys = dims.filter((d) => d.type.endsWith('KeyDimension')).map((d) => d.path);
  const measure = dims.find((d) => d.type.endsWith('MeasureDimension'));
  return {
    kind,
    extra: keys.filter((k) => !k.endsWith('/area') && !k.endsWith('/period')),
    measure: measure.path,
    unit: measure.unit,
  };
}

/** The periods the latest graph has for a cube, from the index alone (nothing is fetched). */
export function periods(parts, kind) {
  return [...new Set(parts.slices(kind).filter((p) => p.graph === GRAPH.latest).map((p) => p.period))].sort();
}

/** The reference areas, each with its English name, GSS code, type and parent, from the latest graph. */
export async function areas(parts) {
  await parts.load(parts.graph(GRAPH.latest));
  return select(parts.store, `
    SELECT ?area ?name ?code ?type ?within WHERE {
      GRAPH ukg:latest {
        VALUES ?type { ukv:Country ukv:Nation ukv:Itl1Region ukv:LocalAuthorityDistrict }
        ?area a ?type ; skos:prefLabel ?name ; gist:isIdentifiedBy ?id .
        ?id a ukv:GssCode ; gist:uniqueText ?code .
        OPTIONAL { ?area gist:isGeoContainedIn ?within }
        FILTER (LANG(?name) = "en")
      }
    }`);
}

/**
 * Every observation of a cube in the latest graph for the given periods (all when omitted): its area,
 * period, extra key, value (null when undefined) and status. Loads only those periods' partitions.
 */
export async function observations(parts, structure, periodIris) {
  const wanted = periodIris ?? periods(parts, structure.kind);
  const files = parts.slices(structure.kind).filter((p) => p.graph === GRAPH.latest && wanted.includes(p.period));
  await parts.load(files);
  const extra = structure.extra[0];
  const values = wanted.map(iri).join(' ');
  return select(parts.store, `
    SELECT ?obs ?area ?period ${extra ? '?key' : ''} ?value ?status WHERE {
      GRAPH ukg:latest {
        ${iri(`${structure.kind}/latest`)} cube:observation ?obs .
        ?obs ukv:period ?period .
        VALUES ?period { ${values} }
        ?obs ukv:area ?area ; ${iri(structure.measure)} ?value .
        ${extra ? `?obs ${iri(extra)} ?key .` : ''}
        OPTIONAL { ?obs ukv:status ?status }
      }
    }`);
}

/** Labels for code-list members (statuses, industries, behaviours). */
export async function codeLabels(parts) {
  await loadCore(parts);
  return new Map(select(parts.store, `
    SELECT ?code ?label ?definition ?notation WHERE {
      GRAPH ukg:taxonomy {
        ?code skos:prefLabel ?label .
        OPTIONAL { ?code skos:definition ?definition }
        OPTIONAL { ?code skos:notation ?notation }
      }
    }`).map((r) => [r.code, r]));
}

/** The query a receipt runs: everything the graph says about where one figure came from. */
export function receiptQuery(obsIri) {
  return `SELECT ?value ?status ?cube ?cubeTitle ?version ?versionTitle ?release ?releaseTitle ?series
       ?seriesTitle ?licence ?attribution ?build ?built ?file ?name ?url ?bytes ?sha ?fetched
WHERE {
  GRAPH ukg:latest {
    ${iri(obsIri)} ?measure ?value .
    OPTIONAL { ${iri(obsIri)} ukv:status ?status }
    FILTER (?measure NOT IN (rdf:type, ukv:area, ukv:period, ukv:industry, ukv:status))
  }
  BIND (IRI(STRBEFORE(STR(${iri(obsIri)}), "/obs/")) AS ?cube)
  GRAPH ukg:catalogue {
    ?version dct:hasPart ?cube ; dct:title ?versionTitle ; dct:license ?licence ;
             ukv:attributionStatement ?attribution .
    ?cube dct:title ?cubeTitle ; prov:wasDerivedFrom ?file .
    ?release dcat:hasVersion ?version ; dct:title ?releaseTitle ; dcat:inSeries ?series .
    ?series dct:title ?seriesTitle .
    OPTIONAL { ?version prov:wasGeneratedBy ?build . ?build prov:endedAtTime ?built }
    ?file dct:title ?name ; dcat:downloadURL ?url ; dcat:byteSize ?bytes ; spdx:checksum/spdx:checksumValue ?sha .
    OPTIONAL { ?file prov:wasGeneratedBy/prov:endedAtTime ?fetched }
  }
} ORDER BY ?name`;
}

export async function receipt(parts, obsIri) {
  await loadCore(parts);
  const query = receiptQuery(obsIri);
  return { query, rows: select(parts.store, query) };
}

/** The partition a latest-graph observation was loaded from. */
export function partitionOf(parts, structure, periodIri) {
  return parts.slices(structure.kind, periodIri).find((p) => p.graph === GRAPH.latest);
}

/**
 * The same figure in every release that has it: loads each version's partition for that cube and period,
 * so revisions show side by side.
 */
export async function acrossReleases(parts, structure, { area, period, key }) {
  await loadCore(parts);
  const versions = select(parts.store, `
    SELECT ?cube ?version ?versionTitle WHERE {
      GRAPH ukg:catalogue { ?cube dct:isVersionOf ${iri(structure.kind)} . ?version dct:hasPart ?cube ; dct:title ?versionTitle }
    }`);
  const files = versions.flatMap((v) => parts.slices(v.cube, period));
  await parts.load(files);
  const extra = structure.extra[0];
  const found = [];
  for (const v of versions) {
    if (!files.some((f) => f.cube === v.cube)) continue;
    const [row] = select(parts.store, `
      SELECT ?obs ?value ?status WHERE {
        GRAPH ${iri(v.version)} {
          ?obs ukv:area ${iri(area)} ; ukv:period ${iri(period)} ; ${iri(structure.measure)} ?value .
          ${extra ? `?obs ${iri(extra)} ${iri(key)} .` : ''}
          OPTIONAL { ?obs ukv:status ?status }
        }
      }`);
    if (row) found.push({ ...v, ...row });
  }
  return found.sort((a, b) => a.version.localeCompare(b.version));
}
