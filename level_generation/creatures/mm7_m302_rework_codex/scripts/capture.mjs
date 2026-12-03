import {spawn} from 'node:child_process';
import {mkdtempSync, mkdirSync, rmSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
const gameRate=process.argv.includes('--game-speed');
const walkRevision=gameRate||process.argv.includes('--walk-revision');
const url='http://127.0.0.1:8912/level_generation/creatures/mm7_m302_rework_codex/review/viewer/'+(walkRevision?'?before=previous&role=walking&view=three-quarter&t=0'+(gameRate?'&rate=game':''):'?t=0&role=standing')+'#mm7_m302';
const dir=mkdtempSync(join(tmpdir(),'dwarf-review-'));
const chrome=spawn('google-chrome',['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-breakpad',
    '--disable-crash-reporter','--use-angle=swiftshader','--enable-unsafe-swiftshader',
    '--user-data-dir='+dir,'--remote-debugging-port=0','about:blank'],{stdio:['ignore','ignore','pipe']});
const endpoint=await new Promise((resolve,reject)=>{
    chrome.stderr.on('data',b=>{const m=b.toString().match(/DevTools listening on (ws:\/\/[^\s]+)/); if(m) resolve(m[1]);});
    chrome.once('exit',c=>reject(Error('Chrome exited '+c)));
});
const origin=endpoint.replace('ws:','http:').split('/devtools')[0];
const page=(await (await fetch(origin+'/json/list')).json()).find(x=>x.type==='page');
const ws=new WebSocket(page.webSocketDebuggerUrl);
await new Promise(r=>ws.onopen=r);
let id=0; const pending=new Map(),sleep=ms=>new Promise(r=>setTimeout(r,ms));
ws.onmessage=e=>{const m=JSON.parse(e.data);if(pending.has(m.id)) {pending.get(m.id)(m);pending.delete(m.id);}};
const send=(method,params={})=>new Promise(r=>{pending.set(++id,r);ws.send(JSON.stringify({id,method,params}));});
const run=async expression=>{const m=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
    if(m.result?.exceptionDetails) throw Error(m.result.exceptionDetails.exception?.description); return m.result?.result.value;};
const change=(key,val)=>run(`{const el=document.getElementById(${JSON.stringify(key)});el.value=${JSON.stringify(val)};el.dispatchEvent(new Event('change'));}`);
const ready=async()=>{for(let k=0;k<200;k++){if(await run("document.body?.dataset.ready==='true'"))return;await sleep(200);}throw Error('Viewer load '+await run("document.getElementById('error')?.innerText"));};
try {
 await send('Emulation.setDeviceMetricsOverride',{width:1300,height:840,deviceScaleFactor:1,mobile:false});
 await send('Page.navigate',{url});await ready();
 const geometry=[];
 const record=async(lod)=>{
    const state=await run('({...document.body.dataset})');
    const expected={beforeTriangles:[8755,4376,2188,1092],afterTriangles:[8755,4376,2187,871],
                    beforeClub:[1104,552,198,66],afterClub:[1104,552,192,96]};
    for(const [field,counts] of Object.entries(expected)){
       if(+state[field]!==counts[lod])throw Error('Incorrect '+field+' at level '+lod+': '+JSON.stringify(state));
    }
    if(+state.beforeBones!==58||+state.afterBones!==58)throw Error('Missing dwarf skeleton in '+JSON.stringify(state));
    geometry.push({lod,...state});
 };
 await record(0);
 const rect=await run("document.getElementById('stage').getBoundingClientRect().toJSON()");
 const shots=walkRevision?'work/r2_walk_frames':'review/shots';mkdirSync(shots,{recursive:true});
 async function shot(key,fraction,frame=null){
    await run(`{const el=document.getElementById('scrub');el.value='${fraction}';el.dispatchEvent(new Event('input'))}`);
    if(frame) await change('view',frame);
    await run('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');
    const result=await send('Page.captureScreenshot',{format:'png',clip:{x:rect.x,y:rect.y,width:rect.width,height:rect.height,scale:1}});
    writeFileSync(join(shots,key+'.png'),Buffer.from(result.result.data,'base64'));
 }
 async function handsAndBoots(){
    for(const [clip,t] of [['Standing',0],['Walking',.23],['Jog',.62],['Fidget',.58],['Hit',.31],['Death',.63],['Dead',.5]]){
    await change('clip',clip);
    for(const frame of ['right hand','left hand','boots'])await shot('detail_'+clip+'_'+frame.replace(' ','_'),t,frame);
 }
 }
 if(walkRevision){
   const info=await run(`({rate:Number(document.querySelector('#speed').value),before:document.querySelector('#cb').textContent,after:document.querySelector('#ca').textContent,
     files:performance.getEntriesByType('resource').map(e=>e.name).filter(s=>s.includes('mm7_m302.glb'))})`);
   if(!info.files.some(s=>s.includes('walk_review2_before'))||!info.files.some(s=>s.includes('rev='))||
      !info.before.includes('Walking')||!info.after.includes('Walking'))throw Error(JSON.stringify(info));
   await run("document.getElementById('scrub').step='any'");
   const playback=await run(`new Promise(resolve=>{
     const frames=[];document.getElementById('play').click();const t0=performance.now();
     const tick=t=>{frames.push({ms:t-t0,...window.reviewHeadSample()});
       if(t-t0>3600){document.getElementById('play').click();resolve(frames);}else requestAnimationFrame(tick);};requestAnimationFrame(tick);})`);
   if(playback.length<6||new Set(playback.map(f=>f.fraction)).size<5)throw Error('Playback stalled');
   let cycles=0;
   for(let i=1;i<playback.length;i++)cycles+=(1+playback[i].fraction-playback[i-1].fraction)%1;
   const rate=cycles/((playback.at(-1).ms-playback[0].ms)/1000);
   if(Math.abs(rate-info.rate)>.07)throw Error('Viewer rate '+rate+' expected '+info.rate);
   writeFileSync(gameRate?'review/walk_review2/browser_wander.json':'review/walk_review2/browser.json',JSON.stringify({info,geometry,rate,playback},null,2));
   if(!gameRate)for(let i=0;i<48;i++)await shot(String(i).padStart(2,'0'),i/48);
 }else if(process.argv.includes('--details')){
    await change('modelRevision','3');await ready();
    await handsAndBoots();
    for(let lod=1;lod<=3;lod++){
       await send('Page.navigate',{url:url.replace('?t=', '?lod='+lod+'&t=')});await ready();
       await change('modelRevision','3');await ready();await record(lod);await change('clip','Walking');
       for(const frame of ['right hand','boots'])await shot('lod'+lod+'_'+frame.replace(' ','_'),.23,frame);
    }
    console.log('27 hand and boot details refreshed');
 }else{
 for(let tier=0;tier<9;tier++){
    const name='m302_'+String.fromCharCode(97+Math.floor(tier/3))+(tier%3+1);
    await change('modelRevision',String(tier));await ready();
    await run("document.querySelector('[data-role=standing]').click()");
    await change('view','front');
    for(const [role,t] of [['standing',0],['walking',.23],['attack_melee',.35],['hit',.31]]){
       await run(`document.querySelector('[data-role=${role}]').click()`);await shot(name+'_'+role,t);
    }
    await run("document.querySelector('[data-role=standing]').click()");
    await change('view','head close-up');await shot(name+'_head',0);
 }
 await change('modelRevision','3');await ready();await change('view','three-quarter');
 for(const [role,points] of [['walking',[.25,.75]],['run',[.15,.45,.75]],['fidget',[.33,.63]],['dying',[.25,.55,.95]]]){
    await run(`document.querySelector('[data-role=${role}]').click()`);
    for(const t of points)await shot('motion_'+role+'_'+t,t,'three-quarter');
 }
 await handsAndBoots();
 const playback={};
 for(const clip of ['Walking','Jog']){
    await change('clip',clip);await change('view','three-quarter');
    for(let i=0;i<24;i++)await shot('cycle_'+clip+'_'+String(i).padStart(2,'0'),i/24);
    playback[clip]=await run(`new Promise(resolve=>{
       const samples=[];document.getElementById('play').click();const start=performance.now();
       function sample(t){samples.push({ms:t-start,...window.reviewHeadSample()});
          if(t-start>2400){document.getElementById('play').click();resolve(samples);}else requestAnimationFrame(sample);}
       requestAnimationFrame(sample);})`);
    if(playback[clip].length<5||new Set(playback[clip].map(x=>x.fraction)).size<4)throw Error('Playback stalled '+clip);

 }
 for(let lod=1;lod<=3;lod++){
    await send('Page.navigate',{url:url.replace('?t=', '?lod='+lod+'&t=')});await ready();
    await change('modelRevision','3');await ready();await record(lod);await change('clip','Walking');
    for(const frame of ['front','right hand','boots'])await shot('lod'+lod+'_'+frame.replace(' ','_'),.23,frame);
 }
 await send('Page.navigate',{url:url.replace('?t=', '?before=source&t=')});await ready();
 for(let tier=0;tier<9;tier++){
    const name='source_m302_'+String.fromCharCode(97+Math.floor(tier/3))+(tier%3+1);
    await change('modelRevision',String(tier));await ready();await change('view','front');
    for(const [role,t] of [['standing',0],['walking',.23],['attack_melee',.35],['hit',.31]]){
       await run(`document.querySelector('[data-role=${role}]').click()`);await shot(name+'_'+role,t);
    }
 }
 writeFileSync('review/playback.json',JSON.stringify(playback,null,2));
 writeFileSync('review/viewer_lods.json',JSON.stringify(geometry,null,2));
 console.log('169 paired captures saved');
 }
} finally {
 const closed=new Promise(resolve=>chrome.once('exit',resolve));
 await send('Browser.close');ws.close();await closed;
 rmSync(dir,{recursive:true,force:true,maxRetries:3});
}
