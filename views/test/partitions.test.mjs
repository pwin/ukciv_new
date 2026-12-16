// The views' queries over the exported partitions, on semops-wasm-node (the Node build of the engine the
// page runs). Partitions are read from views/public/data, as `ukciv-kg export` wrote them; a figure that the
// Python tests check against the full store is checked here against only the files a view loads.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { gunzipSync } from 'node:zlib';
import semops from 'semops-wasm-node';
import { GRAPH, NS, Partitions, select } from '../src/partitions.js';
import * as q from '../src/queries.js';

const here = dirname(fileURLToPath(import.meta.url));
const INDEX = pathToFileURL(join(here, '..', 'public', 'data', 'index.trig')).href;
const FIXTURES = join(here, '..', '..', 'tests', 'fixtures', 'site');

const fileIO = {
  text: async (url) => readFile(fileURLToPath(url), 'utf8'),
  bytes: async (url) => new Uint8Array(await readFile(fileURLToPath(url))),
  gunzip: async (bytes) => new Uint8Array(gunzipSync(bytes)),
  sha256: async (bytes) => createHash('sha256').update(bytes).digest('hex'),
};

async function open() {
  return new Partitions(new semops.Store(), fileIO, INDEX).open();
}

const ukd = (local) => NS.ukd + local;
const YEAR = 'http://reference.data.gov.uk/id/year/';

test('the index lists every file, and every file matches its checksums', async () => {
  const parts = await open();
  const all = parts.find('');
  assert.ok(all.length > 300, `${all.length} partitions`);
  for (const p of all) {
    const bytes = await fileIO.bytes(p.file);
    assert.equal(createHash('sha256').update(bytes).digest('hex'), p.sha, p.file);
    assert.equal(createHash('sha256').update(gunzipSync(bytes)).digest('hex'), p.contentSha, p.file);
  }
});

test('the timeline needs only the catalogue and the code lists', async () => {
  const parts = await open();
  const rows = await q.timeline(parts);
  assert.equal(parts.stats().files, 2);
  const releases = new Set(rows.map((r) => r.release));
  assert.equal(releases.size, 25 + 2 + 1 + 1 + 1); // ASHE, GDP, MYE, boundaries, TTWAs
  const behaviours = Object.fromEntries(rows.map((r) => [r.series.slice(NS.ukd.length), r.behaviourLabel]));
  assert.deepEqual(behaviours, { ashe: 'Adding', ons_boundaries: 'Vintage', ons_gdp: 'Restating', ons_mye: 'Restating', ttwa: 'Vintage' });
  const gdp = rows.filter((r) => r.kind === ukd('ons_gdp/cube/gdp'));
  assert.deepEqual(gdp.map((r) => [r.start, r.end]), [['1998-01-01', '2023-12-31'], ['1998-01-01', '2024-12-31']]);
});

test('missing pay: Northern Ireland has none, and districts have figures only from 2008', async () => {
  const parts = await open();
  const pay = await q.cubeStructure(parts, ukd('ashe/cube/pay'));
  assert.deepEqual(pay.extra, []);
  const obs = await q.observations(parts, pay);
  assert.equal(obs.length, 25 * 375);
  const ni = obs.filter((o) => o.area === ukd('area/N09000003') && o.period === `${YEAR}2026`);
  assert.deepEqual(ni.map((o) => [o.value, o.status]), [[null, `${NS.ukx}status-missing`]]);
  const areas = new Map((await q.areas(parts)).map((a) => [a.area, a]));
  const district = (o) => areas.get(o.area)?.type === `${NS.ukv}LocalAuthorityDistrict`;
  const firstYear = Math.min(...obs.filter((o) => district(o) && o.value !== null).map((o) => Number(o.period.slice(-4))));
  assert.equal(firstYear, 2008);
  for (const o of obs) if (o.value === null) assert.ok(o.status, o.obs); // never a missing value without a reason
});

