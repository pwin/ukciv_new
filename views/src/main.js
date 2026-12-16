// The page: three views over the ukciv knowledge graph, each loading only the partitions it needs into
// HOLOS (semops-wasm) running in the browser.

import './style.css';
import { DEMOS } from './benefits.js';
import { GRAPH, NS, Partitions, browserIO, select } from './partitions.js';
import * as q from './queries.js';

const SVG = 'http://www.w3.org/2000/svg';
const ukv = (local) => NS.ukv + local;
const ukx = (local) => NS.ukx + local;

// Where the index is: ?data=<url> on the page, else the build's setting, else beside the page.
const DATA = new URLSearchParams(location.search).get('data') ?? import.meta.env.VITE_UKCIV_DATA ?? './data/index.trig';

const BEHAVIOUR = {
  [ukx('behaviour-restating')]: '#4477aa',
  [ukx('behaviour-adding')]: '#228833',
  [ukx('behaviour-overlapping')]: '#ccbb44',
  [ukx('behaviour-vintage')]: '#aa3377',
};
const STATUS = {
  [ukx('status-missing')]: '#5f6670',
  [ukx('status-suppressed')]: '#ee7733',
  [ukx('status-disclosive')]: '#aa3377',
  [ukx('status-withheld')]: '#cc3311',
};
const SHADES = ['#deebf7', '#b9d4ec', '#8fb9df', '#5f97cc', '#3570b0'];

let parts;
let engine;
let labels;

// ---------- small helpers ----------

function el(tag, attrs = {}, ...children) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === 'class') e.className = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (v !== undefined && v !== null && v !== false) e.setAttribute(k, v);
  }
  for (const c of children.flat()) if (c !== undefined && c !== null) e.append(c instanceof Node ? c : String(c));
  return e;
}

function svg(tag, attrs = {}, ...children) {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (v !== undefined && v !== null) e.setAttribute(k, v);
  }
  for (const c of children.flat()) if (c !== undefined && c !== null) e.append(c instanceof Node ? c : String(c));
  return e;
}

/** Replace a node's children, flattening arrays and dropping null, undefined and false. */
function fill(node, ...children) {
  node.replaceChildren(...children.flat(Infinity).filter((c) => c !== null && c !== undefined && c !== false));
}

