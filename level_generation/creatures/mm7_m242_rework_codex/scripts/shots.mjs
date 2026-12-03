import { createHash } from 'node:crypto';
import { spawn, spawnSync } from 'node:child_process';
import { readFileSync, writeFileSync, mkdtempSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const here = dirname(fileURLToPath(import.meta.url));
const base = 'http://127.0.0.1:8912/level_generation/creatures/mm7_m242_rework_codex/review/viewer/';
const profile = mkdtempSync(join(tmpdir(), 'sweep-'));
const chrome = spawn('google-chrome', ['--headless=new', '--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
  `--user-data-dir=${profile}`, '--remote-debugging-port=0', '--window-size=1700,1000', 'about:blank'],
  { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let target;
for (let i = 0; i < 180 && !target; i++) {
  await sleep(250);
  if (chrome.exitCode !== null) throw Error('Capture Chrome exited with code ' + chrome.exitCode);
  try {
    const port = Number(readFileSync(join(profile,'DevToolsActivePort'),'utf8').split('\n')[0]);
    const pages = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
    target = pages.find(t => t.type === 'page');
  } catch {}
}
if (!target) throw Error('Timed out waiting for the capture browser in ' + profile);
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
const proof=[];
const lod=Number(process.argv[2]||0);
await send('Page.navigate',{url:base+'?t=0&role=standing&lod='+lod+'#mm7_m242'});
await ready();
for (const tier of (lod?[1]:[0,1,2])){
  if(tier){await choose('modelRevision',String(tier));await ready();}
  const shots=[['Standing',.2,'three-quarter','standing'],['Walking',.33,'side','walk'],
    ['Attack',1.164/1.7,'three-quarter','attack'],['Hit',.47,'front','hit']];
  if(tier===1) {
    for(const clip of ['Walking','Death','Attack']) for(const f of [0,.16,.32,.50,.68,.84,.999])
      shots.push([clip,f,clip==='Death'?'front':'side',clip+'_'+Math.round(f*100)]);
    shots.push(['Dead',.5,'side','corpse'],['Fidget',.41,'head close-up','hood'],['Fidget',.62,'back','hood_back'],['Standing',.25,'claws','claws']);
  }
  for(const [clip,frac,view,tag] of (lod?[['Standing',.25,'three-quarter','rest'],['Attack',1.164/1.7,'three-quarter','attack'],['Standing',.25,'claws','claws'],['Dead',.5,'side','corpse']]:shots)){
    await choose('clip',clip); await choose('scrub',frac,'input');await choose('view',view); await sleep(220);
    const r=JSON.parse(await evalv("JSON.stringify(document.getElementById('stage').getBoundingClientRect())"));
    const shot=await send('Page.captureScreenshot',{format:'png',clip:{x:r.x,y:r.y,width:r.width,height:r.height,scale:1}});
    writeFileSync(join(here,'../review/shots',`${lod?'lod'+lod:'abc'[tier]}_${tag}.png`),Buffer.from(shot.result.data,'base64'));
    const height=await evalv("[+document.body.dataset.beforeHeight,+document.body.dataset.afterHeight]");
    if(!height.every(v=>Number.isFinite(v) && v>0))throw Error('Missing posed geometry bound');
    if(clip==='Dead' && height.some(h=>h>1.05))throw Error('Dead did not deform the visible mesh at LOD '+lod);
    proof.push({tier,clip,frac,view,tag,height});
    console.log(tier,tag);
  }
}
if(!lod){
  await choose('modelRevision','1');
  await ready();
  const frames=join(here,'../work/sequence-frames');
  mkdirSync(frames,{recursive:true});
  let index=0;
  for(const [clip,duration,view] of [['Standing',4.23333,'three-quarter'],['Walking',1,'side'],['Walking',1,'side'],['Death',2.2,'three-quarter'],['Dead',.65,'three-quarter']]){
    await choose('clip',clip);
    await choose('view',view);
    const rect=JSON.parse(await evalv("JSON.stringify(document.getElementById('stage').getBoundingClientRect())"));
    for(let i=0;i<Math.ceil(duration*12);i++){
      await choose('scrub',i/(12*duration),'input');
      await send('Runtime.evaluate',{expression:'new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))',awaitPromise:true});
      const capture=await send('Page.captureScreenshot',{format:'jpeg',quality:90,clip:{
        x:rect.x,y:rect.y,width:rect.width,height:rect.height,scale:.66}});
      writeFileSync(join(frames,String(index++).padStart(3,'0')+'.jpg'),Buffer.from(capture.result.data,'base64'));
    }
  }
  const ff=spawnSync('ffmpeg',['-hide_banner','-loglevel','error','-y','-threads','2','-framerate','12','-i',
    join(frames,'%03d.jpg'),'-frames:v',String(index),'-vf','scale=trunc(iw/2)*2:trunc(ih/2)*2','-threads','2',
    '-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',join(here,'../review/hover-collapse.mp4')],{stdio:'inherit'});
  if(ff.status!==0)throw Error('Failed to encode the matched hover and collapse');
}
const sha=createHash('sha256').update(readFileSync(join(here,'../export/mm7_m242.glb'))).digest('hex');
writeFileSync(join(here,'../review/metrics/viewer-lod'+lod+'.json'),JSON.stringify({sha256:sha,shots:proof},null,2));
await send('Browser.close'); process.exit(0);
