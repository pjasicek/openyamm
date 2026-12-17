// Loads the phase 6a review page in headless Chrome and checks it: no script error, every image loaded, both pages
// switch and every ability lights its detail. Saves a screenshot at 1400 px and one at 390 px (phone).
// Usage: node check_viewer.mjs <url> <screenshot.png> <phone.png>
// Chrome is killed on every exit path (normal end, signals, errors, an overall time limit), as in
// level_generation/creatures/claude_shared/check_viewer.mjs.
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const [url, shot, phone] = process.argv.slice(2);
if (!url || !shot || !phone) { console.error('usage: node check_viewer.mjs <url> <shot.png> <phone.png>'); process.exit(2); }
const profile = mkdtempSync(join(tmpdir(), 'fury-runes-viewer-'));
const port = 9800 + Math.floor(Math.random() * 150);
const chrome = spawn('google-chrome', ['--headless=new', '--no-sandbox', `--user-data-dir=${profile}`,
  `--remote-debugging-port=${port}`, '--window-size=1400,1000', 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const finish = code => { chrome.kill('SIGKILL'); try { rmSync(profile, { recursive: true, force: true }); } catch {}
  process.exit(code); };
for (const sig of ['SIGTERM', 'SIGINT', 'SIGHUP']) process.on(sig, () => finish(3));
process.on('uncaughtException', e => { console.error(e); finish(4); });
process.on('unhandledRejection', e => { console.error(e); finish(4); });
setTimeout(() => { console.error('check_viewer: overall time limit reached'); finish(5); }, 3 * 60 * 1000).unref();

let target;
for (let i = 0; i < 50 && !target; i++) {
  await sleep(200);
  try { target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(t => t.type === 'page'); }
  catch {}
}
if (!target) { console.error('Chrome did not start'); finish(2); }
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
let id = 0; const pending = new Map(); const errors = [];
ws.onmessage = event => {
  const msg = JSON.parse(event.data);
  if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg.result); pending.delete(msg.id); }
  if (msg.method === 'Runtime.exceptionThrown') errors.push(msg.params.exceptionDetails.exception?.description
    || msg.params.exceptionDetails.text);
  if (msg.method === 'Log.entryAdded' && msg.params.entry.level === 'error')
    errors.push(msg.params.entry.text + ' ' + (msg.params.entry.url || ''));
};
const send = (method, params = {}) => new Promise(r => { const n = ++id; pending.set(n, r);
  ws.send(JSON.stringify({ id: n, method, params })); });
const evaluate = async expression => (await send('Runtime.evaluate', { expression, returnByValue: true,
  awaitPromise: true })).result.value;

await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');
await send('Page.navigate', { url });
await sleep(3000);
// Load every lazy image, then count the broken ones.
await evaluate(`(async () => { document.querySelectorAll('img').forEach(i => i.loading = 'eager');
  await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; })));
  return 1; })()`);
const report = {};
for (const page of JSON.parse(await evaluate(`JSON.stringify([...document.querySelectorAll('#pages .chip')].map(c => c.dataset.k))`))) {
  report[page] = JSON.parse(await evaluate(`(async () => {
    document.querySelector('#pages .chip[data-k="${page}"]').click();
    await new Promise(r => setTimeout(r, 400));
    const names = [];
    for (const b of document.querySelectorAll('#bookPage .sp')) { b.click(); names.push(document.querySelector('#detail h2').textContent); }
    await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; })));
    return JSON.stringify(names); })()`));
}
const shotsPerRatio = JSON.parse(await evaluate(`(async () => { const out = {};
  for (const c of document.querySelectorAll('#ratio .chip')) { c.click(); await new Promise(r => setTimeout(r, 200));
    out[c.dataset.k] = document.querySelectorAll('#shots img').length; }
  document.querySelector('#ratio .chip').click(); document.querySelector('#pages .chip').click();
  document.querySelectorAll('img').forEach(i => i.loading = 'eager');
  await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; })));
  return JSON.stringify(out); })()`));
const broken = JSON.parse(await evaluate(`JSON.stringify([...document.images].filter(i => i.getAttribute('src') && !i.naturalWidth).map(i => i.getAttribute('src')))`));
const images = await evaluate('document.images.length');
await sleep(500);
const one = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true,
  clip: { x: 0, y: 0, width: 1400, height: 1000, scale: 1 } });
writeFileSync(shot, Buffer.from(one.data, 'base64'));
await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
await sleep(800);
const wide = await evaluate('(() => { window.scrollTo(1000, window.scrollY); const x = window.scrollX; window.scrollTo(0, 0); return 390 + x; })()');
const overflow = JSON.parse(await evaluate(`JSON.stringify([...document.querySelectorAll("body *")].filter(e => e.getBoundingClientRect().right > 391 && !e.closest(".scroll")).slice(0, 5).map(e => e.tagName + "." + e.className + " " + Math.round(e.getBoundingClientRect().right)))`));
const two = await send('Page.captureScreenshot', { format: 'png' });
writeFileSync(phone, Buffer.from(two.data, 'base64'));
console.log(JSON.stringify({ pages: report, captures: shotsPerRatio, images, broken, phoneScrollWidth: wide, overflow, errors }, null, 1));
finish(errors.length || broken.length || wide > 390 ? 1 : 0);
