import { createHash } from 'node:crypto';
import { spawn } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { dirname,join,resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
const project=resolve(dirname(fileURLToPath(import.meta.url)),'..');
const jog=process.argv.includes('--jog'),walk=jog||process.argv.includes('--walk'),raw=process.argv.includes('--raw');
const dst=walk ? join(project,'work',jog?'jog_frames':'walk_frames') : join(project,'review',raw?'control':'matched');
mkdirSync(dst,{recursive:true});
process.chdir(project);process.env.TMPDIR='/proc/'+process.pid+'/cwd/work/tmp';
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
    const pending=new Map(),errors=[],poses=[];let seq=0;
    ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id && pending.has(m.id)){pending.get(m.id)(m);pending.delete(m.id);}
        if(m.method==='Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.text);};
    const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;pending.set(id,m=>m.error?reject(Error(m.error.message)):resolve(m.result));ws.send(JSON.stringify({id,method,params}));});
    const ev=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value;};
    await send('Runtime.enable');
    await send('Emulation.setDeviceMetricsOverride',{width:walk?1140:1540,height:walk?760:940,deviceScaleFactor:1,mobile:false});
    await send('Page.navigate',{url:'http://127.0.0.1:8912/level_generation/creatures/mm7_m372_rework_codex/review/viewer/'+(walk?(jog?'?role=run&view=three-quarter':'?role=walking&view=three-quarter'):raw?'?control=raw&t=.25&role=walking&view=three-quarter':'?t=0&role=standing')+'#mm7_m372'});
    async function ready(){for(let i=0;i<150;i++){await wait(250);if(await ev("document.body?.dataset.ready==='true' && document.querySelector('#error').hidden"))return;}throw Error('Viewer load timed out');}
    await ready();
    const expected=createHash('sha256').update(readFileSync(join(project,'export/mm7_m372.glb'))).digest('hex');
    const resources=await ev("performance.getEntriesByType('resource').map(e=>e.name).filter(u=>u.includes('mm7_m372.glb'))");
    if(!resources.some(u=>u.includes('rev='+expected.slice(0,16))))throw Error('Viewer did not load the current source hash');
    if(raw){
        const labels=await ev("[document.querySelector('#cb').textContent,document.querySelector('#ca').textContent]");
        if(!labels[0].startsWith('Walk · 0.90 s')||!labels[1].startsWith('Walk2 · 1.00 s'))throw Error('Incorrect raw donor control '+labels);
        const box=await ev("document.querySelector('#stage').getBoundingClientRect().toJSON()");
        const shot=await send('Page.captureScreenshot',{format:'png',clip:{x:box.x,y:box.y,width:box.width,height:box.height,scale:1}});
        writeFileSync(join(dst,'raw_walk.png'),Buffer.from(shot.data,'base64'));
    } else if(walk){
        const timing=await ev(`(async()=>{
          const el = id=>document.getElementById(id);
          if(el('play').textContent.trim()==='Play') el('play').click();
          if(el('speed').value!=='1') throw Error('Wrong playback settings');
          const frames=[];
          await new Promise(resolve=>requestAnimationFrame(function tick(t){
            frames.push([t,Number(el('scrub').value)]);
            if(t-frames[0][0]<5000) requestAnimationFrame(tick); else resolve();
          }));
          return {sync:el('sync').checked,speed:el('speed').value,labels:[el('cb').textContent,el('ca').textContent], resources:performance.getEntriesByType('resource').map(e=>e.name).filter(u=>u.includes('mm7_m372.glb')), frames};
        })()`);
        writeFileSync((jog?join(dst,'timing.json'):join(project,'review/walk/viewer_timing.json')),JSON.stringify(timing,null,1));
        if(jog?timing.labels.some(l=>!l.startsWith('Jog · ')):timing.labels.some(l=>!l.startsWith('Walk2 · 1.00 s')))throw Error('Incorrect walk duration');
        const box=await ev("document.querySelector('#stage').getBoundingClientRect().toJSON()");
        for(let i=0;i<48;i++){
            await ev(`(async()=>{const s=document.querySelector('#scrub');s.step='any';s.value=${i}/48;s.dispatchEvent(new Event('input'));
                await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));})()`);
            const shot=await send('Page.captureScreenshot',{format:'png',clip:{x:box.x,y:box.y,width:box.width,height:box.height,scale:1}});
            writeFileSync(join(dst,String(i).padStart(2,'0')+'.png'),Buffer.from(shot.data,'base64'));
        }
    } else for(let t=0;t<(process.argv.includes('--trial')?1:9);t++){
        if(t){await ev(`{const e=document.querySelector('#modelRevision');e.value='${t}';e.dispatchEvent(new Event('change'));}`);await ready();}
        for(const [role,phase,view,tag] of [['standing',0,'front','standing'],['walking',.26,'three-quarter','walking'],['attack_melee',.52,'three-quarter','attack_melee'],['attack_ranged',.76,'three-quarter','attack_ranged'],['hit',.50,'three-quarter','hit'],['standing',0,'head close-up','face'],['dying',.70,'three-quarter','death'],['walking',.23,'distance','distance'],...(t>0?[['run',.45,'side','jog'],['fidget',.5,'three-quarter','fidget'],['dead',0,'side','dead']]:[]),...(t>0&&t<6?[['walking',.32,'rear veil','veil_back'],['walking',.32,'rear hand','hands_back'],['walking',.5,'hem','hem']]:[]),...(t===0?[['run',.45,'side','jog'],['walking',.32,'rear veil','veil_back'],['walking',.32,'rear hand','hands_back'],['fidget',.5,'three-quarter','fidget'],['dying',.60,'side','fall'],['dead',0,'side','dead'],['walking',.5,'hem','hem'],['walking',.31,'head close-up','look_left'],['standing',0,'head close-up','look_right'],['standing',0,'head close-up','look_up'],['standing',0,'head close-up','look_down']]:[]),...(t===0?['left hand','right hand','left foot','right foot'].map(v=>['standing',0,v,v.replace(' ','_')]):[])]){
            await ev(`{const button=document.querySelector('[data-role="${role}"]');if(button)button.click();else {const cl=document.querySelector('#clip');cl.value='Dead';cl.dispatchEvent(new Event('change'));}
                document.querySelector('#look').value='${({look_left:'-60,0',look_right:'60,0',look_up:'0,35',look_down:'0,-35'})[tag]||'0,0'}';const s=document.querySelector('#scrub');s.value=${phase};s.dispatchEvent(new Event('input'));
                const v=document.querySelector('#view');v.value='${view}';v.dispatchEvent(new Event('change'));}`);
            await wait(230);
            const state=await ev("({before:document.querySelector('#cb').textContent,after:document.querySelector('#ca').textContent,phase:+document.querySelector('#scrub').value,tier:document.querySelector('#modelRevision').value,look:document.querySelector('#look').value,view:document.querySelector('#view').value})");
            await ev("(async()=>{await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));const image=document.querySelector('#native');await image.decode();})()");
            const native=await ev("({url:document.querySelector('#native').getAttribute('src'),ready:document.querySelector('#native').complete && document.querySelector('#native').naturalWidth>0})");
            if(!native.ready || !native.url.startsWith('native/'+(373+(t<6?t:t-3))+'_'))throw Error('Incorrect native palette/frame '+JSON.stringify(native));
            state.native=native.url;
            const bound={standing:'Standing',walking:'Walk2',attack_melee:'Walking',attack_ranged:'Walking',hit:'Hit',run:'Jog',fidget:'Fidget',dying:'Death',dead:'Dead'}[role];
            if(!state.before.startsWith(bound+' · ') || !state.after.startsWith(bound+' · ') || Math.abs(state.phase-phase)>.001 || +state.tier!==t || state.view!==view)throw Error('Incorrect capture state '+tag+JSON.stringify(state));
            poses.push({descriptor:376+t,role,tag,...state});
            const box=await ev("document.querySelector('#stage').getBoundingClientRect().toJSON()");
            const shot=await send('Page.captureScreenshot',{format:'png',clip:{x:box.x,y:box.y,width:box.width,height:box.height,scale:1}});
            writeFileSync(join(dst,(376+t)+'_'+tag+'.png'),Buffer.from(shot.data,'base64'));
        }
        console.log('captured',376+t);
    }
    if(errors.length)throw Error(errors.join('\n'));
    const receipt={source:expected,resources,errors,poses};
    writeFileSync(join(dst,'capture.json'),JSON.stringify(receipt,null,2));
    ws.close();
}finally{chrome.kill('SIGTERM');await new Promise(r=>chrome.exitCode===null && chrome.signalCode===null?chrome.once('exit',r):r());rmSync(profile,{recursive:true,force:true,maxRetries:4});}
