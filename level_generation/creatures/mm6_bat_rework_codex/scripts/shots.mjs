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
const base = 'http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/viewer/';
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
const evalv = async expr => {
  const reply=await send('Runtime.evaluate',{expression:expr,returnByValue:true});
  if (reply.result.exceptionDetails) throw Error(reply.result.exceptionDetails.exception?.description);
  return reply.result.result.value;
};

if (only.includes('--death-movie')) {
  const {deathMovie}=await import('./death_movie.mjs');
  await deathMovie({send,evalv,sleep,base,here});
} else if (only.includes('--death-review')) {
  const {deathReview}=await import('./death_browser.mjs');
  await deathReview({send,evalv,sleep,base,here});
} else if (only.includes('--video-page')) {
  await send('Page.navigate',{url:new URL('../playback/',base).href});
  for (let n=0;n<40 && !(await evalv("document.querySelectorAll('button[data-video]').length===5"));++n) await sleep(100);
  const records = [];
  for (let n=0;n<5;++n) {
    await evalv("document.querySelectorAll('button[data-video]')["+n+"].click()");
    let r;
    for (let i=0;i<80;i++) {
      await sleep(100);
      r = await evalv("(() => {const v=document.querySelector('video'); return [v.currentSrc,v.videoWidth,v.currentTime,v.playbackRate,v.loop,v.error?.message]})()");
      if (r?.[2]>0.05 && r[1]>0) break;
    }
    if (!r || r[2]<=.05 || !r[1] || r[4] !== (n!==3) || r[3]!==1 || r[5]) throw Error(JSON.stringify(r));
    records.push(r);
  }
  writeFileSync(join(here,'../playback/web-check.json'),JSON.stringify(records,null,2));
} else if (only.includes('--playback')) {
  const { playback } = await import('./playback.mjs');
  await playback({send,evalv,sleep,base,here});
} else for (const m of manifest.models) {
  for (const [tier, row] of m.tiers.entries()) {
    await send('Page.navigate', {url:base+'?tier='+tier+'&view=three-quarter&role=standing&t=0.1#'+m.stem});
    let ok=false;
    for (let i=0;i<180 && !ok;i++) {
      await sleep(350);
      ok=await evalv("document.body?.dataset.ready==='true' && document.querySelector('#title')?.textContent.includes('"+m.stem+"') && document.querySelector('#modelRevision').value==='"+tier+"'");
    }
    if (!ok) throw Error(m.stem+' '+tier+' did not load');
    const poses=[['standing',.10,'three-quarter'],['walking',.34,'side'],['standing',.5,'opposite side'],['dead',0,'three-quarter'],['standing',.25,'wing claw'],['standing',.53,'underside'],['attack_melee',.393/.75,'three-quarter'],
      ['hit',.50,'three-quarter'],['attack_melee',.393/.75,'head close-up']];
    if (!tier && m.stem==='mm6_bat') poses.push(['standing',.68,'underside'],['hit',.5,'front'],
      ['dying',.25,'side'],['dying',.70,'three-quarter'],['dying',.999,'three-quarter']);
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
      writeFileSync(join(here,'../shots',row.before.skin+'_'+role+'_'+view.replaceAll(' ','-')+'_'+time.toFixed(3)+'.png'),Buffer.from(shot.result.data,'base64'));
    }
    console.log(row.before.skin, poses.length);
  }
}
ws.send(JSON.stringify({id:++id,method:'Browser.close'})); await sleep(300); ws.close(); process.exit(0);