const local = (iriValue) => String(iriValue ?? '').split(/[#/]/).pop();
const kb = (bytes) => `${(bytes / 1024).toFixed(0)} KB`;

function money(value, unit) {
  if (value === null || value === undefined) return 'no figure';
  if (String(unit).endsWith('/GBP')) {
    return Math.abs(value) >= 10_000_000 ? `£${(value / 1e6).toLocaleString('en-GB')}m` : `£${value.toLocaleString('en-GB')}`;
  }
  return Number(value).toLocaleString('en-GB');
}

function periodLabel(p) {
  const tail = String(p).split('/id/')[1] ?? p;
  if (tail.startsWith('year/')) return tail.slice(5);
  if (tail.startsWith('gregorian-instant/')) return `mid-${tail.slice(18, 22)}`;
  return tail;
}

function table(rows, columns) {
  const cols = columns ?? [...new Set(rows.flatMap((r) => Object.keys(r)))];
  const cell = (v) => {
    if (v === null) return el('td', { class: 'undefined' }, 'undefined');
    if (typeof v === 'number') return el('td', { class: 'num' }, v.toLocaleString('en-GB'));
    if (typeof v === 'boolean') return el('td', { class: v ? 'yes' : 'no' }, v ? 'yes' : 'no');
    const s = String(v);
    return el('td', {}, /^https?:\/\//.test(s) ? el('a', { href: s, target: '_blank', rel: 'noopener' }, s) : s);
  };
  return el('table', { class: 'result' },
    el('thead', {}, el('tr', {}, cols.map((c) => el('th', {}, c)))),
    el('tbody', {}, rows.map((r) => el('tr', {}, cols.map((c) => cell(r[c]))))));
}

const side = () => document.getElementById('side');

function showSide(...children) {
  fill(side(), ...children);
  side().scrollTop = 0;
}

// ---------- status bar ----------

function updateStatus(s) {
  document.getElementById('loading').textContent =
    `Loaded ${s.files} of ${s.total} files (${kb(s.bytes)}, each checked against its sha256): ` +
    `${s.storeSize.toLocaleString('en-GB')} quads in the browser's triplestore`;
}

async function showAttribution() {
  const rows = select(parts.store, `
    SELECT DISTINCT ?attribution WHERE { GRAPH ukg:catalogue { ?s a dcat:DatasetSeries ; ukv:attributionStatement ?attribution } }`);
  // Statements share sentences (every ONS one starts the same way), so each sentence is given once.
  const sentences = [...new Set(rows.flatMap((r) => r.attribution.split(/(?<=\.)\s+/)).map((s) => s.trim()))];
  document.getElementById('attribution').textContent = `${sentences.join(' ')} ukciv's additions: CC BY 4.0.`;
}

// ---------- the releases timeline ----------

async function renderTimeline() {
  const view = document.getElementById('view-timeline');
  const rows = await q.timeline(parts);
  const releases = new Map();
  for (const r of rows) {
    const rel = releases.get(r.release) ?? { ...r, cubes: [] };
    if (r.cube) rel.cubes.push(r);
    releases.set(r.release, rel);
  }
  const order = (s) => (BEHAVIOUR[s.behaviour] === BEHAVIOUR[ukx('behaviour-vintage')] ? 1 : 0);
  const bySeries = new Map();
  for (const rel of releases.values()) {
    if (!bySeries.has(rel.series)) bySeries.set(rel.series, []);
    bySeries.get(rel.series).push(rel);
  }
  const series = [...bySeries.values()].sort((a, b) => order(a[0]) - order(b[0]) || a[0].seriesTitle.localeCompare(b[0].seriesTitle));

  const date = (s) => new Date(`${s}T00:00:00Z`).getTime();
  const span = (rel) => {
    if (rel.cubes.length) return [Math.min(...rel.cubes.map((c) => date(c.start))), Math.max(...rel.cubes.map((c) => date(c.end)))];
    const id = local(rel.release);
    const d = /^\d{4}-\d{2}$/.test(id) ? date(`${id}-01`) : /^\d{4}$/.test(id) ? date(`${id}-01-01`) : null;
    return d === null ? null : [d, d];
  };
  const years = [1998, 2027];
  const W = 900;
  const LABEL = 250;
  const ROW = 15;
  const x = (t) => LABEL + ((t - date(`${years[0]}-01-01`)) / (date(`${years[1]}-01-01`) - date(`${years[0]}-01-01`))) * (W - LABEL - 10);
  let y = 28;
  const g = [];
  for (let yr = years[0]; yr <= years[1]; yr += 2) {
    const px = x(date(`${yr}-01-01`));
    g.push(svg('line', { x1: px, x2: px, y1: 20, y2: '100%', class: 'grid' }));
    g.push(svg('text', { x: px, y: 14, class: 'axis', 'text-anchor': 'middle' }, String(yr)));
  }
  for (const rels of series) {
    const s = rels[0];
    g.push(svg('text', { x: 0, y: y + 11, class: 'lane' }, s.seriesTitle.length > 42 ? `${s.seriesTitle.slice(0, 40)}…` : s.seriesTitle,
      svg('title', {}, `${s.seriesTitle}: ${s.behaviourLabel}`)));
    y += ROW;
    for (const rel of rels.sort((a, b) => a.release.localeCompare(b.release))) {
      const sp = span(rel);
      const colour = BEHAVIOUR[rel.behaviour] ?? '#888';
      const count = rel.cubes.reduce((n, c) => n + c.count, 0);
      const tip = `${rel.releaseTitle} (${rel.versionLabel})${count ? `: ${count.toLocaleString('en-GB')} observations` : ''}`;
      g.push(svg('text', { x: 14, y: y + 10, class: 'release' }, `${local(rel.release)} · ${rel.versionLabel}`));
      if (sp) {
        const [a, b] = sp;
        const shape = a === b
          ? svg('path', { d: `M${x(a)} ${y + 1} l5 6 l-5 6 l-5 -6 z`, fill: colour })
          : svg('rect', { x: x(a), y: y + 2, width: Math.max(3, x(b) - x(a)), height: ROW - 5, rx: 2, fill: colour });
        g.push(svg('g', { class: 'bar', tabindex: 0, onclick: () => showRelease(rel), onkeydown: (e) => e.key === 'Enter' && showRelease(rel) },
          svg('title', {}, tip), shape));
      }
      y += ROW;
    }
    y += 6;
  }
  const legend = el('p', { class: 'legend' }, Object.entries(BEHAVIOUR).map(([b, c]) =>
    el('span', {}, el('i', { style: `background:${c}` }), labels.get(b)?.label ?? local(b))));
  fill(view, 
    el('h2', {}, 'Every release, over the years it covers'),
    el('p', { class: 'muted' }, 'One row per release, drawn from the catalogue alone. A restating series repeats its history in each release; an adding series steps forward a period at a time; a reference edition is a point. Click a release for its files.'),
    legend,
    svg('svg', { viewBox: `0 0 ${W} ${y + 4}`, class: 'timeline', role: 'img', 'aria-label': 'Releases of each series over time' }, g),
  );
}

async function showRelease(rel) {
  const files = await q.releaseFiles(parts, rel.release);
  showSide(
    el('h2', {}, rel.releaseTitle),
    el('p', {}, rel.seriesTitle, ' · ', el('span', { class: 'chip', style: `background:${BEHAVIOUR[rel.behaviour]}` }, rel.behaviourLabel)),
    el('h3', {}, 'Cubes in the current version'),
    rel.cubes.length
      ? table(rel.cubes.map((c) => ({ cube: c.kindTitle ?? local(c.kind), from: c.start, to: c.end, observations: c.count })))
      : el('p', { class: 'muted' }, 'A reference edition: areas, not figures.'),
    el('h3', {}, 'Files'),
    table(files.map((f) => ({ version: f.versionLabel + (f.current ? ' (current)' : ''), file: f.name, bytes: f.bytes, sha256: f.sha, fetched: f.fetched, url: f.url }))),
    el('p', { class: 'muted' }, rel.attribution),
  );
}

// ---------- the missing-values matrix ----------

const matrixState = { kind: null, period: null };

async function renderMatrix() {
  const view = document.getElementById('view-matrix');
  const cubes = await q.latestCubes(parts);
  matrixState.kind ??= cubes.find((c) => c.kind.endsWith('/ashe/cube/pay'))?.kind ?? cubes[0].kind;
  const select_ = el('select', { onchange: (e) => { matrixState.kind = e.target.value; matrixState.period = null; renderMatrix(); } },
    cubes.map((c) => el('option', { value: c.kind, selected: c.kind === matrixState.kind }, `${c.title}`)));
  const structure = await q.cubeStructure(parts, matrixState.kind);
  const allPeriods = q.periods(parts, matrixState.kind);
  const controls = el('p', { class: 'controls' }, el('label', {}, 'Cube ', select_));
  let wanted = allPeriods;
  if (structure.extra.length) {
    matrixState.period ??= allPeriods[allPeriods.length - 1];
    wanted = [matrixState.period];
    controls.append(el('label', {}, ' Year ', el('select', { onchange: (e) => { matrixState.period = e.target.value; renderMatrix(); } },
      allPeriods.map((p) => el('option', { value: p, selected: p === matrixState.period }, periodLabel(p))))));
  }
  fill(view, el('h2', {}, 'Where figures are missing, and why'), controls, el('p', { class: 'muted' }, 'Loading…'));
  const obs = await q.observations(parts, structure, wanted);
  const areas = await q.areas(parts);
  const byArea = new Map(areas.map((a) => [a.area, a]));

  // Rows: the UK, then each nation, England's regions, and their districts, in that order.
  const children = new Map();
  for (const a of areas) {
    if (!a.within || a.within === a.area) continue;
    if (!children.has(a.within)) children.set(a.within, []);
    children.get(a.within).push(a);
  }
  const present = new Set(obs.map((o) => o.area));
  const rowsOrder = [];
  const seen = new Set();
  const walk = (a, depth) => {
    if (seen.has(a.area)) return false;
    seen.add(a.area);
    const row = { ...a, depth };
    const at = rowsOrder.push(row) - 1;
    let any = present.has(a.area);
    for (const c of (children.get(a.area) ?? []).sort((p, r) => p.code.localeCompare(r.code))) any = walk(c, depth + 1) || any;
    if (!any) rowsOrder.splice(at, 1);           // nothing here or below: no row, no heading
    return any;
  };
  for (const root of areas.filter((a) => a.type === ukv('Country'))) walk(root, 0);
  for (const a of areas) if (!seen.has(a.area) && present.has(a.area)) rowsOrder.push({ ...a, depth: 3 });

  const colKey = structure.extra.length ? 'key' : 'period';
  const columns = [...new Set(obs.map((o) => o[colKey]))].sort((a, b) =>
    colKey === 'key' ? (labels.get(a)?.notation ?? a).localeCompare(labels.get(b)?.notation ?? b) : a.localeCompare(b));
  const colLabel = (c) => (colKey === 'key' ? labels.get(c)?.notation ?? local(c) : periodLabel(c));
  const cells = new Map(obs.map((o) => [`${o.area} ${o[colKey]}`, o]));

  // Shade published figures by quintile within each column.
  const shade = new Map();
  for (const c of columns) {
    const vals = obs.filter((o) => o[colKey] === c && o.value !== null).map((o) => o.value).sort((a, b) => a - b);
    shade.set(c, (v) => SHADES[Math.min(4, Math.floor((vals.findIndex((x) => x >= v) / Math.max(1, vals.length)) * 5))]);
  }

  const counts = { published: 0 };
  for (const o of obs) {
    const k = o.value === null ? o.status ?? 'unknown' : 'published';
    counts[k] = (counts[k] ?? 0) + 1;
  }

  const LABEL = 210;
  const CW = Math.max(10, Math.min(28, Math.floor(640 / columns.length)));
  const RH = 6;
  const TOP = 40;
  const g = [];
  columns.forEach((c, i) => {
    g.push(svg('text', { x: LABEL + i * CW + CW / 2, y: TOP - 6, class: 'axis', transform: `rotate(-60 ${LABEL + i * CW + CW / 2} ${TOP - 6})` }, colLabel(c)));
  });
  const readout = el('p', { class: 'readout' }, 'Hover over a cell; click it for its receipt.');
  const GAP = 12;
  let y = TOP - RH;
  rowsOrder.forEach((a) => {
    const heading = a.type !== ukv('LocalAuthorityDistrict');
    y += RH + (heading ? GAP : 0);
    if (heading) {
      g.push(svg('text', { x: a.depth * 10, y: y + RH, class: a.depth === 0 ? 'lane' : 'release' }, a.name));
    }
    columns.forEach((c, i) => {
      const o = cells.get(`${a.area} ${c}`);
      if (!o) return;
      const fill = o.value === null ? STATUS[o.status] ?? '#000' : shade.get(c)(o.value);
      const text = `${a.name} · ${colLabel(c)} · ${o.value === null ? labels.get(o.status)?.label ?? 'missing' : money(o.value, structure.unit)}`;
      g.push(svg('rect', {
        x: LABEL + i * CW, y, width: CW - 1, height: RH - 1, fill, class: 'cell',
        onmouseenter: () => { readout.textContent = text; },
        onclick: () => showReceipt(o, a, structure),
      }));
    });
  });
  const legend = el('p', { class: 'legend' },
    el('span', {}, el('i', { style: `background:linear-gradient(90deg,${SHADES[0]},${SHADES[4]})` }), `published (${counts.published.toLocaleString('en-GB')}), shaded low to high within each column`),
    Object.entries(STATUS).filter(([s]) => counts[s]).map(([s, c]) =>
      el('span', { title: labels.get(s)?.definition ?? '' }, el('i', { style: `background:${c}` }), `${labels.get(s)?.label ?? local(s)} (${counts[s].toLocaleString('en-GB')})`)));
  fill(view, 
    el('h2', {}, 'Where figures are missing, and why'),
    controls,
    el('p', { class: 'muted' }, `${present.size} areas × ${columns.length} ${colKey === 'key' ? 'industries' : 'periods'}. A missing figure is cube:Undefined with the reason the publisher gave, never 0.`),
    legend,
    readout,
    svg('svg', { viewBox: `0 0 ${LABEL + columns.length * CW + 4} ${y + RH + 4}`, class: 'matrix', role: 'img', 'aria-label': 'Status of every figure, area by column' }, g),
  );
}

async function showReceipt(o, area, structure) {
  const { query, rows } = await q.receipt(parts, o.obs);
  const r = rows[0];
  const part = q.partitionOf(parts, structure, o.period);
  const status = o.status ? labels.get(o.status) : null;
  const compare = el('div');
  showSide(
    el('h2', {}, money(o.value, structure.unit)),
    el('p', {}, `${area.name} (${area.code}) · ${periodLabel(o.period)}${o.key ? ` · ${labels.get(o.key)?.label ?? local(o.key)}` : ''}`),
    status ? el('p', { class: 'status-note' }, el('strong', {}, status.label), ': ', status.definition ?? '') : null,
    el('h3', {}, 'Where it came from'),
    el('dl', {},
      el('dt', {}, 'Cube'), el('dd', {}, r.cubeTitle),
      el('dt', {}, 'Series'), el('dd', {}, r.seriesTitle),
      el('dt', {}, 'Version'), el('dd', {}, r.versionTitle),
      el('dt', {}, 'Built'), el('dd', {}, r.built ?? ''),
      el('dt', {}, 'Licence'), el('dd', {}, el('a', { href: r.licence, target: '_blank', rel: 'noopener' }, r.licence.includes('open-government') ? 'Open Government Licence v3.0' : r.licence)),
      el('dt', {}, 'Attribution'), el('dd', {}, r.attribution)),
    el('h3', {}, rows.length > 1 ? `The ${rows.length} files this version was built from` : 'The file it was built from'),
    rows.map((f) => el('dl', { class: 'file' },
      el('dt', {}, 'File'), el('dd', {}, el('a', { href: f.url, target: '_blank', rel: 'noopener' }, f.name)),
      el('dt', {}, 'Size'), el('dd', {}, `${f.bytes.toLocaleString('en-GB')} bytes`),
      el('dt', {}, 'sha256'), el('dd', { class: 'hash' }, f.sha),
      el('dt', {}, 'Fetched'), el('dd', {}, f.fetched ?? ''))),
    el('h3', {}, 'In this browser'),
    el('p', {}, 'Loaded from ', el('a', { href: part.file, target: '_blank', rel: 'noopener' }, part.file.split('/data/').pop()),
      `: ${part.quads.toLocaleString('en-GB')} quads, sha256 checked on arrival.`),
    el('p', { class: 'mono' }, o.obs),
    el('details', {}, el('summary', {}, 'The query behind this receipt'), el('pre', {}, query)),
    el('button', {
      onclick: async (e) => {
        e.target.disabled = true;
        const found = await q.acrossReleases(parts, structure, o);
        fill(compare, 
          el('h3', {}, 'In every release that has it'),
          table(found.map((f) => ({ version: f.versionTitle, value: f.value === null ? null : money(f.value, structure.unit) }))),
          found.length < 2 ? el('p', { class: 'muted' }, 'Only one release has this figure: the series adds periods rather than restating them.') : null);
      },
    }, 'Compare with other releases'),
    compare,
  );
}

// ---------- what RDF adds ----------

function renderBenefits() {
  const view = document.getElementById('view-benefits');
  const runners = [];
  const cards = DEMOS.map((d) => {
    const out = el('div', { class: 'out' });
    const runIt = async () => {
      button.disabled = true;
      const before = parts.stats();
      const t = performance.now();
      try {
        const r = await d.run(parts, engine);
        const after = parts.stats();
        fill(out, 
          el('p', { class: 'muted' }, `Fetched ${after.files - before.files} more file(s), ${kb(after.bytes - before.bytes)}; ran in ${Math.round(performance.now() - t)} ms.`),
          table(r.rows),
          el('details', {}, el('summary', {}, 'The query'), el('pre', {}, r.query)));
      } catch (err) {
        fill(out, el('p', { class: 'error' }, String(err)));
      } finally {
        button.disabled = false;
      }
    };
    const button = el('button', { onclick: runIt }, 'Run it');
    runners.push(runIt);
    return el('article', { class: 'card' }, el('h3', {}, d.title), el('p', {}, d.claim), el('p', { class: 'muted' }, d.contrast), button, out);
  });
  fill(view, 
    el('h2', {}, 'What RDF, the ontology and the Cube Schema add'),
    el('p', { class: 'muted' }, 'Each card runs its demonstration here, in your browser, over only the files it needs.'),
    el('button', { onclick: async (e) => { e.target.disabled = true; for (const run of runners) await run(); e.target.disabled = false; } }, 'Run them all'),
    cards);
}

// ---------- start ----------

const RENDER = { timeline: renderTimeline, matrix: renderMatrix, benefits: renderBenefits };
const rendered = new Set();

async function showTab(name) {
  if (!RENDER[name]) name = 'timeline';
  if (location.hash.slice(1) !== name) history.replaceState(null, '', `#${name}`);
  for (const b of document.querySelectorAll('[role=tab]')) b.setAttribute('aria-selected', String(b.dataset.tab === name));
  for (const v of document.querySelectorAll('.view')) v.hidden = v.id !== `view-${name}`;
  if (!rendered.has(name)) {
    rendered.add(name);
    try {
      await RENDER[name]();
    } catch (err) {
      fill(document.getElementById(`view-${name}`), el('p', { class: 'error' }, String(err)));
      console.error(err);
    }
  }
}

async function start() {
  engine = await import('semops-wasm');
  parts = new Partitions(new engine.Store(), browserIO, new URL(DATA, location.href).href);
  parts.listeners.add(updateStatus);
  await parts.open();
  await q.loadCore(parts);
  labels = await q.codeLabels(parts);
  await showAttribution();
  for (const b of document.querySelectorAll('[role=tab]')) b.addEventListener('click', () => showTab(b.dataset.tab));
  document.getElementById('help').addEventListener('click', () => document.getElementById('about').showModal());
  window.addEventListener('hashchange', () => showTab(location.hash.slice(1)));
  await showTab(location.hash.slice(1) || 'timeline');
}

start().catch((err) => {
  document.getElementById('loading').textContent = `Could not load the graph: ${err.message}`;
  console.error(err);
});
