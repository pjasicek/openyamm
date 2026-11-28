// Load a static review page in headless Chrome and check that it renders: no script errors, and every <img> and
// linked image loads (each fetched through the page, lazy or not). Usage: node check_page.mjs <url> [timeout_seconds]
// Exit 0 when everything loads. In the manner of level_generation/creatures/claude_shared/check_viewer.mjs.
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const url = process.argv[2];
const timeout = Number(process.argv[3] || 120) * 1000;
if (!url) { console.error('usage: node check_page.mjs <url> [timeout_seconds]'); process.exit(2); }
const profile = mkdtempSync(join(tmpdir(), 'page-check-'));
const port = 9300 + Math.floor(Math.random() * 500);
const chrome = spawn('google-chrome', ['--headless=new', '--no-sandbox', `--user-data-dir=${profile}`,
  `--remote-debugging-port=${port}`, 'about:blank'], { stdio: 'ignore' });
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
  if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); }
  if (msg.method === 'Runtime.exceptionThrown') errors.push(msg.params.exceptionDetails.text);
};
const send = (method, params = {}) => new Promise(r => { const n = ++id; pending.set(n, r); ws.send(JSON.stringify({ id: n, method, params })); });
await send('Runtime.enable');
await send('Page.navigate', { url });
const start = Date.now();
while (Date.now() - start < timeout) {
  await sleep(300);
  const r = await send('Runtime.evaluate', { expression: 'document.readyState', returnByValue: true });
  if (r.result?.result?.value === 'complete') break;
}
const check = await send('Runtime.evaluate', { awaitPromise: true, returnByValue: true, expression: `(async () => {
  const sources = [...new Set([...document.images].map(i => i.src).concat(
    [...document.querySelectorAll('a[href$=".jpg"], a[href$=".png"]')].map(a => a.href)))];
  const results = await Promise.all(sources.map(src => new Promise(done => { const image = new Image();
    image.onload = () => done([src, image.naturalWidth > 0]); image.onerror = () => done([src, false]); image.src = src; })));
  return { title: document.title, sections: document.querySelectorAll('section.piece').length, images: results.length,
           broken: results.filter(([, ok]) => !ok).map(([src]) => src), width: document.documentElement.scrollWidth,
           viewport: window.innerWidth };
})()` });
const state = check.result?.result?.value || {};
console.log(JSON.stringify({ ...state, errors }, null, 1));
finish(state.broken && !state.broken.length && !errors.length ? 0 : 1);
