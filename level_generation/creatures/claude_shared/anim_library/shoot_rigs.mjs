// Contact sheets of donor rigs through rig_viewer.html in headless Chrome.
// Usage: node shoot_rigs.mjs <out dir> <source/RIG[:clip,clip...]> [more ...]     env: PORT=8912 N=8 AZ=35
// One Chrome for all sheets, four pages at a time; it is always killed at the end.
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const [out, ...jobs] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const web = process.env.PORT || 8912; let port;  // Chrome picks a free one, so two runs never share a page
const profile = mkdtempSync(join(tmpdir(), 'rig-sheets-'));
const chrome = spawn('google-chrome', ['--headless=new', '--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
  '--hide-scrollbars', `--user-data-dir=${profile}`, `--remote-debugging-port=0`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const finish = code => { chrome.kill('SIGKILL'); setTimeout(() => { try { rmSync(profile, { recursive: true, force: true }); } catch {} process.exit(code); }, 200); };
for (const sig of ['SIGTERM', 'SIGINT', 'SIGHUP']) process.on(sig, () => finish(3));
process.on('uncaughtException', e => { console.error(e); finish(4); });
process.on('unhandledRejection', e => { console.error(e); finish(4); });
setTimeout(() => { console.error('time limit'); finish(5); }, 10 * 60 * 1000).unref();
for (let i = 0; i < 60; i++) { try { port ??= readFileSync(join(profile, 'DevToolsActivePort'), 'utf8').split('\n')[0]; await fetch(`http://127.0.0.1:${port}/json`); break; } catch { await sleep(200); } }

let failed = 0;
async function shoot(job) {
  const [rig, clips] = job.split(':');
  const url = `http://127.0.0.1:${web}/level_generation/creatures/claude_shared/anim_library/rig_viewer.html?sheet=${rig}` +
    `&n=${process.env.N || 8}&az=${process.env.AZ || 35}` + (clips ? `&clips=${encodeURIComponent(clips)}` : '');
  const target = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json();
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise(r => ws.onopen = r);
  let id = 0; const wait = new Map(), errors = [];
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) wait.get(d.id)?.(d.result);
    if (d.method === 'Runtime.exceptionThrown') errors.push(d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text); };
  const send = (method, params = {}) => new Promise(r => { wait.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
  await send('Runtime.enable'); await send('Page.enable'); await send('Page.navigate', { url });
  const value = async e => (await send('Runtime.evaluate', { expression: e, returnByValue: true })).result.value;
  let ready = false;
  for (let i = 0; i < 300 && !ready && !errors.length; i++) { await sleep(200); ready = await value('document.body?.dataset.ready==="1"'); }
  if (ready) {
    const png = await value('document.querySelector("#stage>canvas").toDataURL("image/png")');
    writeFileSync(join(out, rig.replace('/', '_') + '.png'), Buffer.from(png.split(',')[1], 'base64'));
    console.log('ok', rig);
  } else { failed++; console.log('FAIL', rig, errors[0] || 'timeout'); }
  ws.close(); await fetch(`http://127.0.0.1:${port}/json/close/${target.id}`);
}
const queue = [...jobs];
await Promise.all([0, 1, 2, 3].map(async () => { while (queue.length) await shoot(queue.shift()); }));
finish(failed ? 1 : 0);
