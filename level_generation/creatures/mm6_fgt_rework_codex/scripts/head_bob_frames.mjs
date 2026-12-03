// Capture the project's existing material viewer at matching gait phases. Each side keeps the same camera.
import {spawn} from 'node:child_process';
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const project = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const frames = path.join(project,'work/head_bob_frames');
await fs.mkdir(frames,{recursive:true});
const profile = await fs.mkdtemp(path.join(process.env.TMPDIR,'bob-chrome-'));
const chrome = spawn('google-chrome',['--headless=new','--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader',
    '--disable-dev-shm-usage','--remote-debugging-port=0','--window-size=960,520','--user-data-dir='+profile,'about:blank'],{stdio:'ignore'});
const wait = ms => new Promise(resolve=>setTimeout(resolve,ms));
let socket, send;
try {
    let port;
    for(let i=0;i<80 && !port;i++){
        try{port=(await fs.readFile(path.join(profile,'DevToolsActivePort'),'utf8')).split('\n')[0]}catch{await wait(100)}
    }
    const target=(await(await fetch('http://127.0.0.1:'+port+'/json/list')).json()).find(x=>x.type==='page');
    socket=new WebSocket(target.webSocketDebuggerUrl);
    await new Promise(resolve=>socket.onopen=resolve);
    let id=0; const pending=new Map();
    socket.onmessage=e=>{const m=JSON.parse(e.data);if(m.id && pending.has(m.id)) {pending.get(m.id)(m);pending.delete(m.id)}};
    send=(method,params={})=>new Promise(resolve=>{pending.set(++id,resolve);socket.send(JSON.stringify({id,method,params}))});
    const js=async expression=>{
        const reply=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
        if(reply.result.exceptionDetails)throw Error(reply.result.exceptionDetails.text);
        return reply.result.result.value;
    };
    await send('Emulation.setDeviceMetricsOverride',{width:960,height:520,deviceScaleFactor:1,mobile:false});
    await send('Page.enable');
    await send('Page.navigate',{url:'http://127.0.0.1:8912/level_generation/creatures/mm6_fgt_rework_codex/review/viewer/?t=0&role=walking&view=side#mm6_fgt'});
    let ready=false;
    for(let n=0;n<150&&!ready;n++){await wait(150);ready=await js("document.body?.dataset.ready==='true'")}
    if(!ready)throw Error('Viewer did not load');
    const loaded=await js("performance.getEntriesByType('resource').map(e=>e.name)");
    if(!['/work/before_rework/mm6_fgt.glb','/export/mm6_fgt.glb'].every(name=>loaded.some(url=>url.includes(name))))
        throw Error('Could not verify both body source paths in the browser');
    const inputs=JSON.parse(await fs.readFile(path.join(project,'review/head_bob/verification.json'),'utf8')).sources;
    for(const [name,suffix] of [['installed','/work/before_rework/mm6_fgt.glb'],['candidate','/export/mm6_fgt.glb']]){
        const url=loaded.find(entry=>entry.includes(suffix));
        const digest=await js(`(async()=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await(await fetch(${JSON.stringify(url)})).arrayBuffer())),b=>b.toString(16).padStart(2,'0')).join(''))()`);
        if(digest!==inputs[name].sha256)throw Error('Incorrect '+name+' body in side view');
        console.log(name,digest);
    }
    console.log(loaded.filter(url=>url.includes('.glb')).join('\n'));
    await js(`const style=document.createElement('style');style.textContent='#stage{position:fixed;inset:0;z-index:5}#stage .label,#stage .clipname{display:none}';document.head.append(style);`);
    await wait(100);
    const metrics=JSON.parse(await fs.readFile(path.join(project,'review/head_bob/metrics.json'),'utf8'));
    for(const gait of ['Walking','Sprint','Running']){
        const meta=metrics.candidate[gait];
        const count=Math.max(24,Math.ceil(meta.duration/meta.rate*48));
        await js(`document.getElementById('clip').value=${JSON.stringify(gait)};document.getElementById('clip').dispatchEvent(new Event('change'));
            document.getElementById('view').value='side';document.getElementById('view').dispatchEvent(new Event('change'));`);
        for(let i=0;i<count;i++){
            await js(`document.getElementById('scrub').value=${i/count};document.getElementById('scrub').dispatchEvent(new Event('input'));
                new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true))))`);
            const shot=await send('Page.captureScreenshot',{format:'png'});
            await fs.writeFile(path.join(frames,gait+'-'+String(i).padStart(3,'0')+'.png'),Buffer.from(shot.result.data,'base64'));
        }
        console.log(gait,count);
    }
} finally {
    if(send){await send('Browser.close');socket.close()}
}
