// Capture the staged before/after viewer. Pass movie to encode and play the five 24 fps comparisons.
import { spawn } from 'node:child_process';
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const here = dirname(fileURLToPath(import.meta.url));
const base = 'http://127.0.0.1:8912/level_generation/creatures/mm8_m440_rework_codex/review/viewer/';
const port = 17440;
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
await send('Page.navigate',{url:base+'?t=0&role=standing#mm8_m440'});
await ready();
if (process.argv[2]==='movie') {
  const {spawnSync} = await import('node:child_process');
  const {mkdirSync} = await import('node:fs');
  for(const [clip,seconds,walk] of [['Attack',2.91,false],['Walking',2.8,true],['Jog',2.5,false],['Running',2.5,false],['Sprint',2.5,false]]) {
    await choose('clip',clip); await choose('scrub',0,'input');await choose('view',clip==='Attack'?'three-quarter':'side');
    const folder=join(here,'../work/frames',clip);mkdirSync(folder,{recursive:true});
    const rates=walk?['before','candidate'].map(k=>JSON.parse(readFileSync(join(here,'../review/metrics/'+k+'-standard.json')))[0].rows[0].rate):[1,1];
    const rect=JSON.parse(await evalv("JSON.stringify(document.getElementById('stage').getBoundingClientRect())"));
    for(let i=0;i<Math.ceil(seconds*24);i++) {
      await evalv('window.reviewTime('+i+'/24,'+rates.join(',')+')');
      await send('Runtime.evaluate',{expression:'new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))',awaitPromise:true});
      const shot=await send('Page.captureScreenshot',{format:'jpeg',quality:90,clip:{x:rect.x,y:rect.y,width:rect.width,height:rect.height,scale:.7}});
      writeFileSync(join(folder,String(i).padStart(3,'0')+'.jpg'),Buffer.from(shot.result.data,'base64'));
    }
    const enc=spawnSync('ffmpeg',['-hide_banner','-loglevel','error','-y','-framerate','24','-i',folder+'/%03d.jpg','-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2','-c:v','libx264','-threads','3','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',join(here,'../review',clip+'.mp4')]);
    if(enc.status!==0) throw Error(enc.stderr.toString()); console.log(clip,'movie',rates);
  }
  // Release the two software WebGL viewports before timing real-time video playback.
  await send('Page.navigate',{url:base+'manifest.json'});
  for(let i=0;i<100 && !await evalv("location.pathname.endsWith('/manifest.json') && document.readyState==='complete'");i++) await sleep(50);
  await send('Emulation.setDeviceMetricsOverride',{width:960,height:540,deviceScaleFactor:1,mobile:false});
  const playback=[];
  for(const name of ['Attack','Walking','Running','Jog','Sprint']) {
    const code = `(async () => {
      const v=document.createElement('video');v.muted=true;v.playsInline=true;v.playbackRate=1;
      Object.assign(v.style,{position:'fixed',inset:'0',width:'100vw',height:'100vh',background:'black',zIndex:10000});
      document.body.append(v);v.src='../'+${JSON.stringify(name)}+'.mp4';
      try {
        const ended=new Promise((ok,fail)=>{v.onended=ok;v.onerror=()=>fail(Error('movie decode'));});
        await v.play();const begin=performance.now();await ended;
        const q=v.getVideoPlaybackQuality();
        return {clip:${JSON.stringify(name)},rate:v.playbackRate,seconds:v.duration,
          wall_seconds:(performance.now()-begin)/1000,frames:q.totalVideoFrames,dropped:q.droppedVideoFrames};
      } finally {v.remove();}
    })()`;
    const result = await send('Runtime.evaluate',{expression:code,awaitPromise:true,returnByValue:true});
    const v=result.result.result.value;
    if(!v || v.rate!==1 || v.frames<Math.floor(v.seconds*24)-1 || v.wall_seconds<v.seconds-.35)
      throw Error('Normal-speed playback failed for '+name+': '+JSON.stringify(result.result));
    playback.push(v);
  }
  writeFileSync(join(here,'../review/metrics/playback.json'),JSON.stringify(playback,null,2)+'\n');
  await send('Browser.close'); process.exit(0);
}
for (const tier of [0,1,2]){
  if(tier){await choose('modelRevision',String(tier));await ready();}
  for(const [clip,frac,view,tag] of [
    ['Standing',.2,'three-quarter','standing'],['Walking',.33,'three-quarter','walk'],['Attack',.66,'three-quarter','attack'],
    ['@attack_ranged',.66,'three-quarter','attack2'],['Hit',.47,'front','hit'],['Standing',.2,'head close-up','face'],['Standing',.2,'grip close-up','grip'],
    ...['Standing','Walking','Running','Jog','Sprint','Attack','Hit','Fidget','Death','Dead'].flatMap(c=>
      ['front','side','back','three-quarter'].map(v=>[c,c==='Attack'?.66:c==='Death'?.7:.33,v,c+'-'+v])),
    ...['Standing','Walking','Running','Jog','Sprint','Attack','Hit','Fidget','Death','Dead'].map(c=>[c,.55,'grip close-up','grip-'+c]),
    ...(tier===0?[['Dead',.45,'corpse overhead','corpse'],['Sprint',.27,'side','sprint'],['Fidget',.48,'front','fidget'],['Standing',.2,'off-hand close-up','offhand'],['Walking',.33,'feet','feet'],['Attack',.66,'back','attack_back'],['Attack',.66,'front','attack_front'],['Attack',.66,'side','attack_side']]:[])]){
    if (clip.startsWith('@')) await evalv("document.querySelector('[data-role="+clip.slice(1)+"]').click()");
    else await choose('clip',clip); await choose('scrub',frac,'input');await choose('view',view); await sleep(220);
    const r=JSON.parse(await evalv("JSON.stringify(document.getElementById('stage').getBoundingClientRect())"));
    const shot=await send('Page.captureScreenshot',{format:'png',clip:{x:r.x,y:r.y,width:r.width,height:r.height,scale:1}});
    writeFileSync(join(here,'../review/shots',`${'abc'[tier]}_${tag}.png`),Buffer.from(shot.result.data,'base64'));
    console.log(tier,tag);
  }
}
await send('Browser.close'); process.exit(0);
