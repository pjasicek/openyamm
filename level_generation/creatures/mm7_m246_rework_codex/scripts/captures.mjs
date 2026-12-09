// Take fixed, synchronized review observations through the actual served GLB viewer.
import {spawn} from 'node:child_process';
import {mkdtempSync, mkdirSync, writeFileSync, rmSync, readFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
const project=fileURLToPath(new URL('../',import.meta.url));
const dir=join(project,'review/shots'); mkdirSync(dir,{recursive:true});
const sha=createHash('sha256').update(readFileSync(join(project,'export/mm7_m246.glb'))).digest('hex');
const base='http://127.0.0.1:8912/level_generation/creatures/mm7_m246_rework_codex/review/viewer/';
const port=17246,profile=mkdtempSync(join(tmpdir(),'a12-view-'));
const chrome=spawn('google-chrome',['--headless=new','--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader',
    '--disable-dev-shm-usage','--remote-debugging-port='+port,'--user-data-dir='+profile,'about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let ws;
try {
  let tab;
  for(let i=0;i<80&&!tab;i++) {await sleep(250);try{tab=(await(await fetch('http://127.0.0.1:'+port+'/json/list')).json()).find(x=>x.type==='page');}catch{}}
  if(!tab)throw Error('Chrome failed to start');
  ws=new WebSocket(tab.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);
  const pending=new Map();let sequence=0;
  ws.onmessage=e=>{const m=JSON.parse(e.data);if(pending.has(m.id)){pending.get(m.id)(m);pending.delete(m.id);}};
  const send=(method,params={})=>new Promise(r=>{const id=++sequence;pending.set(id,r);ws.send(JSON.stringify({id,method,params}));});
  async function run(expression){const m=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
    if(m.error||m.result.exceptionDetails)throw Error(JSON.stringify(m.error||m.result.exceptionDetails));return m.result.result.value;}
  async function ready(){for(let i=0;i<200;i++){await sleep(300);if(await run("document.body?.dataset.ready==='true'"))return;}throw Error('Viewer load timeout');}
  const tick=()=>run('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');
  const select=(elem,value,event='change')=>run('(()=>{const e=document.getElementById('+JSON.stringify(elem)+');e.value='+JSON.stringify(String(value))+';if(e.value==="")throw Error("Option missing");e.dispatchEvent(new Event('+JSON.stringify(event)+'));})()');
  await send('Emulation.setDeviceMetricsOverride',{width:1660,height:940,deviceScaleFactor:1,mobile:false});
  const heroesOnly=process.argv.includes('--heroes');
  const previous=heroesOnly?JSON.parse(readFileSync(join(dir,'index.json'))):null;
  if(previous&&previous.sha!==sha)throw Error('Range images belong to another revision');
  const rows=previous?previous.rows.filter(r=>r.level!==undefined):[];
  async function reload(tier){await send('Page.navigate',{url:base+'?t=.15&role=standing&tier='+tier+'#mm7_m246'});await ready();}
  async function pose(clip,phase,view){await select('clip',clip);await select('scrub',phase,'input');await select('view',view);await tick();}
  async function shot(file,info){const meta=await run(`(async()=>{const im=document.getElementById('nativeSprite');await im.decode();const r=document.getElementById('stage').getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height,native:im.getAttribute('src'),phase:Number(document.getElementById('scrub').value)}})()`);
    const {x,y,width,height}=meta;const snap=await send('Page.captureScreenshot',{format:'jpeg',quality:91,clip:{x,y,width,height,scale:1}});
    if(!snap.result?.data)throw Error('Screenshot failed');
    writeFileSync(join(dir,file+'.jpg'),Buffer.from(snap.result.data,'base64'));
    rows.push({file:file+'.jpg',...info,...meta});writeFileSync(join(dir,'index.json'),JSON.stringify({sha,rows},null,2));}
  const heroes=[['Standing',.15,'three-quarter','standing'],['Walking',.32,'three-quarter','walk'],['Attack',.28,'three-quarter','gather'],['Attack',.375,'three-quarter','windup'],
    ['Attack',1.1/2.4,'three-quarter','impact'],['Hit',.58,'front','hit'],['Death',.93/2.2,'three-quarter','fall'],
    ['Dead',.3,'corpse','corpse'],['Standing',.15,'crest','crest'],['Standing',.15,'grip','grip'],['Standing',.15,'head close-up','face']];
  for(let tier=0;tier<3;tier++){await reload(tier);for(const [clip,phase,view,tag] of heroes){await pose(clip,phase,view);await shot('abc'[tier]+'-'+tag,{tier,clip,view,tag});}console.log('tier',tier);}
  for(let level=0;!heroesOnly&&level<8;level++){await reload(1);if(level){await select('level',level);await ready();}
    for(const [clip,phase] of [['Standing',.15],['Attack',1.1/2.4]]){await pose(clip,phase,'three-quarter');
      for(const pixels of [450,180,72]){await run('window.a12Range('+pixels+')');await tick();await shot('lod-'+level+'-'+clip+'-'+pixels,{tier:1,level,clip,pixels});}}
    console.log('mesh',level);}
  if(rows.length!==81)throw Error('Incomplete shots');
  await send('Browser.close');
} finally { ws?.close(); if(chrome.exitCode===null){await Promise.race([new Promise(r=>chrome.once('exit',r)),sleep(1500)]);}if(chrome.exitCode!==null)rmSync(profile,{recursive:true,force:true});}
