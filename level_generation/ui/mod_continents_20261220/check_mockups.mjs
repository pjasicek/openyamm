// Check every mod continent mockup state in headless Chrome and capture it.
// Usage: node level_generation/ui/mod_continents_20261220/check_mockups.mjs [--no-captures]
// Serves this folder from an in-process HTTP server (fonts do not load from file://), opens each state at 1600x900
// (and a few at an Android-like 2400x1080 window scaled to 1200x540), and reports images that failed, elements outside
// the 1600x900 stage and script errors. Then the viewer at 1600x900 and at a 412x915 phone: no sideways overflow,
// every state reachable. Writes captures/<screen>-<state>.png, captures/android/*.png, captures/viewer*.png and
// check_report.json. Exit 0 only when nothing is wrong. Chrome is killed on every exit path (AGENTS.md).
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, extname, join, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const CAPTURES = !process.argv.includes('--no-captures');
const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.png': 'image/png',
  '.jpg': 'image/jpeg', '.ttf': 'font/ttf', '.json': 'application/json', '.txt': 'text/plain' };
const server = createServer((req, res) => {
  const path = normalize(join(HERE, decodeURIComponent(new URL(req.url, 'http://x').pathname)));
  if (!path.startsWith(HERE) || !existsSync(path)) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'content-type': TYPES[extname(path)] || 'application/octet-stream' });
  res.end(readFileSync(path));
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const base = `http://127.0.0.1:${server.address().port}/`;

const profile = mkdtempSync(join(tmpdir(), 'mod-continents-check-'));
const port = 9300 + Math.floor(Math.random() * 500);
const chrome = spawn('google-chrome', ['--headless=new', '--no-sandbox', '--hide-scrollbars', `--user-data-dir=${profile}`,
  `--remote-debugging-port=${port}`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const finish = code => {
  chrome.kill('SIGKILL');
  server.close();
  try { rmSync(profile, { recursive: true, force: true }); } catch {}
  process.exit(code);
};
for (const sig of ['SIGTERM', 'SIGINT', 'SIGHUP']) process.on(sig, () => finish(3));
process.on('uncaughtException', e => { console.error(e); finish(4); });
process.on('unhandledRejection', e => { console.error(e); finish(4); });
setTimeout(() => { console.error('check_mockups: overall time limit reached'); finish(5); }, 6 * 60 * 1000).unref();

let target;
for (let i = 0; i < 50 && !target; i++) {
  await sleep(200);
  try { target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(t => t.type === 'page'); } catch {}
}
if (!target) { console.error('Chrome did not start'); finish(2); }
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
let id = 0; const pending = new Map(); let errors = [];
ws.onmessage = event => {
  const msg = JSON.parse(event.data);
  if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg.result); pending.delete(msg.id); }
  if (msg.method === 'Runtime.exceptionThrown') errors.push(msg.params.exceptionDetails.exception?.description || msg.params.exceptionDetails.text);
  if (msg.method === 'Log.entryAdded' && msg.params.entry.level === 'error') errors.push(`${msg.params.entry.text} ${msg.params.entry.url || ''}`);
};
const send = (method, params = {}) => new Promise(r => { const n = ++id; pending.set(n, r); ws.send(JSON.stringify({ id: n, method, params })); });
const evaluate = async expression => (await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })).result.value;
await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');
const viewport = (width, height) => send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false });
const capture = async file => {
  const shot = await send('Page.captureScreenshot', { format: 'png' });
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, Buffer.from(shot.data, 'base64'));
};
const open = async url => {
  await send('Page.navigate', { url });
  for (let i = 0; i < 100; i++) {
    await sleep(100);
    if (await evaluate("document.readyState === 'complete' && document.body && document.body.dataset.ready === 'true'")) break;
  }
  await evaluate(`Promise.race([new Promise(r => setTimeout(r, 5000)), document.fonts.ready.then(() => Promise.all([...document.images]
    .map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))))])`);
  await sleep(150);
};

