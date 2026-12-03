// Capture the shared compare viewer and check the actual tier, clips, attachment, time and camera.
import {spawn} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
const p=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const draft=process.argv.includes('--draft');
const dir=path.join(p,'review',draft?'draft':'shots');fs.mkdirSync(dir,{recursive:true});
const profile=fs.mkdtempSync(path.join(p,'work/chrome-'));
const proc=spawn('google-chrome',['--headless=new','--disable-dev-shm-usage','--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--remote-debugging-pipe','--user-data-dir='+profile,'--window-size=1280,800','about:blank'],{stdio:['ignore','ignore','ignore','pipe','pipe']});
let id=0,buf='',session;const calls=new Map(),errors=[];
proc.stdio[4].on('data',data=>{
 buf+=data.toString();let k;
 while((k=buf.indexOf('\0'))>=0){
  const msg=JSON.parse(buf.slice(0,k));buf=buf.slice(k+1);
  if(msg.id&&calls.has(msg.id)){calls.get(msg.id)(msg);calls.delete(msg.id);}
  if(msg.method==='Runtime.exceptionThrown'||msg.method==='Runtime.consoleAPICalled'&&msg.params.type==='error')errors.push(msg.params);
 }
});
function send(method,params={},sessionId=session){
 return new Promise((resolve,reject)=>{const n=++id;
 const timeout=setTimeout(()=>{calls.delete(n);reject(Error('CDP timeout '+method))},25000);
 calls.set(n,m=>{clearTimeout(timeout);m.error?reject(Error(JSON.stringify(m.error))):resolve(m.result)});
 proc.stdio[3].write(JSON.stringify({id:n,method,params,sessionId})+'\0');});
}
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function js(expression){
 const result=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
 if(result.exceptionDetails)throw Error(JSON.stringify(result.exceptionDetails));
 return result.result.value;
}
async function ready(){
 for(let n=0;n<150;n++){if(await js("document.body?.dataset.ready==='true'"))return;await sleep(100);}
 throw Error('viewer load: '+await js('document.body.innerText'));
}
const rows=[];
try{
 const tabs=await send('Target.getTargets');const tab=tabs.targetInfos.find(t=>t.type==='page');
 session=(await send('Target.attachToTarget',{targetId:tab.targetId,flatten:true})).sessionId;
 await send('Runtime.enable');await send('Page.enable');
 await send('Emulation.setDeviceMetricsOverride',{width:1400,height:850,deviceScaleFactor:1,mobile:false});
 await send('Page.navigate',{url:'http://127.0.0.1:8912/level_generation/creatures/mm6_cle_rework_codex/review/viewer/?t=0&role=standing#mm6_cle'});await ready();
 const sourceHashes=await js(`(async()=>{const out={};for(const [k,url] of Object.entries({before:'../../work/before_rework/mm6_cle.glb',candidate:'../../export/mm6_cle.glb',staff:'../../export/mm6_cle_staff.glb'})){const r=await fetch(url);if(!r.ok)throw Error(r.status);const hash=await crypto.subtle.digest('SHA-256',await r.arrayBuffer());out[k]=[...new Uint8Array(hash)].map(n=>n.toString(16).padStart(2,'0')).join('')}return out})()`);
 for(const [key,file] of Object.entries({before:'work/before_rework/mm6_cle.glb',candidate:'export/mm6_cle.glb',staff:'export/mm6_cle_staff.glb'})){
  assert.equal(sourceHashes[key],createHash('sha256').update(fs.readFileSync(path.join(p,file))).digest('hex'));
 }
 const cases=[
 ['standing','Standing',.1,'front'],['walking','Walking',.35,'three-quarter'],['run','Jog',.3,'side'],
 ['attack_melee','Attack',.541/1.125,'three-quarter'],['attack_ranged','Attack',.32,'side'],['cast','Cast',.541/1.125,'three-quarter'],
 ['hit','Hit',.45,'three-quarter'],['dying','Death',.65,'side'],['dead','Dead',.8,'three-quarter'],['fidget','Fidget',.5,'front'],
 ['running','Running',.65,'back'],['face','Standing',.3,'head close-up'],['staff','Attack',.541/1.125,'grip close-up'],
 ['grip','Standing',.1,'grip close-up'],['shoulders','Cast',.541/1.125,'shoulders']];
 for(let i=0;i<(draft?1:3);i++){
  if(i){await js(`(()=>{const tier=document.querySelector('#modelRevision');tier.value='${i}';tier.dispatchEvent(new Event('change'))})()`);await ready();}
  for(const [role,clip,time,view] of cases){
   await js(`(()=>{const q=s=>document.querySelector(s), b=q('[data-role="${role}"]'); if(b){b.click()}else{q('#clip').value='${clip}';q('#clip').dispatchEvent(new Event('change'))}
    q('#scrub').value='${time}';q('#scrub').dispatchEvent(new Event('input'));
    q('#view').value='${view}';q('#view').dispatchEvent(new Event('change'));})()`);
   await js('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');
   const state=await js('window.reviewState()');
   assert.equal(state.tier,'Cleric '+['A','B','C'][i]);assert.equal(state.after,clip);assert.equal(state.before,clip);
   assert.ok(Math.abs(state.fraction-time)<.001);assert.ok(state.staff.every(Boolean));assert.ok(state.cam.every(Number.isFinite));
   const r=await js("document.querySelector('#stage').getBoundingClientRect().toJSON()");
   const shot=await send('Page.captureScreenshot',{format:'png',clip:{x:r.x,y:r.y,width:r.width,height:r.height,scale:1}});
   const file=['A','B','C'][i]+'_'+role+'.png';fs.writeFileSync(path.join(dir,file),Buffer.from(shot.data,'base64'));
   rows.push({file,view,clip,...state});
  }
 }
 assert.deepEqual(errors,[]);fs.writeFileSync(path.join(dir,'sources.json'),JSON.stringify(sourceHashes,null,2));fs.writeFileSync(path.join(dir,'captures.json'),JSON.stringify(rows,null,1));console.log(rows.length+' paired captures');
}finally{try{await send('Browser.close',{},null)}catch{}proc.stdio[3].end();}

