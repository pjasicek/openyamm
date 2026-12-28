// Captures every variant and state of mock.html to captures/ and checks viewer.html on desktop and phone.
// Usage: node check_mockups.mjs. Exit 0 only when nothing is wrong. Chrome is killed on every exit.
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

const profile = mkdtempSync(join(tmpdir(), 'level-row-check-'));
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
setTimeout(() => { console.error('check_mockups: overall time limit reached'); finish(5); }, 55 * 1000).unref();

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
  const shot = await send('Page.captureScreenshot', { format: 'jpeg', quality: 88 });
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, Buffer.from(shot.data, 'base64'));
};
const open = async url => {
  await send('Page.navigate', { url });
  for (let i = 0; i < 100; i++) {
    await sleep(100);
    if (await evaluate("document.readyState === 'complete'")) break;
  }
  await evaluate(`Promise.race([new Promise(r => setTimeout(r, 5000)), document.fonts.ready.then(() => Promise.all([...document.images]
    .map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))))])`);
  await sleep(150);
};

let failures = 0;
const note = (name, issues) => { failures += issues.length ? 1 : 0; console.log(name, issues.length ? issues : 'ok'); };
const ready = async value => {
  for (let i = 0; i < 80; i++) { if (await evaluate('document.body.dataset.ready') === value) return []; await sleep(50); }
  return [`never drew ${value}`];
};
await viewport(1600, 900);
await open(`${base}mock.html#a-two`);
const keys = await evaluate('Object.keys(VARIANTS).flatMap(v => Object.keys(STATES).map(s => `${v}-${s}`))');
for (const key of keys) {
  errors = [];
  await evaluate(`location.hash = '${key}'`);
  const issues = await ready(`#${key}`);
  await sleep(60);
  if (CAPTURES) await capture(join(HERE, 'captures', `${key}.jpg`));
  note(key, [...issues, ...errors]);
}
for (const [name, w, h] of [['viewer', 1240, 1500], ['viewer-phone', 400, 900]]) {
  await viewport(w, h);
  errors = [];
  await open(`${base}viewer.html`);
  const issues = await ready('a-two');
  await capture(`${process.env.SHOTS || HERE}/${name}.jpg`);
  await evaluate("document.getElementById('state-high').click(); document.getElementById('row-c').click()");
  issues.push(...await ready('c-high'));
  await sleep(300);
  await capture(`${process.env.SHOTS || HERE}/${name}-high.jpg`);
  const fit = await evaluate("document.getElementById('fit').textContent");
  if (await evaluate("document.getElementById('full').getAttribute('href')") !== 'mock.html#c-high') issues.push('wrong full-size link');
  if (await evaluate('document.documentElement.scrollWidth - innerWidth') > 0) issues.push('sideways overflow');
  note(`${name} (${fit})`, [...issues, ...errors]);
}
console.log(failures ? `${failures} problem(s)` : 'all ok');
finish(failures ? 1 : 0);
