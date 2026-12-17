// Record every viewer clip at normal and half speed; called by tools/run_creature_review.py.
import {spawn} from 'node:child_process';
import {readFile, writeFile, mkdir, mkdtemp, rm} from 'node:fs/promises';
import {rmSync} from 'node:fs';
const [base, output, ...specs] = process.argv.slice(2);
await mkdir(output, {recursive: true});
const profile = await mkdtemp('/tmp/openyamm-viewer-shots-');
const browser = spawn('google-chrome', ['--headless=new', '--no-sandbox', '--disable-dev-shm-usage', '--use-angle=swiftshader',
  '--enable-unsafe-swiftshader', '--remote-debugging-port=0', '--remote-allow-origins=*', '--no-first-run',
  '--user-data-dir=' + profile, 'about:blank'], {stdio: ['ignore', 'ignore', 'ignore']});
const sleep = ms => new Promise(r => setTimeout(r, ms));
// Never leave Chrome behind: a signal (timeout, tool time limit) or a hang skips the finally block below.
const stop = code => { browser.kill('SIGKILL'); try { rmSync(profile, {recursive: true, force: true}); } catch {} process.exit(code); };
for (const sig of ['SIGTERM', 'SIGINT', 'SIGHUP']) process.on(sig, () => stop(3));
setTimeout(() => { console.error('capture_playback: overall time limit reached'); stop(5); }, 60 * 60 * 1000).unref();
let ws, serial = 0;
try {
  let port;
  for (let i = 0; i < 100 && !port; ++i) { try { port = Number((await readFile(profile + '/DevToolsActivePort', 'utf8')).split('\n')[0]); } catch {} await sleep(100); }
  if (!port) throw Error('Chrome did not start; desktop socket access may require the saved review-wrapper approval');
  const page = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(p => p.type === 'page');
  ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  const pending = new Map();
  ws.onmessage = e => { const m = JSON.parse(e.data), p = pending.get(m.id); if (p) { pending.delete(m.id); m.error ? p.reject(m.error) : p.resolve(m.result); } };
  const send = (method, params = {}) => new Promise((resolve, reject) => { const id = ++serial; pending.set(id, {resolve, reject}); ws.send(JSON.stringify({id, method, params})); });
  const evaluate = async expr => (await send('Runtime.evaluate', {expression: expr, awaitPromise: true, returnByValue: true})).result.value;
  const until = async expr => { for (let i = 0; i < 300; ++i) { if (await evaluate(expr)) return; await sleep(100); } throw Error('timeout ' + expr); };
  const input = (id, value) => evaluate(`(()=>{const e=document.getElementById(${JSON.stringify(id)});e.value=${JSON.stringify(value)};e.dispatchEvent(new Event('change'));})()`);
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', {width: 1440, height: 1060, deviceScaleFactor: 1, mobile: false});
  await send('Page.navigate', {url: base});
  await until("document.body.dataset.ready==='true'");
  const report=[];
  const clips=await evaluate("[...document.querySelectorAll('#clip option')].map(o=>o.value)");
  if (clips.some(c=>!/^[A-Za-z0-9_. -]+$/.test(c))) throw Error('Clip names must be safe capture filenames');
  for (const speed of [1,.5]) {
    await input('speed',String(speed));
    for (const clip of clips) {
      await input('clip',clip); await input('time',0);
      await evaluate("document.querySelector('[data-view=quarter]').click()");
      await input('focus','body'); await sleep(100);
      await evaluate(`window.captureChunks=[];window.captureRecorder=new MediaRecorder(document.querySelector('#model').captureStream(30),{mimeType:'video/webm'});captureRecorder.ondataavailable=e=>captureChunks.push(e.data);captureRecorder.start();document.getElementById('play').click();`);
      const duration=await evaluate("Number(document.getElementById('time').max)");
      let frames=[];
      for(let i=0;i<6;i++){
        await sleep((duration/speed)*1000/6);
        const state=await evaluate("({time:document.getElementById('time').value,readout:document.getElementById('readout').textContent})");
        const r=await send('Page.captureScreenshot',{format:'png',clip:{x:16,y:104,width:1036,height:763,scale:1}});
        const file=`${clip}-${speed}-${i}.png`;await writeFile(`${output}/${file}`,Buffer.from(r.data,'base64'));frames.push({...state,file});
      }
      const data=await evaluate(`new Promise(resolve=>{captureRecorder.onstop=async()=>{const r=new FileReader();r.onload=()=>resolve(r.result.split(',')[1]);r.readAsDataURL(new Blob(captureChunks,{type:'video/webm'}));};captureRecorder.stop();})`);
      await writeFile(`${output}/${clip}-${speed}.webm`,Buffer.from(data,'base64'));
      report.push({clip,speed,duration,frames});
    }
  }
  await writeFile(`${output}/playback.json`,JSON.stringify(report,null,2));
  console.log('PLAYBACK', report.length);
} finally { ws?.close(); browser.kill(); await sleep(300); await rm(profile, {recursive: true, force: true}).catch(() => {}); }