test('withheld GVA by industry for one year loads one file', async () => {
  const parts = await open();
  const gva = await q.cubeStructure(parts, ukd('ons_gdp/cube/gva-by-industry'));
  assert.deepEqual(gva.extra, [`${NS.ukv}industry`]);
  const before = parts.stats().files;
  const obs = await q.observations(parts, gva, [`${YEAR}2024`]);
  assert.equal(parts.stats().files - before, 1);
  assert.equal(obs.filter((o) => o.status === `${NS.ukx}status-withheld`).length, 30);
  assert.ok(obs.every((o) => (o.value === null) === (o.status === `${NS.ukx}status-withheld`)));
});

test("a receipt traces ASHE 2026 to the file the site fetched", async () => {
  const parts = await open();
  const pay = await q.cubeStructure(parts, ukd('ashe/cube/pay'));
  const obs = await q.observations(parts, pay, [`${YEAR}2026`]);
  const uk = obs.find((o) => o.area === ukd('area/K02000001'));
  const { rows } = await q.receipt(parts, uk.obs);
  const site = JSON.parse(await readFile(join(FIXTURES, 'provenance_ashe_file.json'), 'utf8')).expected;
  assert.equal(rows.length, 1);
  assert.equal(rows[0].url, site.url);
  assert.equal(rows[0].sha, site.sha256);
  assert.equal(rows[0].bytes, site.bytes);
  assert.equal(rows[0].value, uk.value);
  assert.equal(rows[0].licence, 'http://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/');
});

test('the same GDP figure in both releases shows the revision', async () => {
  const parts = await open();
  const gdp = await q.cubeStructure(parts, ukd('ons_gdp/cube/gdp'));
  const found = await q.acrossReleases(parts, gdp, { area: ukd('area/K02000001'), period: `${YEAR}2023` });
  assert.deepEqual(found.map((f) => [f.version.slice(NS.ukd.length), f.value]),
    [['ons_gdp/1998to2023/v1', 2_720_029_000_000], ['ons_gdp/1998to2024/v1', 2_752_164_000_000]]);
});

test('a loaded partition is never loaded twice, and a bad checksum is refused', async () => {
  const parts = await open();
  await q.loadCore(parts);
  const { files, quads } = parts.stats();
  await q.loadCore(parts);
  assert.deepEqual([parts.stats().files, parts.stats().quads], [files, quads]);
  const [mye] = parts.slices(ukd('ons_mye/cube/population'));
  await assert.rejects(parts.fetchAndLoad({ ...mye, sha: '0'.repeat(64) }), /does not match the index/);
  assert.equal(select(parts.store, `SELECT (COUNT(*) AS ?n) WHERE { GRAPH ${'<' + GRAPH.latest + '>'} { ?s ?p ?o } }`)[0].n, 0);
});

// ---- what RDF adds (src/benefits.js): every demonstration on the page runs and shows what it claims ----

import { DEMOS } from '../src/benefits.js';

test('every demonstration of what RDF adds runs and shows its point', async () => {
  const parts = await open();
  const results = {};
  for (const d of DEMOS) results[d.id] = await d.run(parts, semops);
  assert.equal(results.provenance.rows.length, 1);
  const revisions = Object.fromEntries(results.revisions.rows.map((r) => [r.name, r.revision]));
  assert.equal(Object.keys(revisions).length, 13); // the UK and the 12 ITL1 regions
  assert.equal(revisions['United Kingdom'], 2_752_164_000_000 - 2_720_029_000_000);
  assert.equal(results.joins.rows.length, 12);
  assert.ok(results.joins.rows.every((r) => r.gdpPerHead > 15_000 && r.gdpPerHead < 120_000));
  assert.equal(results.hierarchy.rows.length, 12);
  assert.ok(results.hierarchy.rows.every((r) => r.withinRounding), JSON.stringify(results.hierarchy.rows));
  assert.deepEqual(results.shapes.rows.map((r) => r.conforms), [true, false]);
  assert.equal(results.generic.rows.length, 9); // the cubes in the latest graph
  assert.equal(results.licences.rows.length, 6); // five series and the catalogue
  // Nothing but what the demonstrations needed was fetched.
  assert.ok(parts.stats().files < 25, `${parts.stats().files} files`);
});
