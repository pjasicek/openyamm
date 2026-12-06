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
const base = 'http://127.0.0.1:8912/level_generation/creatures/mm7_m178_rework_codex/review/viewer/';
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

if (only.includes('--playback')) {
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
    const poses=[['standing',.10,'three-quarter'],['walking',.34,'side'],['attack_melee',.886/(65/30),'three-quarter'],
      ['hit',.50,'three-quarter'],['attack_melee',.886/(65/30),'head close-up']];
    poses.push(['standing',.1,'tail'],['attack_melee',.35,'side'],['attack_melee',.9,'side'],['dying',.999,'side']);
    poses.push(['attack_melee',.886/(65/30),'claws'],['walking',.6,'knees'],['standing',.1,'head close-up'],['run',.50,'back']);
    poses.push(['attack_melee',1.1041666667/(65/30),'side'],['attack_melee',1.1266667089/(65/30),'claws']);
    for (const lod of [1,2,3]) poses.push(['standing',.1,'three-quarter',lod]);
    if(only.includes('--revision')){
      poses.length=0;
      for(const [role,clip,sec,d,view] of [
        ['attack_melee','Attack',.9966667032,65/30,'claws'],['hit','Hit',.855,26/30,'claws'],
        ['run','Jog',.1156,.68,'knees'],['Running','Running',.0417,26/30,'knees'],
        ['attack_melee','Attack',1.208333333,65/30,'claws'],['attack_melee','Attack',.9375,65/30,'claws'],['attack_melee','Attack',1.0417,65/30,'side']]){
        for(const offset of [-1/48,0,1/48])poses.push([role,Math.min(1,Math.max(0,(sec+offset)/d)),view,0]);
      }
    }
    if(only.includes('--worst')){
      poses.length=0;
      const cuts=JSON.parse(readFileSync(join(here,'../after/overlaps.json'),'utf8'));
      const dense=JSON.parse(readFileSync(join(here,'../after/dense.json'),'utf8'));
      for(const [clip,role,view] of [['Attack','attack_melee','claws'],['Jog','run','knees'],['Hit','hit','side']]){
        const rows=Object.values(cuts[clip]['Devil/colour0']).sort((a,b)=>b.pairs-a.pairs);
        if(rows.length)poses.push([role,rows[0].time/dense[clip].duration,view]);
      }
    }
    for (const [role,time,view,lod=0] of poses) {
      await evalv(`(() => {
        const l=document.querySelector('#lod');if(l.value!==String(${lod})){l.value=String(${lod});l.dispatchEvent(new Event('change'));}
        const role=document.querySelector('[data-role="${role}"]');
        if(role)role.click();else {const clip=document.querySelector('#clip');clip.value='${role}';clip.dispatchEvent(new Event('change'));}
        const t=document.querySelector('#scrub');t.value=${time};t.dispatchEvent(new Event('input'));
        const v=document.querySelector('#view');v.value=${JSON.stringify(view)};v.dispatchEvent(new Event('change'));
      })()`);
      for(let i=0;i<60 && !(await evalv(`document.body.dataset.lod==='${lod}'`));i++)await sleep(100);
      await sleep(350);
      const r=JSON.parse(await evalv("JSON.stringify(document.querySelector('#stage').getBoundingClientRect())"));
      const shot=await send('Page.captureScreenshot',{format:'png',clip:{x:r.x,y:r.y,width:r.width,height:r.height,scale:1}});
      if (!shot.result?.data) throw Error(JSON.stringify(shot));
      writeFileSync(join(here,'../shots',row.before.skin+'_'+role+'_'+view.replaceAll(' ','-')+'_'+time.toFixed(3)+(lod?'_lod'+lod:'')+'.png'),Buffer.from(shot.result.data,'base64'));
    }
    console.log(row.before.skin, poses.length);
  }
}
ws.send(JSON.stringify({id:++id,method:'Browser.close'})); await sleep(300); ws.close(); process.exit(0);