const PROBE = `(() => {
  const stage = document.getElementById('stage');
  const sr = stage.getBoundingClientRect();
  const tol = 1.5;
  const name = el => el.tagName.toLowerCase() + (typeof el.className === 'string' && el.className ? '.' + el.className.trim().split(/\\s+/).join('.') : '')
    + (el.textContent.trim() ? ' "' + el.textContent.trim().slice(0, 40) + '"' : '');
  const issues = [], badImages = [];
  for (const el of stage.querySelectorAll('*')) {
    const b = el.getBoundingClientRect();
    if (!b.width && !b.height) continue;
    if (el.tagName === 'IMG' && !(el.complete && el.naturalWidth)) badImages.push(el.getAttribute('src'));
    const clip = el.parentElement && el.parentElement.closest('[style*="overflow:hidden"]');
    if (clip && b.top >= clip.getBoundingClientRect().bottom - tol) continue;
    if (b.left < sr.left - tol || b.top < sr.top - tol || b.right > sr.right + tol || b.bottom > sr.bottom + tol)
      issues.push({ kind: 'outside stage', el: name(el) });
  }
  const bg = [...stage.querySelectorAll('[style*="url("], .btn')].map(el => getComputedStyle(el).backgroundImage)
    .filter(v => v && v !== 'none').length;
  return { issues, badImages, backgrounds: bg };
})()`;

const ANDROID = ['town_portal-open', 'town_portal-page', 'pedestal-open', 'new_game-strip', 'new_game-list'];
const report = { base, desktop: [], android: [], viewer: [] };
let failures = 0;
await viewport(1600, 900);
await open(`${base}new_game.html`);
const STATES = JSON.parse(await evaluate(`JSON.stringify(Object.fromEntries(Object.entries(MC.SCREENS)
  .map(([k, v]) => [k, Object.keys(v.states)])))`));
for (const [label, w, h, list] of [['desktop', 1600, 900, report.desktop], ['android', 1200, 540, report.android]]) {
  await viewport(w, h);
  for (const [screen, states] of Object.entries(STATES)) {
    for (const state of states) {
      const key = `${screen}-${state}`;
      if (label === 'android' && !ANDROID.includes(key)) continue;
      errors = [];
      await open(`${base}${screen}.html#${state}`);
      const result = await evaluate(PROBE);
      result.errors = errors;
      const bad = result.issues.length + result.badImages.length + result.errors.length;
      failures += bad ? 1 : 0;
      list.push({ screen, state, ...result });
      if (CAPTURES) await capture(join(HERE, 'captures', label === 'desktop' ? '' : 'android', `${key}.png`));
      console.log(`${label} ${key}: ${bad ? 'PROBLEMS' : 'ok'}`);
      for (const i of result.issues) console.log('   ', JSON.stringify(i));
      for (const i of result.badImages) console.log('    image failed', i);
      for (const e of result.errors) console.log('    error', e);
    }
  }
}

for (const [w, h] of [[1600, 900], [412, 915]]) {
  await viewport(w, h);
  errors = [];
  await open(`${base}viewer.html`);
  const total = await evaluate('document.querySelectorAll("[data-key]").length');
  const visited = [];
  for (let i = 0; i < total; i++) {
    const key = await evaluate(`(() => { const b = document.querySelectorAll('[data-key]')[${i}]; b.click(); return b.dataset.key; })()`);
    let ok = false;
    for (let t = 0; t < 40 && !ok; t++) {
      await sleep(100);
      ok = await evaluate(`(() => { const f = document.getElementById('live'); const d = f.contentDocument;
        const [screen, state] = ${JSON.stringify(key)}.split('~');
        return !!(d && d.body && d.body.dataset.ready === 'true' && d.body.dataset.state === state
          && f.src.includes(screen + '.html')); })()`);
    }
    visited.push({ key, ok });
  }
  await evaluate(`document.querySelector('[data-key]').click()`);
  await sleep(800);
  const overflow = await evaluate('Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - innerWidth');
  const failed = visited.filter(v => !v.ok);
  const bad = overflow > 0 || failed.length || errors.length;
  failures += bad ? 1 : 0;
  report.viewer.push({ width: w, height: h, states: total, overflow, failed, errors });
  console.log(`viewer ${w}x${h}: ${total} states, sideways overflow ${overflow}px, failed ${failed.length}, errors ${errors.length}`);
  for (const e of errors) console.log('    error', e);
  if (CAPTURES) await capture(join(HERE, 'captures', w > 1000 ? 'viewer.png' : 'viewer-phone.png'));
}
writeFileSync(join(HERE, 'check_report.json'), `${JSON.stringify(report, null, 1)}\n`);
console.log(failures ? `${failures} page(s) with problems` : 'all states ok');
finish(failures ? 1 : 0);
