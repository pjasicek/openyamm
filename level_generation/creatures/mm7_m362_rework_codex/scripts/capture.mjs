import { readFileSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { mkdtempSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { dirname,join,resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
const project=resolve(dirname(fileURLToPath(import.meta.url)),'..');
if (readFileSync(join(project,'review/gates/validator.log'),'utf8').includes('REFUSED Peasant Human2')) throw Error('Candidate validation pending');
const mode=process.argv[2]||'stills';
const cycle=mode.startsWith('cycle-'), donor=mode.includes('donor');
const walk=cycle;
const role=mode.endsWith('jog')?'run':'walking';
const dst=walk ? join(project,'work',mode) : join(project,'review','matched');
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
    await send('Emulation.setDeviceMetricsOverride',{width:walk?1080:1440,height:walk?740:900,deviceScaleFactor:1,mobile:false});
    const endpoint='http://127.0.0.1:8912/level_generation/creatures/mm7_m362_rework_codex/review/viewer/';
    const url=endpoint+(walk?'?fullbody=1&t=0&role=':'?t=0&role=')+(cycle?role:'standing')+'&view=three-quarter#'+(donor?'donor':'mm7_m362');
    await send('Page.navigate',{url});
    async function ready(){for(let i=0;i<150;i++){await wait(250);if(await ev("document.body?.dataset.ready==='true' && document.querySelector('#error').hidden"))return;}throw Error('Viewer load timed out');}
    await ready();
    if(walk){
        const labels=await ev("[document.querySelector('#cb').textContent,document.querySelector('#ca').textContent]");
        console.log(mode,labels);
        await ev("document.querySelectorAll('.label,.clipname').forEach(e=>e.hidden=true)");
        if (!labels[1].startsWith(role==='run'?'Jog':'Walking'))throw Error('Incorrect selected clip');
        const box=await ev("document.querySelector('#stage').getBoundingClientRect().toJSON()");
        for(let i=0;i<48;i++){
            await ev(`(async()=>{const s=document.querySelector('#scrub');s.step='any';s.value=${i}/48;s.dispatchEvent(new Event('input'));
                await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));})()`);
            const shot=await send('Page.captureScreenshot',{format:'png',clip:{x:box.x,y:box.y,width:box.width,height:box.height,scale:1}});
            writeFileSync(join(dst,String(i).padStart(2,'0')+'.png'),Buffer.from(shot.data,'base64'));
        }
    } else for(let t=0;t<9;t++){
        if(mode==='details' && t%4!==0) continue;
        if(t){await ev(`{const e=document.querySelector('#modelRevision');e.value='${t}';e.dispatchEvent(new Event('change'));}`);await ready();}
        for(const [role,phase,view,tag] of [['standing',0,'front','standing'],['walking',.26,'three-quarter','walking'],['attack_melee',.52,'three-quarter','attack_melee'],['attack_ranged',.76,'three-quarter','attack_ranged'],['hit',.50,'three-quarter','hit'],['standing',0,'head close-up','face'],['standing',0,'neck and chest','chest'],...(t%4===0?[['walking',.67,'belt and hands','belt'],['run',.15,'boots','boots'],['fidget',.5,'three-quarter','fidget'],['dying',.65,'side','death'],['run',.55,'three-quarter','jog']]:[])]){
            if(mode==='details' && !['belt','boots','death'].includes(tag)) continue;
            await ev(`{document.querySelector('[data-role="${role}"]').click();const s=document.querySelector('#scrub');s.value=${phase};s.dispatchEvent(new Event('input'));
                const v=document.querySelector('#view');v.value='${view}';v.dispatchEvent(new Event('change'));}`);
            await ev('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');
            const box=await ev("document.querySelector('#stage').getBoundingClientRect().toJSON()");
            const shot=await send('Page.captureScreenshot',{format:'png',clip:{x:box.x,y:box.y,width:box.width,height:box.height,scale:1}});
            writeFileSync(join(dst,(367+t)+'_'+tag+'.png'),Buffer.from(shot.data,'base64'));
        }
        console.log('captured',367+t);
    }
    if(errors.length)throw Error(errors.join('\n'));
    ws.close();
}finally{const cmd=(await import('node:child_process')).execFileSync('ps',['-o','pid,ppid,cmd','-p',String(chrome.pid)],{encoding:'utf8'});if(cmd.includes(profile)&&!chrome.exitCode)chrome.kill('SIGTERM');await new Promise(r=>chrome.exitCode===null && chrome.signalCode===null?chrome.once('exit',r):r());rmSync(profile,{recursive:true,force:true,maxRetries:4});}
