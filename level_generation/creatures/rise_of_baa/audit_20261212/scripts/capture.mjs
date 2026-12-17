// Close-up audit captures from a family's three.js review viewer (headless Chrome, swiftshader), driven by plan.json.
//   node capture.mjs <plan.json> <out dir> [port] [tier id ...]
// The viewer's stage is pinned to an 800x800 square at the page's top-left; each shot restores a saved-frame hash
// (clip, time, camera, target) and screenshots that square to <out>/<tier>/raw/<name>.jpg. Existing files are kept
// (resume). Chrome is killed on every exit path: normal end, error, SIGTERM/SIGINT/SIGHUP and a time limit.
import {spawn} from 'node:child_process';
import {readFile, writeFile, mkdir, mkdtemp, rm, access} from 'node:fs/promises';

const [planPath, outDir, portArg, ...only] = process.argv.slice(2);
const port = Number(portArg || 8912);
const LIMIT_MS = 90 * 60 * 1000;
const plan = JSON.parse(await readFile(planPath, 'utf8'));
const profile = await mkdtemp('/tmp/openyamm-rob-audit-');
const browser = spawn('google-chrome', ['--headless=new', '--no-sandbox', '--disable-dev-shm-usage', '--use-angle=swiftshader',
  '--enable-unsafe-swiftshader', '--remote-debugging-port=0', '--remote-allow-origins=*', '--no-first-run',
  '--user-data-dir=' + profile, 'about:blank'], {stdio: ['ignore', 'ignore', 'ignore']});
const die = code => { try { browser.kill('SIGKILL'); } catch {} process.exit(code); };
for (const signal of ['SIGTERM', 'SIGINT', 'SIGHUP']) process.on(signal, () => die(1));
process.on('uncaughtException', e => { console.error('uncaught', e); die(3); });
process.on('unhandledRejection', e => { console.error('unhandled', e); die(3); });
const timer = setTimeout(() => { console.error('time limit'); die(4); }, LIMIT_MS);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const exists = p => access(p).then(() => true, () => false);
let ws, serial = 0, count = 0, failed = 0;
try {
  let devPort;
  for (let i = 0; i < 100 && !devPort; ++i) { try { devPort = Number((await readFile(profile + '/DevToolsActivePort', 'utf8')).split('\n')[0]); } catch {} await sleep(100); }
  const page = (await (await fetch(`http://127.0.0.1:${devPort}/json/list`)).json()).find(p => p.type === 'page');
  ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  const pending = new Map();
  const logs = [];
  ws.onmessage = e => {
    const m = JSON.parse(e.data), p = pending.get(m.id);
    if (p) { pending.delete(m.id); m.error ? p.reject(m.error) : p.resolve(m.result); }
    else if (m.method === 'Runtime.exceptionThrown') logs.push(JSON.stringify(m.params.exceptionDetails).slice(0, 300));
    else if (m.method === 'Fetch.requestPaused') patchViewer(m.params).catch(err => logs.push('patch: ' + err));
  };
  // three.js culls a skinned primitive by the bounding sphere of the pose it was first drawn in, so a merged prop
  // vanishes from close-ups once the hand swings away. Served review.js gets frustum culling off on the model.
  const patchViewer = async p => {
    const body = await send('Fetch.getResponseBody', {requestId: p.requestId});
    let src = body.base64Encoded ? Buffer.from(body.body, 'base64').toString('utf8') : body.body;
    src = src.replace('scene.add(model);', 'scene.add(model);model.traverse(o=>{o.frustumCulled=false;});window.__auditNoCull=1;');
    await send('Fetch.fulfillRequest', {requestId: p.requestId, responseCode: 200,
      responseHeaders: [{name: 'Content-Type', value: 'text/javascript'}, {name: 'Cache-Control', value: 'no-store'}],
      body: Buffer.from(src, 'utf8').toString('base64')});
  };
  const send = (method, params = {}) => new Promise((resolve, reject) => { const id = ++serial; pending.set(id, {resolve, reject}); ws.send(JSON.stringify({id, method, params})); });
  const evaluate = async expr => (await send('Runtime.evaluate', {expression: expr, awaitPromise: true, returnByValue: true})).result.value;
  const until = async (expr, n = 600) => { for (let i = 0; i < n; ++i) { if (await evaluate(expr)) return; await sleep(100); } throw Error('timeout ' + expr); };
  await send('Page.enable'); await send('Runtime.enable');
  await send('Network.enable'); await send('Network.setCacheDisabled', {cacheDisabled: true});
  await send('Fetch.enable', {patterns: [{urlPattern: '*/review.js*', requestStage: 'Response'}]});
  await send('Emulation.setDeviceMetricsOverride', {width: 1200, height: 900, deviceScaleFactor: 1, mobile: false});
  const css = '#stage{position:fixed!important;left:0!important;top:0!important;width:800px!important;height:800px!important;' +
    'min-height:0!important;z-index:9999!important;border-radius:0!important}#badge,#marks{display:none!important}';
  for (const tier of plan.tiers) {
    if (only.length && !only.includes(tier.id)) continue;
    const dir = `${outDir}/${tier.id}/raw`;
    await mkdir(dir, {recursive: true});
    const todo = [];
    for (const s of tier.shots) if (!(await exists(`${dir}/${s.name}.jpg`))) todo.push(s);
    if (!todo.length) { console.log('TIER', tier.id, 'complete'); continue; }
    const url = `http://127.0.0.1:${port}/${plan.viewer}/?model=${encodeURIComponent(tier.id)}`;
    await send('Page.navigate', {url});
    await sleep(500);
    await until("document.body.dataset.ready==='true'");
    const sel = await evaluate('window.reviewState && window.reviewState.model_id');
    if (sel !== tier.id) throw Error(`viewer selected ${sel}, wanted ${tier.id}`);
    if (!(await evaluate('window.__auditNoCull===1'))) throw Error('review.js not patched (frustum culling still on): ' + logs.join(' | '));
    await evaluate(`(()=>{const s=document.createElement('style');s.textContent=${JSON.stringify(css)};document.head.append(s);})()`);
    await sleep(1500);
    let nonce = 0;
    for (const s of todo) {
      const state = {clip: s.clip, time_seconds: s.t, view: 'front', focus: 'body', camera: s.camera, target: s.target,
                     note: `audit ${++nonce} ${Date.now()}`};
      const got = await evaluate(`new Promise(r=>{location.hash=${JSON.stringify(encodeURIComponent(JSON.stringify(state)))};` +
        `setTimeout(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(window.reviewState&&` +
        `[window.reviewState.clip,window.reviewState.time_seconds,window.reviewState.camera])))),60);})`);
      if (!got || got[0] !== s.clip || Math.abs(got[1] - s.t) > 1e-3) { console.error('state mismatch', s.name, JSON.stringify(got)); failed++; continue; }
      const r = await send('Page.captureScreenshot', {format: 'jpeg', quality: 92, clip: {x: 0, y: 0, width: 800, height: 800, scale: 1}});
      await writeFile(`${dir}/${s.name}.jpg`, Buffer.from(r.data, 'base64'));
      count++;
    }
    console.log('TIER', tier.id, 'shots', todo.length);
  }
  if (logs.length) console.error('page exceptions:', logs.slice(0, 5).join('\n'));
  console.log('SHOTS', count, 'FAILED', failed);
} finally {
  clearTimeout(timer);
  ws?.close(); browser.kill('SIGKILL'); await sleep(300); await rm(profile, {recursive: true, force: true}).catch(() => {});
}
process.exit(failed ? 2 : 0);
