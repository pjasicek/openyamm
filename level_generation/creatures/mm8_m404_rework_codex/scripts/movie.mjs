import { spawn } from 'node:child_process';
import { mkdtempSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { dirname,join,resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
const project=resolve(dirname(fileURLToPath(import.meta.url)),'..');
const dst=join(project,'review','matched');
mkdirSync(dst,{recursive:true});
const profile=mkdtempSync(join(process.env.TMPDIR,'shots-'));
const port=9600+Math.floor(Math.random()*250);
const chrome=spawn('google-chrome',['--headless=new','--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader',
    '--user-data-dir='+profile,'--remote-debugging-port='+port,'about:blank'],{stdio:['ignore','ignore','pipe']});
chrome.stderr.on('data',d=>{if(/FATAL|socket|Singleton/.test(d))process.stderr.write(d);});
const wait=ms=>new Promise(r=>setTimeout(r,ms));
try{
    let target;
    for(let i=0;i<80&&!target;i++){await wait(250);try{target=(await (await fetch('http://127.0.0.1:'+port+'/json/list')).json()).find(x=>x.type==='page');}catch{}}
    const ws=new WebSocket(target.webSocketDebuggerUrl);
    await new Promise(r=>ws.onopen=r);
    const pending=new Map(),errors=[];let seq=0;
    ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id && pending.has(m.id)){pending.get(m.id)(m);pending.delete(m.id);}
        if(m.method==='Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.text);};
    const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;pending.set(id,m=>m.error?reject(Error(m.error.message)):resolve(m.result));ws.send(JSON.stringify({id,method,params}));});
    const ev=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value;};
    await send('Runtime.enable');
    await send('Emulation.setDeviceMetricsOverride',{width:1540,height:940,deviceScaleFactor:1,mobile:false});
    await send('Page.navigate',{url:'http://127.0.0.1:8912/level_generation/creatures/mm8_m404_rework_codex/review/viewer/?t=0&role=standing#mm8_m404'});
    async function ready(){for(let i=0;i<150;i++){await wait(250);if(await ev("document.body?.dataset.ready==='true' && document.querySelector('#error').hidden"))return;}throw Error('Viewer load timed out');}
    await ready();
    const movie=join(project,'work','movie');mkdirSync(movie,{recursive:true});
    await send('Emulation.setDeviceMetricsOverride',{width:1230,height:700,deviceScaleFactor:1,mobile:false});
    const rates=JSON.parse((await import('node:fs')).readFileSync(join(project,'review','after','gait-standard.json')))[0].rows;
    const maw=JSON.parse((await import('node:fs')).readFileSync(join(project,'review','after','gait-maw.json')))[0].rows;
    let frame=0;const segments=[];
    for(const view of ['front','side']) for(const [clip,duration,rate,cycles,label] of [
        ['Walking',.8,rates[0].rate,2,'Standard wander'],['Jog',.8,rates[1].rate,2,'Standard chase'],
        ['Sprint',.62,maw[1].rate,2,'MAW chase'],['Attack',38/30,1,1,'Sword strike'],
        ...(view==='side'?[['Hit',.5,1,1,'Hit'],['Fidget',70/30,1,1,'Look-around'],['Death',1.4,1,1,'Sword release']]:[]) ]){
        const start=frame;await ev(`{const c=document.querySelector('#clip');c.value='${clip}';c.dispatchEvent(new Event('change'));
            const v=document.querySelector('#view');v.value='${view}';v.dispatchEvent(new Event('change'));
            window.frameCycle('${view}');const badge=document.querySelector('#cb');badge.textContent='${label} · ${view} · ${rate.toFixed(2)}×';}`);
        const box=await ev("document.querySelector('#stage').getBoundingClientRect().toJSON()");
        for(let i=0;i<Math.round(24*cycles*duration/rate);i++){
          const phase=(i*rate/(24*duration))%1;
          await ev(`new Promise(resolve=>{const s=document.querySelector('#scrub');s.value=${phase};s.dispatchEvent(new Event('input'));
              requestAnimationFrame(()=>requestAnimationFrame(resolve));})`);
          const shot=await send('Page.captureScreenshot',{format:'jpeg',quality:90,clip:{x:box.x,y:box.y,width:box.width,height:box.height,scale:1}});
          writeFileSync(join(movie,String(frame++).padStart(4,'0')+'.jpg'),Buffer.from(shot.data,'base64'));
        }
        segments.push({view,clip,rate,start,end:frame-1});console.log(view,clip,frame);
    }
    writeFileSync(join(movie,'segments.json'),JSON.stringify(segments));
    if(errors.length)throw Error(errors.join('\n'));
    ws.close();
}finally{chrome.kill('SIGTERM');await new Promise(r=>chrome.exitCode===null && chrome.signalCode===null?chrome.once('exit',r):r());rmSync(profile,{recursive:true,force:true,maxRetries:4});}
