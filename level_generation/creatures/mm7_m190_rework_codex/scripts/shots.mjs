import { spawn } from 'node:child_process';
import { mkdtempSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { dirname,join,resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
const project=resolve(dirname(fileURLToPath(import.meta.url)),'..');
const dst=join(project,'review','matched');
mkdirSync(dst,{recursive:true});
const profile=mkdtempSync(join(project,'work','tmp','shots-'));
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
    await send('Page.navigate',{url:'http://127.0.0.1:8912/level_generation/creatures/mm7_m190_rework_codex/review/viewer/?t=0&role=standing#mm7_m190'});
    async function ready(){for(let i=0;i<150;i++){await wait(250);if(await ev("document.body?.dataset.ready==='true' && document.querySelector('#error').hidden"))return;}throw Error('Viewer load timed out');}
    await ready();
    for(let t=0;t<3;t++){
        if(t){await ev(`{const e=document.querySelector('#modelRevision');e.value='${t}';e.dispatchEvent(new Event('change'));}`);await ready();}
        for(const [role,phase,view,tag] of [['standing',0,'front','standing'],['walking',.26,'three-quarter','walking'],['attack_melee',.46,'three-quarter','attack_melee'],['attack_melee',.56,'side','contact'],['hit',.50,'three-quarter','hit'],['standing',0,'head close-up','face'],...(t===0?[...['grip','boots','skirt'].map(v=>['standing',0,v,v]),['Sprint',.72,'skirt','sprint_skirt'],['Sprint',.091,'skirt','sprint_early'],['Running',.68,'three-quarter','running'],['Sprint',.28,'three-quarter','sprint'],['Death',.39,'three-quarter','death']]:[])]){
            const action=role[0]===role[0].toUpperCase() ? `const c=document.querySelector('#clip');c.value='${role}';c.dispatchEvent(new Event('change'));` : `document.querySelector('[data-role="${role}"]').click();`;
            await ev(`{${action}const s=document.querySelector('#scrub');s.value=${phase};s.dispatchEvent(new Event('input'));
                const v=document.querySelector('#view');v.value='${view}';v.dispatchEvent(new Event('change'));}`);
            await wait(230);
            const box=await ev("document.querySelector('#stage').getBoundingClientRect().toJSON()");
            const shot=await send('Page.captureScreenshot',{format:'png',clip:{x:box.x,y:box.y,width:box.width,height:box.height,scale:1}});
            writeFileSync(join(dst,(229+t)+'_'+tag+'.png'),Buffer.from(shot.data,'base64'));
        }
        console.log('captured',229+t);
    }
    if(errors.length)throw Error(errors.join('\n'));
    ws.close();
}finally{chrome.kill('SIGTERM');await new Promise(r=>chrome.exitCode===null && chrome.signalCode===null?chrome.once('exit',r):r());rmSync(profile,{recursive:true,force:true,maxRetries:4});}
