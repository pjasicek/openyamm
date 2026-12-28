// Pictures of the viewer in headless Chrome: node shots.mjs <out folder> <id,id,...|all> [WIDTHxHEIGHT]
// A fourth argument names a JSON file {id: [[name, expression], ...]} with pictures of one's own. Else, per character: the page in Standing, the last tier in its attack at the hit moment, the head at the farthest detail.
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const { DATA } = await import('data:text/javascript,' + encodeURIComponent(readFileSync(new URL(process.env.SET ? `./data_${process.env.SET}.js` : './data.js', import.meta.url), 'utf8')));

const [out, which, size = '1600x950', custom] = process.argv.slice(2), [width, height] = size.split('x').map(Number);
const url = 'http://127.0.0.1:8912/level_generation/creatures/mm8_m604_opus/viewer/index.html' + (process.env.SET ? '?set=' + process.env.SET : '');
mkdirSync(out, { recursive: true });
const profile = mkdtempSync(join(tmpdir(), 'wave-viewer-'));  // Chrome picks a free port itself: with random ones two runs at a time could film each other's page
const chrome = spawn('google-chrome', ['--headless=new', '--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
  `--window-size=${size.replace('x', ',')}`, `--user-data-dir=${profile}`, `--remote-debugging-port=0`, 'about:blank'], { stdio: 'ignore' });
const finish = code => { chrome.kill('SIGKILL'); try { rmSync(profile, { recursive: true, force: true }); } catch {} process.exit(code); };
for (const sig of ['SIGTERM', 'SIGINT', 'SIGHUP']) process.on(sig, () => finish(3));
for (const e of ['uncaughtException', 'unhandledRejection']) process.on(e, x => { console.error(x); finish(4); });
setTimeout(() => { console.error('time limit'); finish(5); }, 280000).unref();
const sleep = ms => new Promise(r => setTimeout(r, ms));
let target, port;
for (let i = 0; i < 200 && !target; i++) { await sleep(200); try { port ??= readFileSync(join(profile, 'DevToolsActivePort'), 'utf8').split('\n')[0]; target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(t => t.type === 'page'); } catch {} }
const ws = new WebSocket(target.webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r; });
let id = 0; const pending = new Map(), errors = [];
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) { pending.get(m.id)?.(m.result); pending.delete(m.id); }
  if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description);
  if (m.method === 'Runtime.consoleAPICalled' && /error|warning/.test(m.params.type)) errors.push(m.params.args.map(a => a.value ?? a.description).join(' ').slice(0, 400));
  if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') errors.push(m.params.entry.text + ' ' + m.params.entry.url); };
const send = (method, params = {}) => new Promise(r => { pending.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
const run = async expression => (await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })).result?.value;
const shot = async name => { await sleep(500); writeFileSync(join(out, name + '.png'), Buffer.from((await send('Page.captureScreenshot', { format: 'png' })).data, 'base64')); };
await send('Runtime.enable'); await send('Log.enable');
await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false });
for (const d of which === 'all' ? DATA : DATA.filter(d => which.split(',').includes(d.id))) {
  await send('Page.navigate', { url: 'about:blank' }); await send('Page.navigate', { url: url + '#' + d.id });
  let ok = false; for (let i = 0; i < 80 && !ok; i++) { await sleep(400); ok = await run("document.body?.dataset.ready === 'true'"); }
  if (!ok) { errors.push(d.id + ': not ready: ' + await run("document.getElementById('error').textContent")); continue; }
  if (custom) { for (const [name, expression] of JSON.parse(readFileSync(custom, 'utf8'))[d.id] || []) { await run(expression); await shot(d.id + '_' + name); } console.log(d.id, 'ok'); continue; }
  await run('viewer.setTime(0.3)'); await shot(d.id + '_1_stand');
  const attack = d.new.clips.attack_melee ? 'attack_melee' : 'attack_ranged';
  await run(`viewer.click('tiers','${d.tiers.at(-1).skin}'); viewer.selectRole('${attack}'); viewer.setTime(${d.new.impact[attack] ?? 0.4})`); await shot(d.id + '_2_attack');
  await run("viewer.click('lods',3); viewer.selectRole('standing'); viewer.click('focus','head')"); await shot(d.id + '_3_far_head');
  await run("viewer.click('lods',0)"); await shot(d.id + '_4_head');
  console.log(d.id, 'ok');
}
console.log('errors', errors.length, [...new Set(errors)].slice(0, 8)); finish(errors.length ? 1 : 0);
