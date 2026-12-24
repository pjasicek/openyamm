// Opens every state of mock.html in headless Chrome at 1600x900, captures it to captures/ and reports script errors,
// boxes outside the stage and text that does not fit its row; clicks through the main flow; then checks viewer.html on
// desktop and phone. Usage: node check_mockups.mjs. Exit 0 only when nothing is wrong. Chrome is killed on every exit.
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

const profile = mkdtempSync(join(tmpdir(), 'one-hero-check-'));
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

const PROBE = `(() => {
  const out = [];
  for (const el of document.querySelectorAll('#stage *')) {
    const b = el.getBoundingClientRect();
    if (b.width && (b.left < -1 || b.top < -1 || b.right > 1601 || b.bottom > 901)) out.push('outside: ' + el.className);
    if (el.matches('.row, .btn, .tog, .pop') && (el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1))
      out.push('overflow: ' + el.textContent.trim().slice(0, 40) + ' ' + el.scrollHeight + '>' + el.clientHeight);
  }
  const boxes = [...document.querySelectorAll('.row')].map(r => r.getBoundingClientRect());
  boxes.forEach((r, i) => { if (i && r.top < boxes[i - 1].bottom) out.push('rows overlap'); });
  return out;
})()`;
let failures = 0;
const note = (name, issues) => { failures += issues.length ? 1 : 0; console.log(name, issues.length ? issues : 'ok'); };
await viewport(1600, 900);
await open(`${base}mock.html`);
const keys = await evaluate('Object.values(MOCK.SCREENS).flatMap(s => Object.keys(s.states))');
for (const key of keys) {
  errors = [];
  await evaluate(`location.hash = '${key}'`);
  await sleep(120);
  await evaluate("document.fonts.ready.then(() => new Promise(r => { const i = new Image(); i.onload = i.onerror = r; i.src = document.getElementById('stage').style.backgroundImage.slice(5, -2); })).then(() => 1)");
  note(key, [...await evaluate(PROBE), ...errors]);
  if (CAPTURES) await capture(join(HERE, 'captures', `${key}.jpg`));
}
const flow = async (start, steps) => {
  await evaluate(`location.hash = '${start}'`); await sleep(100);
  const issues = [];
  for (const go of steps) {
    const hit = await evaluate(`(() => { const b = document.querySelector('[data-go="${go}"]:not(.veil)'); if (b) b.click(); return !!b; })()`);
    await sleep(100);
    if (!hit || await evaluate('location.hash') !== '#' + go) issues.push('dead step ' + go);
  }
  note(`flow ${start}`, issues);
};
await flow('party', ['solo', 'compare-solo', 'solo', 'lone', 'compare-lone', 'lone', 'party']);
await flow('b-none', ['b-solo', 'b-lone', 'b-none']);
for (const [name, w, h] of [['viewer', 1600, 900], ['viewer-phone', 412, 915]]) {
  await viewport(w, h);
  errors = [];
  await open(`${base}viewer.html`);
  await evaluate("document.querySelector('[data-key=lone]').click()");
  await sleep(500);
  const issues = [...errors];
  if (await evaluate('document.documentElement.scrollWidth - innerWidth') > 0) issues.push('sideways overflow');
  if (await evaluate("document.getElementById('live').contentWindow.location.hash") !== '#lone') issues.push('viewer did not switch');
  await evaluate(`document.getElementById('live').contentDocument.querySelector('[data-go="solo"]').click()`);
  await sleep(300);
  if (await evaluate("document.querySelector('[aria-current=true]').dataset.key") !== 'solo') issues.push('viewer did not follow the mockup');
  note(name, issues);
  if (CAPTURES) await capture(`${process.env.SHOTS || HERE}/${name}.jpg`);
}
console.log(failures ? `${failures} problem(s)` : 'all ok');
finish(failures ? 1 : 0);
