// Loads the ukciv knowledge graph into a SemOps System store a piece at a time.
//
// The export (`ukciv-kg export`) writes every named graph as gzipped N-Quads: small graphs whole, and
// graphs with observations as their structure plus one file per cube and period. Its index, index.trig,
// describes each file as a ukv:Partition in the graph ukg:partitions, with relative IRIs. Loading the index
// with its own URL as the base turns those into the URLs to fetch, wherever the files are hosted: this
// site, GitHub's raw files or a CDN. A view asks the index with SPARQL which files it needs, and only those
// are fetched, checked against their sha256 and loaded.
//
// Nothing here touches the network or the engine directly: `io` fetches and decodes, and `store` is a
// semops-wasm (browser) or semops-wasm-node (tests) Store. Checked against semops-wasm 0.35.0.

export const NS = {
  ukv: 'https://www.semantechs.co.uk/ns/ontology/ukciv/',
  ukx: 'https://www.semantechs.co.uk/ns/taxonomy/ukciv/',
  ukd: 'https://www.semantechs.co.uk/ns/data/ukciv/',
  ukg: 'https://www.semantechs.co.uk/ns/graph/ukciv/',
};

export const GRAPH = {
  partitions: `${NS.ukg}partitions`,
  catalogue: `${NS.ukg}catalogue`,
  latest: `${NS.ukg}latest`,
  taxonomy: `${NS.ukg}taxonomy`,
  ontology: `${NS.ukg}ontology`,
};

export const PREFIXES = `PREFIX cube: <https://cube.link/>
PREFIX dcat: <http://www.w3.org/ns/dcat#>
PREFIX dct: <http://purl.org/dc/terms/>
PREFIX gist: <https://w3id.org/semanticarts/ns/ontology/gist/>
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX sh: <http://www.w3.org/ns/shacl#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX spdx: <http://spdx.org/rdf/terms#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX ukv: <${NS.ukv}>
PREFIX ukx: <${NS.ukx}>
PREFIX ukd: <${NS.ukd}>
PREFIX ukg: <${NS.ukg}>
PREFIX year: <http://reference.data.gov.uk/id/year/>
`;

const UNDEFINED = 'https://cube.link/Undefined';
const NUMERIC = /#(integer|decimal|double|float|nonNegativeInteger|long|int)$/;

/** A SELECT's rows as plain objects: IRIs and strings as strings, numbers as numbers, cube:Undefined as null. */
export function rows(result) {
  return result.map((row) => {
    const out = {};
    for (const [key, t] of Object.entries(row instanceof Map ? Object.fromEntries(row) : row)) {
      if (t == null) continue;
      const dt = t.datatype?.value ?? '';
      if (t.termType === 'Literal' && dt === UNDEFINED) out[key] = null;
      else if (t.termType === 'Literal' && NUMERIC.test(dt)) out[key] = Number(t.value);
      else if (t.termType === 'Literal' && dt.endsWith('#boolean')) out[key] = t.value === 'true';
      else out[key] = t.value;
    }
    return out;
  });
}

export function select(store, query) {
  return rows(store.query(PREFIXES + query));
}

export const iri = (value) => `<${value}>`;

/** fetch and the Web Crypto and Compression Streams APIs: what a browser needs to load partitions. */
export const browserIO = {
  async text(url) {
    const r = await fetch(url);
    if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
    return r.text();
  },
  async bytes(url) {
    const r = await fetch(url);
    if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
    return new Uint8Array(await r.arrayBuffer());
  },
  async gunzip(bytes) {
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    return new Uint8Array(await new Response(stream).arrayBuffer());
  },
  async sha256(bytes) {
    const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
    return Array.from(digest, (b) => b.toString(16).padStart(2, '0')).join('');
  },
};

export class Partitions {
  /**
   * @param store a semops-wasm Store
   * @param io {text, bytes, gunzip, sha256}: browserIO, or a file-system version in the tests
   * @param indexUrl the absolute URL of index.trig
   */
  constructor(store, io, indexUrl) {
    this.store = store;
    this.io = io;
    this.indexUrl = indexUrl;
    this.loaded = new Map(); // url -> partition
    this.pending = new Map(); // url -> Promise
    this.listeners = new Set();
  }

  async open() {
    const text = await this.io.text(this.indexUrl);
    this.store.load(text, 'trig', this.indexUrl);
    this.total = this.find('').length;
    return this;
  }

  /** Partitions matching extra SPARQL patterns on ?file, ?graph, ?cube and ?period. */
  find(patterns) {
    return select(this.store, `
      SELECT ?file ?graph ?cube ?period ?quads ?size ?sha ?contentSha WHERE {
        GRAPH ukg:partitions {
          ?file a ukv:Partition ; ukv:partitionGraph ?graph ; ukv:quadCount ?quads ; dcat:byteSize ?size ;
                spdx:checksum/spdx:checksumValue ?sha ; ukv:contentChecksum/spdx:checksumValue ?contentSha .
          OPTIONAL { ?file ukv:partitionCube ?cube ; ukv:partitionPeriod ?period }
        }
        ${patterns}
      } ORDER BY ?file`);
  }

  /** The partitions of a graph that hold no observations: the whole graph, or its structure. */
  graph(graphIri) {
    return this.find(`FILTER (?graph = ${iri(graphIri)} && !BOUND(?cube))`);
  }

  /** The partitions holding a cube's observations, optionally for one period. */
  slices(cubeIri, periodIri) {
    const period = periodIri ? ` && ?period = ${iri(periodIri)}` : '';
    return this.find(`FILTER (?cube = ${iri(cubeIri)}${period})`);
  }

  async load(parts) {
    await Promise.all(parts.map((p) => this.loadOne(p)));
    return parts;
  }

  loadOne(p) {
    if (this.loaded.has(p.file)) return Promise.resolve(p);
    if (!this.pending.has(p.file)) {
      this.pending.set(p.file, this.fetchAndLoad(p).finally(() => this.pending.delete(p.file)));
    }
    return this.pending.get(p.file);
  }

  async fetchAndLoad(p) {
    const bytes = await this.io.bytes(p.file);
    let content;
    // A server that sends .gz files with Content-Encoding: gzip has the browser decompress them in
    // transit; the content checksum covers that case.
    if (bytes[0] === 0x1f && bytes[1] === 0x8b) {
      const sha = await this.io.sha256(bytes);
      if (sha !== p.sha) throw new Error(`${p.file}: sha256 ${sha} does not match the index (${p.sha})`);
      content = await this.io.gunzip(bytes);
    } else {
      content = bytes;
    }
    const contentSha = await this.io.sha256(content);
    if (contentSha !== p.contentSha) throw new Error(`${p.file}: content sha256 does not match the index`);
    const n = this.store.load(new TextDecoder().decode(content), 'nquads');
    if (n !== p.quads) throw new Error(`${p.file}: loaded ${n} quads, the index says ${p.quads}`);
    this.loaded.set(p.file, { ...p, verified: true });
    for (const f of this.listeners) f(this.stats());
    return p;
  }

  stats() {
    let bytes = 0;
    let quads = 0;
    for (const p of this.loaded.values()) {
      bytes += p.size;
      quads += p.quads;
    }
    return { files: this.loaded.size, total: this.total, bytes, quads, storeSize: this.store.size };
  }
}
