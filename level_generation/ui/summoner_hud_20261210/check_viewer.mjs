// Headless check of viewer.html and every index.html view: console errors, exceptions and failed loads.
// Usage: node level_generation/ui/summoner_hud_20261210/check_viewer.mjs
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const HERE = '/home/pjasicek/github/OpenYAMM/level_generation/ui/summoner_hud_20261210';
const profile = mkdtempSync(join(tmpdir(), 'summoner-viewer-check-'));
const port = 9300 + Math.floor(Math.random() * 500);
const chrome = spawn('google-chrome', ['--headless=new', '--no-sandbox', '--disable-gpu', '--allow-file-access-from-files', `--user-data-dir=${profile}`,
  `--remote-debugging-port=${port}`, '--window-size=1600,1000', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const finish = (code) => { chrome.kill('SIGKILL'); try { rmSync(profile, { recursive: true, force: true }); } catch {} process.exit(code); };

let target;
for (let i = 0; i < 50 && !target; i++)
{
  await sleep(200);
  try { target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find((t) => t.type === 'page'); } catch {}
}
if (!target) { console.error('Chrome did not start'); finish(2); }
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
let id = 0;
const pending = new Map();
let errors = [];
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg.result); pending.delete(msg.id); }
  if (msg.method === 'Runtime.exceptionThrown') errors.push('exception: ' + (msg.params.exceptionDetails.exception?.description || msg.params.exceptionDetails.text));
  if (msg.method === 'Runtime.consoleAPICalled' && msg.params.type === 'error') errors.push('console: ' + msg.params.args.map((a) => a.value ?? a.description).join(' '));
  if (msg.method === 'Log.entryAdded' && msg.params.entry.level === 'error') errors.push('log: ' + msg.params.entry.text + ' ' + (msg.params.entry.url || ''));
  if (msg.method === 'Network.loadingFailed' && !msg.params.canceled) errors.push('load failed: ' + msg.params.errorText + ' ' + msg.params.requestId);
};
const send = (method, params = {}) => new Promise((resolve) => { const n = ++id; pending.set(n, resolve); ws.send(JSON.stringify({ id: n, method, params })); });
await send('Runtime.enable');
await send('Log.enable');
await send('Network.enable');
await send('Page.enable');
const evaluate = async (expr) => (await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true })).result?.value;

let failures = 0;
const report = (what) => {
  if (errors.length) { failures++; console.log(`FAIL ${what}`); errors.forEach((e) => console.log('   ' + e)); }
  errors = [];
};

// 1. the viewer: load, then click every view, state, width, mode and menu button
await send('Page.navigate', { url: `file://${HERE}/viewer.html` });
await sleep(2500);
report('viewer.html load');
const views = await evaluate(`[...document.querySelectorAll('#viewRow button, #globalRow button')].length`);
let combos = 0;
for (let v = 0; v < views; v++)
{
  await evaluate(`document.querySelectorAll('#viewRow button, #globalRow button')[${v}].click()`);
  await sleep(600);
  for (const row of ['stateRow', 'aspectRow', 'modeRow', 'openRow'])
  {
    const n = await evaluate(`[...document.querySelectorAll('#${row} button')].length`);
    for (let i = 0; i < n; i++)
    {
      await evaluate(`document.querySelectorAll('#${row} button')[${i}].click()`);
      await sleep(350);
      combos++;
    }
  }
  const frameOk = await evaluate(`(() => { const d = document.getElementById('frame').contentDocument; return !!(d && d.querySelector('#stage')); })()`);
  if (!frameOk) errors.push('frame: no #stage rendered');
  const title = await evaluate(`document.querySelector('#infoView h3').textContent`);
  report(`viewer view ${v} (${title})`);
}
const galleryImgs = await evaluate(`(async () => { const imgs = [...document.querySelectorAll('#gallery img')];
  imgs.forEach((i) => i.loading = 'eager');
  await Promise.all(imgs.map((i) => i.complete ? 0 : new Promise((r) => { i.onload = r; i.onerror = r; })));
  return [imgs.length, imgs.filter((i) => !i.naturalWidth).map((i) => i.src)]; })()`);
if (galleryImgs[1].length) errors.push('broken captures: ' + galleryImgs[1].join(', '));
report('gallery');

// 2. every index.html view of the manifest, chrome on (not export), so the controls run too
const manifest = readFileSync(`${HERE}/captures/manifest.js`, 'utf8');
const queries = [...manifest.matchAll(/query: '([^']+)'/g)].map((m) => m[1]);
for (const qs of queries)
{
  await send('Page.navigate', { url: `file://${HERE}/index.html?${qs}` });
  await sleep(700);
  const broken = await evaluate(`[...document.images].filter((i) => i.complete && !i.naturalWidth).map((i) => i.src)`);
  if (broken && broken.length) errors.push('broken images: ' + broken.join(', '));
  report(`index.html?${qs}`);
}
console.log(`viewer: ${views} views, ${combos} switch clicks; gallery ${galleryImgs[0]} captures; index: ${queries.length} views; failures: ${failures}`);
finish(failures ? 1 : 0);
