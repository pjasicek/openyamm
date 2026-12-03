// Capture the compare viewer's stage for every model (two shots: standing front at t=0, default role three-quarter at
// t=0.45) into sweep/<stem>_{rest,clip}.png, in one headless Chrome. Usage: node sweep.mjs [stem ...]
import { spawn } from 'node:child_process';
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const here = dirname(fileURLToPath(import.meta.url));
const base = 'http://127.0.0.1:8912/level_generation/creatures/mm6_fgt_rework_codex/review/viewer/';
const port = 17538;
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

const choose = async(id,value,event='change') => evalv(`(() => {const e=document.getElementById('${id}');e.value=${JSON.stringify(value)};e.dispatchEvent(new Event('${event}'));})()`);
async function ready() {
  for(let i=0;i<240;i++){await sleep(250);if(await evalv("document.body?.dataset.ready==='true'"))return;}
  throw Error('viewer load timeout');
}
await send('Page.navigate',{url:base+'?t=0&role=standing#mm6_fgt'});
await ready();
for (const tier of [0,1,2]){
  if(tier){await choose('modelRevision',String(tier));await ready();}
  for(const [clip,frac,view,tag] of [
    ['Standing',.2,'three-quarter','standing'],['Walking',.33,'three-quarter','walk'],['Attack',.637,'three-quarter','attack'],
    ['Hit',.47,'front','hit'],['Standing',.2,'head close-up','face'],['Standing',.2,'grip close-up','grip'],['Standing',.2,'shoulders','shoulders'],
    ...(tier===0?Object.entries({Standing:.2,Walking:.33,Running:.36,Sprint:.27,Attack:.637,Hit:.47,Fidget:.48,Death:.56,Dead:.45}).flatMap(([c,t])=>[
      [c,t,['Dead','Death'].includes(c)?'corpse overhead':'grip close-up','socket_'+c.toLowerCase()],
      [c,t,c==='Dead'?'corpse overhead':'three-quarter','outfit_'+c.toLowerCase()]]):[]),
    ...(tier===0?[['Death',.56,'corpse overhead','fall'],['Dead',.45,'corpse overhead','corpse'],['Sprint',.27,'side','sprint'],['Fidget',.48,'front','fidget'],['Standing',.2,'off-hand close-up','offhand'],['Walking',.33,'feet','feet'],['Attack',.637,'back','attack_back'],['Attack',.637,'front','attack_front'],['Attack',.637,'side','attack_side']]:[])]){
    await choose('clip',clip); await choose('scrub',frac,'input');await sleep(150); await choose('view',view); await sleep(220);
    const r=JSON.parse(await evalv("JSON.stringify(document.getElementById('stage').getBoundingClientRect())"));
    const shot=await send('Page.captureScreenshot',{format:'png',clip:{x:r.x,y:r.y,width:r.width,height:r.height,scale:1}});
    writeFileSync(join(here,'../review/shots',`${'abc'[tier]}_${tag}.png`),Buffer.from(shot.result.data,'base64'));
    console.log(tier,tag);
  }
}
await send('Browser.close'); process.exit(0);
