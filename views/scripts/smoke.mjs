// A smoke test in a real browser: serves the build, opens each view in headless Edge or Chrome, clicks
// through it and saves screenshots to smoke/. It fails if a view doesn't render or the page logs an error.
//
//   npm run smoke                 # builds first
//   BROWSER=/path/to/chrome npm run smoke
//
// It drives the browser over the DevTools protocol with Node's own WebSocket, so it needs nothing else
// installed. Node 22 or later.
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { preview } from 'vite';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const out = join(root, 'smoke');
const CANDIDATES = [
  process.env.BROWSER,
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/microsoft-edge',
].filter(Boolean);
const browserPath = CANDIDATES.find((p) => existsSync(p));
if (!browserPath) {
  console.error('No Edge or Chrome found; set BROWSER to one.');
  process.exit(1);
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const PORT = 9333;
const server = await preview({ root, preview: { port: 4174, strictPort: true }, logLevel: 'error' });
const url = server.resolvedUrls.local[0];
const profile = join(tmpdir(), `ukciv-smoke-${process.pid}`);
const browser = spawn(browserPath, ['--headless=new', '--disable-gpu', '--hide-scrollbars', `--remote-debugging-port=${PORT}`,
  `--user-data-dir=${profile}`, 'about:blank'], { stdio: 'ignore' });

let failed = false;
const problems = [];
try {
  let targets = [];
  for (let i = 0; i < 100 && !targets.length; i++) {
    try { targets = (await (await fetch(`http://127.0.0.1:${PORT}/json`)).json()).filter((t) => t.type === 'page'); } catch { /* starting */ }
    if (!targets.length) await sleep(200);
  }
  const ws = new WebSocket(targets[0].webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let id = 0;
  const waiting = new Map();
  ws.addEventListener('message', (e) => {
    const m = JSON.parse(e.data);
    if (m.id && waiting.has(m.id)) { waiting.get(m.id)(m); waiting.delete(m.id); }
    if (m.method === 'Runtime.exceptionThrown') problems.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text);
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') problems.push(m.params.args.map((a) => a.value ?? a.description).join(' '));
  });
  const send = (method, params = {}) => new Promise((r) => { const n = ++id; waiting.set(n, r); ws.send(JSON.stringify({ id: n, method, params })); });
  const js = async (expr) => (await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })).result?.result?.value;
  const until = async (what, expr, ms = 30000) => {
    for (const t = Date.now(); Date.now() - t < ms; await sleep(200)) if (await js(expr)) return;
    throw new Error(`timed out waiting for ${what}`);
  };
  const shot = async (name) => {
    const r = await send('Page.captureScreenshot', { format: 'png' });
    writeFileSync(join(out, `${name}.png`), Buffer.from(r.result.data, 'base64'));
  };
  const click = (selector) => `document.querySelector(${JSON.stringify(selector)}).dispatchEvent(new MouseEvent('click', {bubbles: true}))`;
  const status = () => js(`document.getElementById('loading').textContent`);

  rmSync(out, { recursive: true, force: true });
  mkdirSync(out, { recursive: true });
  await send('Runtime.enable');
  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 1400, height: 1000, deviceScaleFactor: 1, mobile: false });

  await send('Page.navigate', { url });
  await until('the releases', `document.querySelectorAll('#view-timeline svg .bar').length >= 30`);
  await js(click('#view-timeline svg .bar'));
  await until('a release\u2019s files', `document.querySelector('#side table')`);
  await shot('1-releases');
  console.log(`releases: ${await status()}`);

  await js(`location.hash = 'matrix'`);
  await until('the pay matrix', `document.querySelectorAll('#view-matrix rect.cell').length === 9375`);
  await js(`document.getElementById('side').replaceChildren()`);
  await js(`[...document.querySelectorAll('#view-matrix rect.cell')].find((c) => c.getAttribute('fill') === '#5f6670').dispatchEvent(new MouseEvent('click', {bubbles: true}))`);
  await until('a receipt', `document.querySelector('#side h2')?.textContent === 'no figure'`);
  await shot('2-missing-pay');
  console.log(`missing values: ${await status()}`);

  await js(`location.hash = 'benefits'`);
  await until('the demonstrations', `document.querySelectorAll('#view-benefits .card').length === 7`);
  await js(click('#view-benefits > button'));
  await until('every demonstration to run', `document.querySelectorAll('#view-benefits .card .out table').length === 7`, 60000);
  const shapes = await js(`[...document.querySelectorAll('#view-benefits .card')][4].querySelector('table').innerText`);
  if (!/yes[\s\S]*no/.test(shapes)) problems.push(`the SHACL demonstration should conform, then not: ${shapes}`);
  await shot('3-what-rdf-adds');
  console.log(`what RDF adds: ${await status()}`);
  ws.close();
} catch (err) {
  problems.push(String(err.message ?? err));
} finally {
  browser.kill();
  await server.close();
  rmSync(profile, { recursive: true, force: true, maxRetries: 5 });
}
if (problems.length) {
  failed = true;
  console.error(`FAILED:\n  ${problems.join('\n  ')}`);
}
console.log(`screenshots in ${out}`);
process.exit(failed ? 1 : 0);
