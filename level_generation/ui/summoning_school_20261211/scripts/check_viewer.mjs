// Loads the review page in headless Chrome and checks it: every image loaded, no script error, the book has its 11
// spell buttons, the capture switch shows both window shapes. Saves a full-page screenshot and one with a spell hovered.
// Usage: node check_viewer.mjs <url> <screenshot.png>
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const url = process.argv[2];
const shot = process.argv[3];
const profile = mkdtempSync(join(tmpdir(), 'summoning-viewer-'));
const port = 9800 + Math.floor(Math.random() * 150);
const chrome = spawn('google-chrome', ['--headless=new', '--no-sandbox', `--user-data-dir=${profile}`,
  `--remote-debugging-port=${port}`, '--window-size=1400,1000', 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const finish = code => { chrome.kill('SIGKILL'); try { rmSync(profile, { recursive: true, force: true }); } catch {} process.exit(code); };

let target;
for (let i = 0; i < 50 && !target; i++) {
  await sleep(200);
  try { target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(t => t.type === 'page'); } catch {}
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
  if (msg.method === 'Runtime.consoleAPICalled' && msg.params.type === 'error')
    errors.push(msg.params.args.map(a => a.value ?? a.description).join(' '));
  if (msg.method === 'Log.entryAdded' && msg.params.entry.level === 'error') errors.push(msg.params.entry.text);
};
const send = (method, params = {}) => new Promise(resolve => { const n = ++id; pending.set(n, resolve);
  ws.send(JSON.stringify({ id: n, method, params })); });
const evaluate = async expression => (await send('Runtime.evaluate', { expression, returnByValue: true,
  awaitPromise: true })).result.value;

await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');
await send('Page.navigate', { url });
await sleep(2500);
// Lazy images: scroll through the page so each one loads.
await evaluate(`(async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { scrollTo(0, y);
  await new Promise(r => setTimeout(r, 120)); } scrollTo(0, 0); })()`);
// Then make every lazy image load now and wait until all have settled (loaded or failed).
await evaluate(`(async () => { const images = [...document.images].filter(i => i.getAttribute('src'));
  images.forEach(i => { i.loading = 'eager'; });
  await Promise.all(images.map(i => i.decode().catch(() => {}))); })()`);
await sleep(500);
const report = await evaluate(`({
  images: document.images.length,
  broken: [...document.images].filter(i => i.getAttribute('src')).filter(i => !i.complete || !i.naturalWidth).map(i => i.getAttribute('src')),
  spells: document.querySelectorAll('#bookPage .sp').length,
  tabs: document.querySelectorAll('#bookPage > img').length - 1,
  ratios: [...document.querySelectorAll('#ratio .chip')].map(c => c.textContent),
  shots: document.querySelectorAll('#shots img').length,
  leaves: document.querySelectorAll('.leaf').length,
  detail: document.querySelector('#detail h2')?.textContent,
  overflow: document.documentElement.scrollWidth > innerWidth
})`);
// The other window shape's captures load too.
await evaluate(`document.querySelectorAll('#ratio .chip')[1]?.click()`);
await sleep(1200);
report.brokenOtherRatio = await evaluate(`[...document.querySelectorAll('#shots img')].filter(i => !i.complete ||
  !i.naturalWidth).map(i => i.getAttribute('src'))`);
await evaluate(`document.querySelectorAll('#ratio .chip')[0]?.click()`);
// Click the first spell: its lit picture shows and the panel names it.
await evaluate(`document.querySelector('#bookPage .sp').click()`);
await sleep(300);
report.clicked = await evaluate(`document.querySelector('#detail h2')?.textContent`);
report.errors = errors;
console.log(JSON.stringify(report, null, 1));
if (shot) {
  const metrics = await send('Page.getLayoutMetrics');
  const height = Math.ceil(metrics.cssContentSize.height);
  await send('Emulation.setDeviceMetricsOverride', { width: 1400, height, deviceScaleFactor: 1, mobile: false });
  await sleep(800);
  const result = await send('Page.captureScreenshot', { format: 'png' });
  writeFileSync(shot, Buffer.from(result.data, 'base64'));
  await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 900, deviceScaleFactor: 1, mobile: true });
  await sleep(800);
  report.mobileOverflow = await evaluate('document.documentElement.scrollWidth > innerWidth');
  const phone = await send('Page.captureScreenshot', { format: 'png' });
  writeFileSync(shot.replace(/\.png$/, '_phone.png'), Buffer.from(phone.data, 'base64'));
  console.log('mobile overflow', report.mobileOverflow);
}
const ok = !report.broken.length && !report.brokenOtherRatio.length && report.spells === 11 && !report.errors.length
  && !report.overflow && !report.mobileOverflow;
console.log(ok ? 'OK' : 'FAILED');
finish(ok ? 0 : 1);
