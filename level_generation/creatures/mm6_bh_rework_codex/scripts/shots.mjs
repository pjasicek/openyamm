// Capture the compare viewer's stage for every model (two shots: standing front at t=0, default role three-quarter at
// t=0.45) into sweep/<stem>_{rest,clip}.png, in one headless Chrome. Usage: node sweep.mjs [stem ...]
import { spawn } from 'node:child_process';
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const here = join(dirname(fileURLToPath(import.meta.url)), '../review/viewer');
const manifest = JSON.parse(readFileSync(join(here, 'manifest.json'), 'utf8'));
const only = process.argv.slice(2);
const base = 'http://127.0.0.1:8912/level_generation/creatures/mm6_bh_rework_codex/review/viewer/';
const port = 9600 + Math.floor(Math.random() * 100);
const chrome = spawn('google-chrome', ['--headless=new', '--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
  `--user-data-dir=${mkdtempSync(join(tmpdir(), 'sweep-'))}`, `--remote-debugging-port=${port}`, '--window-size=1700,1000', 'about:blank'],
  { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let target; for (let i = 0; i < 60 && !target; i++) { await sleep(250); try { target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(t => t.type === 'page'); } catch {} }
const ws = new WebSocket(target.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
let id = 0; const pending = new Map();
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } };
const send = (method, params = {}) => new Promise(r => { const n = ++id; pending.set(n, r); ws.send(JSON.stringify({ id: n, method, params })); });
await send('Emulation.setDeviceMetricsOverride', { width: 1700, height: 1000, deviceScaleFactor: 1, mobile: false });
const evalv = async expr => (await send('Runtime.evaluate', { expression: expr, returnByValue: true })).result.result.value;

for (const m of manifest.models) {
  for (const [tier, row] of m.tiers.entries()) {
    if (tier>2 && !only.includes('--socket')) continue;
    await send('Page.navigate', {url:base+(only.includes('--socket')?'?socket=1&tier=':'?tier=')+tier+'&view=three-quarter&role=standing&t=0.1#'+m.stem});
    let ok=false;
    for (let i=0;i<180 && !ok;i++) {
      await sleep(350);
      ok=await evalv("document.body?.dataset.ready==='true' && document.querySelector('#title')?.textContent.includes('"+m.stem+"') && document.querySelector('#modelRevision').value==='"+tier+"'");
    }
    if (!ok) throw Error(m.stem+' '+tier+' did not load');
    const poses=only.includes('--underside') ? [['standing',.5,'underside']] : only.includes('--socket') ? [['cast',.411/.75,'head close-up'],['attack_ranged',.421/.75,'head close-up']] :
      [['standing',.10,'three-quarter'],['walking',.34,'side'],['attack_melee',.421/.75,'three-quarter'],
       ['hit',.38,'three-quarter'],['cast',.411/.75,'head close-up'],['standing',.5,'underside'],
       ['attack_melee',.33,'head close-up']];
    if (!tier && !only.length) poses.push(['dying',.4,'side'],['dead',.50,'side']);
    for (const [role,time,view] of poses) {
      await evalv(`(() => {
        document.querySelector('[data-role="${role}"]').click();
        const t=document.querySelector('#scrub');t.value=${time};t.dispatchEvent(new Event('input'));
        const v=document.querySelector('#view');v.value=${JSON.stringify(view)};v.dispatchEvent(new Event('change'));
      })()`);
      await sleep(350);
      const r=JSON.parse(await evalv("JSON.stringify(document.querySelector('#stage').getBoundingClientRect())"));
      const shot=await send('Page.captureScreenshot',{format:'png',clip:{x:r.x,y:r.y,width:r.width,height:r.height,scale:1}});
      if (!shot.result?.data) throw Error(JSON.stringify(shot));
      writeFileSync(join(here,'../shots',(only.includes('--socket')?row.descriptor.replaceAll(' ','_')+'_socket':row.before.skin)+'_'+role+'_'+view.replaceAll(' ','-')+'_'+time.toFixed(3)+'.png'),Buffer.from(shot.result.data,'base64'));
    }
    console.log(row.before.skin, poses.length);
  }
}
ws.send(JSON.stringify({id:++id,method:'Browser.close'})); await sleep(300); ws.close(); process.exit(0);
