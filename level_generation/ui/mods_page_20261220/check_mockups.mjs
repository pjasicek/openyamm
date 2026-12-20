// Check every Mods page mockup state in headless Chrome and capture it.
// Usage: node level_generation/ui/mods_page_20261220/check_mockups.mjs [--no-captures]
// Serves this folder from an in-process HTTP server (fonts do not load from file://), opens each screen at
// 1600x900 and at an Android-like 1200x540 (20:9), and reports, per state: elements outside the canvas, clipped
// text, children that escape their parent, truncated names (ellipsis, informational), images that failed and script
// errors. Then the viewer at 1600x900 and at a 412x915 phone: no sideways overflow, every state reachable.
// Writes captures/<screen>-<state>.png, captures/android/<screen>-<state>.png for a few states, captures/viewer*.png
// and check_report.json. Exit 0 only when nothing is wrong. Chrome is killed on every exit path (AGENTS.md).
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

const profile = mkdtempSync(join(tmpdir(), 'mods-mockup-check-'));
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
setTimeout(() => { console.error('check_mockups: overall time limit reached'); finish(5); }, 10 * 60 * 1000).unref();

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
  // Lazy images below the fold never load headless, so wait only for eager ones, and never longer than 5 seconds.
  await evaluate(`Promise.race([new Promise(r => setTimeout(r, 5000)), document.fonts.ready.then(() => Promise.all([...document.images]
    .filter(i => i.loading !== 'lazy').map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))))])`);
  await sleep(150);
};

// The probe: positions in canvas units (the stage is scaled to fit the window).
const PROBE = `(() => {
  const stage = document.getElementById('stage');
  const sr = stage.getBoundingClientRect();
  const k = sr.width / 1600;
  const name = el => el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\\s+/).join('.') : '')
    + (el.textContent.trim() ? ' "' + el.textContent.trim().slice(0, 40) + '"' : '');
  const issues = []; const truncated = []; const badImages = [];
  const tol = 1.5 * k;
  for (const el of stage.querySelectorAll('*')) {
    const box = el.getBoundingClientRect();
    if (!box.width && !box.height) continue;
    const cs = getComputedStyle(el);
    const clip = el.parentElement && el.parentElement.closest('.scroll');
    // Inside a scrolling list only the part within the list's box is on screen.
    const cb = clip && clip.getBoundingClientRect();
    const r = cb ? { left: box.left, right: box.right, top: Math.max(box.top, cb.top), bottom: Math.min(box.bottom, cb.bottom) } : box;
    if (el.tagName === 'IMG' && !(el.complete && el.naturalWidth)) badImages.push(el.getAttribute('src'));
    const hiddenByScroll = cb && box.top >= cb.bottom - tol;
    if (!hiddenByScroll && (r.left < sr.left - tol || r.top < sr.top - tol || r.right > sr.right + tol || r.bottom > sr.bottom + tol))
      issues.push({ kind: 'outside canvas', el: name(el) });
    const ellipsis = cs.textOverflow === 'ellipsis' || cs.webkitLineClamp !== 'none';
    if (!el.classList.contains('scroll') && cs.overflow !== 'visible' && (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1)) {
      if (ellipsis) truncated.push(name(el)); else if (!el.closest('.thumb')) issues.push({ kind: 'clipped', el: name(el) });
    }
    const p = el.parentElement;
    if (p && p !== stage && !el.matches('.dot, .menu, .menu *, .badge.sample')) {
      const pr = p.getBoundingClientRect();
      const pcs = getComputedStyle(p);
      const sideways = box.left < pr.left - tol || box.right > pr.right + tol;
      const below = box.bottom > pr.bottom + tol || box.top < pr.top - tol;
      if (sideways && pcs.display !== 'inline') issues.push({ kind: 'escapes parent sideways', el: name(el), parent: name(p).slice(0, 60) });
      else if (below && !clip && !p.classList.contains('scroll') && pcs.display !== 'inline' && cs.display !== 'inline')
        issues.push({ kind: 'escapes parent vertically', el: name(el), parent: name(p).slice(0, 60) });
    }
  }
  // Interactive-looking targets: their smallest size in canvas units.
  const targets = [...stage.querySelectorAll('.btn, .sq, .toggle, .tab, .chip, .select, .card, .row, .save, .arrow, .gallery .thumb')]
    .map(el => { const r = el.getBoundingClientRect(); return { el: name(el).slice(0, 50), w: Math.round(r.width / k), h: Math.round(r.height / k) }; });
  targets.sort((a, b) => Math.min(a.w, a.h) - Math.min(b.w, b.h));
  return { issues, truncated, badImages, smallest: targets.slice(0, 3) };
})()`;

const screens = ['menu', 'installed', 'browse', 'load'];
const ANDROID = ['installed-list', 'installed-restart', 'browse-grid', 'browse-card', 'browse-cardmore', 'load-missing'];
const report = { base, desktop: [], android: [], viewer: [] };
let failures = 0;
await viewport(1600, 900);
await open(`${base}menu.html`);
const STATES = JSON.parse(await evaluate(`JSON.stringify(Object.fromEntries(Object.entries(window.MODS_MOCKUP.SCREENS)
  .map(([k, v]) => [k, Object.keys(v.states)])))`));
for (const [label, w, h, list] of [['desktop', 1600, 900, report.desktop], ['android', 1200, 540, report.android]]) {
  await viewport(w, h);
  for (const screen of screens) {
    for (const state of STATES[screen]) {
      errors = [];
      await open(`${base}${screen}.html#${state}`);
      const result = await evaluate(PROBE);
      result.errors = errors;
      const bad = result.issues.length + result.badImages.length + result.errors.length;
      failures += bad ? 1 : 0;
      list.push({ screen, state, ...result });
      const key = `${screen}-${state}`;
      if (CAPTURES && (label === 'desktop' || ANDROID.includes(key)))
        await capture(join(HERE, 'captures', label === 'desktop' ? '' : 'android', `${key}.png`));
      console.log(`${label} ${key}: ${bad ? 'PROBLEMS' : 'ok'}${result.truncated.length ? ` (truncated: ${result.truncated.length})` : ''}`
        + `  smallest target ${result.smallest[0] ? `${result.smallest[0].w}x${result.smallest[0].h} ${result.smallest[0].el}` : '-'}`);
      for (const i of result.issues) console.log('   ', JSON.stringify(i));
      for (const i of result.badImages) console.log('    image failed', i);
      for (const e of result.errors) console.log('    error', e);
    }
  }
}

// The viewer: no sideways overflow at either width, and every state button switches the live frame.
for (const [w, h] of [[1600, 900], [412, 915]]) {
  await viewport(w, h);
  errors = [];
  await open(`${base}viewer.html`);
  const total = await evaluate('document.querySelectorAll("[data-key]").length');
  const visited = [];
  for (let i = 0; i < total; i++) {
    const key = await evaluate(`(() => { const b = document.querySelectorAll('[data-key]')[${i}]; b.click(); return b.dataset.key; })()`);
    let ok = false;
    for (let t = 0; t < 30 && !ok; t++) {
      await sleep(100);
      ok = await evaluate(`(() => { const f = document.getElementById('live'); const d = f.contentDocument;
        const want = ${JSON.stringify(key)}.split('-').slice(1).join('-');
        return !!(d && d.body && d.body.dataset.ready === 'true' && d.body.dataset.state === want); })()`);
    }
    visited.push({ key, ok });
  }
  await evaluate(`document.querySelector('[data-key]').click()`);
  await sleep(600);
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
