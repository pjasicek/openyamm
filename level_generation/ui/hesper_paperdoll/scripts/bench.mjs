// Drive the paperdoll fitting bench (https://oyeditor.jasicek.net/paperdoll/, served locally) in headless Chrome for one
// piece: load its doll files into the slot, place each body type at the piece's table point, and on every portrait of
// every body type, in both right-hand poses, save the bench's canvas and read its checks; finally read the bench's
// table row. Usage:
//   node bench.mjs <bench url> <job json> <out dir>
// The job JSON: {"slot": "Armor", "files": [<png paths>], "points": {"0": [x, y], ...}, "profile": "thigh_length",
// "item_id": 11300, "name": "Chitin Plate"}. Writes <out dir>/t<type>_<pose>_<portrait id>.jpg and bench.json
// ({types: {t: {poses: {pose: {checks: [[kind, text]], portraits: [...]}}}}, row}). Exit 0 when no check says "fix".
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync, readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const [url, jobPath, out] = process.argv.slice(2);
if (!out) { console.error('usage: node bench.mjs <bench url> <job json> <out dir>'); process.exit(2); }
const job = JSON.parse(readFileSync(jobPath, 'utf8'));
mkdirSync(out, { recursive: true });
const profile = mkdtempSync(join(tmpdir(), 'bench-check-'));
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
  if (msg.method === 'Runtime.exceptionThrown') errors.push(msg.params.exceptionDetails.exception?.description
    || msg.params.exceptionDetails.text);
};
const send = (method, params = {}) => new Promise(r => { const n = ++id; pending.set(n, r); ws.send(JSON.stringify({ id: n, method, params })); });
const evaluate = async expression => {
  const msg = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
  if (msg.result?.exceptionDetails) throw new Error(JSON.stringify(msg.result.exceptionDetails));
  return msg.result?.result?.value;
};
await send('Runtime.enable'); await send('Page.enable');
await send('Page.navigate', { url });
for (let i = 0; i < 100; i++) { await sleep(100); if (await evaluate('document.readyState') === 'complete') break; }

// In-page helpers: controls are driven through their own events, as a person would; a draw is done when the canvas
// stops changing.
await evaluate(`(() => {
  const $ = id => document.getElementById(id);
  const sum = () => { const c = $('stage'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
    let h = 0; for (let i = 0; i < d.length; i += 97) h = (h * 31 + d[i]) >>> 0; return h; };
  window.__settle = async () => { let last = -1, same = 0;
    for (let i = 0; i < 100 && same < 3; i++) { await new Promise(r => setTimeout(r, 40)); const s = sum();
      same = s === last ? same + 1 : 0; last = s; } };
  window.__click = sel => document.querySelector(sel).click();
  window.__set = (sel, value, ev) => { const e = document.querySelector(sel); e.value = value;
    e.dispatchEvent(new Event(ev, { bubbles: true })); };
  window.__checks = () => [...document.querySelectorAll('#checks li')].map(li =>
    [li.querySelector('.pill').textContent, li.children[1].textContent]);
  return true; })()`);
await evaluate(`(async () => { __click('#seg-slot button[data-v="${job.slot}"]'); await __settle(); })()`);
// Screens show the art alone: no ghost of the bench's own reference item, no feet zone (both are checks, not art).
await evaluate(`(async () => { for (const id of ['ov-ref', 'ov-feet']) { const e = document.getElementById(id);
  if (e.checked) e.click(); } await __settle(); })()`);
if (job.profile) await evaluate(`(async () => { __set('#profile', '${job.profile}', 'change'); await __settle(); })()`);
const doc = await send('DOM.getDocument');
const input = await send('DOM.querySelector', { nodeId: doc.result.root.nodeId, selector: '#file' });
await send('DOM.setFileInputFiles', { nodeId: input.result.nodeId, files: job.files });
for (let i = 0; i < 100; i++) {
  await sleep(100);
  const loaded = await evaluate(`document.querySelectorAll('#fittable b').length`);
  if (loaded >= job.expected_files) break;
}
await evaluate(`(async () => { __set('#itemid', '${job.item_id}', 'input'); __set('#itemname', ${JSON.stringify(job.name)}, 'input'); })()`);

const result = { types: {}, errors };
let fixes = 0;
for (const [type, point] of Object.entries(job.points)) {
  await evaluate(`(async () => { __click('#seg-doll button[data-v="${type}"]'); await __settle();
    __set('#ox', '${point[0]}', 'input'); __set('#oy', '${point[1]}', 'input'); await __settle(); })()`);
  const portraits = await evaluate(`[...document.querySelectorAll('#bodyvar option')].map(o => o.textContent)`);
  result.types[type] = { point, poses: {} };
  for (const pose of ['weapon', 'empty']) {
    await evaluate(`(async () => { __click('#seg-pose button[data-v="${pose}"]'); await __settle(); })()`);
    const checks = await evaluate('__checks()');
    fixes += checks.filter(([kind]) => kind === 'fix').length;
    const shots = [];
    for (let index = 0; index < portraits.length; index++) {
      const data = await evaluate(`(async () => { __set('#bodyvar', '${index}', 'change'); await __settle();
        return { url: document.getElementById('stage').toDataURL('image/jpeg', 0.86),
                 cap: document.getElementById('stagecap').textContent }; })()`);
      const file = `t${type}_${pose}_${String(index).padStart(2, '0')}.jpg`;
      writeFileSync(join(out, file), Buffer.from(data.url.split(',')[1], 'base64'));
      shots.push({ file, portrait: portraits[index], caption: data.cap });
    }
    result.types[type].poses[pose] = { checks, shots };
    console.log(`t${type} ${pose}: ${portraits.length} portraits; ` + checks.map(([k, t]) => `[${k}] ${t}`).join(' | '));
  }
}
result.row = await evaluate(`document.getElementById('rowout').value`);
result.fixes = fixes;
writeFileSync(join(out, 'bench.json'), JSON.stringify(result, null, 1));
console.log('row:', result.row.replace(/\t/g, ' '));
if (errors.length) console.log('page errors:', errors);
finish(fixes || errors.length ? 1 : 0);
