// Lane L8 copy of check_composite.mjs with ONLY=<id,id> to open a subset of families (diagnosis only).
// Load the Rise of Baa composite viewer in headless Chrome at desktop size, open each family, and report what the
// embedded family viewer (the iframe) shows: its #error text, whether that is hidden, its ready flag and console
// errors. check_viewer.mjs on the composite page alone does not look inside the iframe.
// Usage: node check_composite.mjs <composite url> [wait seconds per family] [screenshot dir]
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const base = process.argv[2];
const waitS = Number(process.argv[3] || 40);
const shotDir = process.argv[4] || '';
const profile = mkdtempSync(join(tmpdir(), 'composite-check-'));
const port = 9800 + Math.floor(Math.random() * 150);
const chrome = spawn('google-chrome', ['--headless=new', '--no-sandbox', '--use-angle=swiftshader',
  '--enable-unsafe-swiftshader', '--window-size=1920,1080', `--user-data-dir=${profile}`,
  `--remote-debugging-port=${port}`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const finish = code => { chrome.kill('SIGKILL'); try { rmSync(profile, { recursive: true, force: true }); } catch {} process.exit(code); };
// Never leave Chrome behind: a crash, a signal (timeout, tool time limit) or a hang must still kill it.
for (const sig of ['SIGTERM', 'SIGINT', 'SIGHUP']) process.on(sig, () => finish(3));
process.on('uncaughtException', e => { console.error(e); finish(4); });
process.on('unhandledRejection', e => { console.error(e); finish(4); });
setTimeout(() => { console.error('check_composite_only: overall time limit reached'); finish(5); }, 30 * 60 * 1000).unref();

let target;
for (let i = 0; i < 50 && !target; i++) {
  await sleep(200);
  try { target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(t => t.type === 'page'); } catch {}
}
if (!target) { console.error('Chrome did not start'); finish(2); }
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
let id = 0; const pending = new Map(); const consoleErrors = [];
ws.onmessage = event => {
  const msg = JSON.parse(event.data);
  if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg.result); pending.delete(msg.id); }
  if (msg.method === 'Runtime.exceptionThrown') consoleErrors.push(msg.params.exceptionDetails.exception?.description
    || msg.params.exceptionDetails.text);
  if (msg.method === 'Runtime.consoleAPICalled' && msg.params.type === 'error')
    consoleErrors.push(msg.params.args.map(a => a.value ?? a.description).join(' '));
  if (msg.method === 'Log.entryAdded' && msg.params.entry.level === 'error')
    consoleErrors.push(`${msg.params.entry.text} ${msg.params.entry.url || ''}`);
};
const send = (method, params = {}) => new Promise(resolve => {
  const n = ++id; pending.set(n, resolve); ws.send(JSON.stringify({ id: n, method, params }));
});
const evaluate = async expr => (await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true }))?.result?.value;

await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url: base });
await sleep(3000);
const only = (process.env.ONLY || '').split(',').filter(Boolean);
const allIds = await evaluate(`(async () => { const m = await (await fetch('families.json')).json();
  return m.families.filter(f => f.status !== 'superseded').map(f => f.id); })()`) || [];
const ids = only.length ? only : allIds;
const inner = `(() => { const f = document.getElementById('viewer'); if (!f) return {iframe: false};
  const d = f.contentDocument; if (!d) return {iframe: true, doc: false};
  const e = d.getElementById('error');
  return {iframe: true, src: f.getAttribute('src'), error: e ? e.textContent : null,
    errorHidden: e ? (e.hidden || getComputedStyle(e).display === 'none' || e.classList.contains('hidden')) : null,
    ready: d.documentElement.dataset.ready || d.body?.dataset?.ready || null}; })()`;
const results = [];
let bad = 0;
for (const fam of ids) {
  await evaluate(`show('${fam}')`);
  let state = null;
  const t0 = Date.now();
  while (Date.now() - t0 < waitS * 1000) {
    await sleep(1000);
    state = await evaluate(inner);
    if (state?.errorHidden) break;
  }
  state.seconds = Math.round((Date.now() - t0) / 1000);
  if (!state?.errorHidden) bad++;
  results.push({ family: fam, ...state });
  if (shotDir) {
    const shot = await send('Page.captureScreenshot', { format: 'png' });
    writeFileSync(join(shotDir, `composite_${fam}.png`), Buffer.from(shot.data, 'base64'));
  }
}
console.log(JSON.stringify({ results, consoleErrors }, null, 1));
finish(bad || consoleErrors.length ? 1 : 0);
