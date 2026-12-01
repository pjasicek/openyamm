// Headless check of the remake viewer: loads the page in Chrome (software WebGL), runs window.selfTest() (every model,
// binding, LOD, shadow LOD and skin) and fails on any problem or console error. SHOT=out.png saves a screenshot of the
// first model. Usage: node check.mjs <url> [timeout_seconds]
import {spawn} from 'node:child_process';
import {mkdtempSync, rmSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';

const url = process.argv[2];
const timeout = Number(process.argv[3] || 900) * 1000;
const profile = mkdtempSync(join(tmpdir(), 'remake-viewer-check-'));
const port = 9300 + Math.floor(Math.random() * 500);
const chrome = spawn('google-chrome', ['--headless=new', '--no-sandbox', '--use-angle=swiftshader',
  '--enable-unsafe-swiftshader', '--window-size=1600,1000', `--user-data-dir=${profile}`,
  `--remote-debugging-port=${port}`, 'about:blank'], {stdio: 'ignore'});
const sleep = ms => new Promise(r => setTimeout(r, ms));
const finish = code => { chrome.kill('SIGKILL'); try { rmSync(profile, {recursive: true, force: true}); } catch {} process.exit(code); };
setTimeout(() => { console.error('timed out'); finish(2); }, timeout);

let target;
for (let i = 0; i < 50 && !target; i++) {
  await sleep(200);
  try { target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(t => t.type === 'page'); } catch {}
}
if (!target) { console.error('Chrome did not start'); finish(2); }
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
let id = 0;
const pending = new Map(), consoleErrors = [];
ws.onmessage = event => {
  const msg = JSON.parse(event.data);
  if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg.result); pending.delete(msg.id); }
  if (msg.method === 'Runtime.exceptionThrown') consoleErrors.push(msg.params.exceptionDetails.exception?.description
    || msg.params.exceptionDetails.text);
  if (msg.method === 'Runtime.consoleAPICalled' && msg.params.type === 'error')
    consoleErrors.push(msg.params.args.map(a => a.value ?? a.description).join(' '));
};
const send = (method, params = {}) => new Promise(resolve => { const n = ++id; pending.set(n, resolve);
  ws.send(JSON.stringify({id: n, method, params})); });
const evaluate = async expression => (await send('Runtime.evaluate', {expression, returnByValue: true,
  awaitPromise: true}))?.result?.value;

await send('Runtime.enable');
await send('Page.enable');
await send('Page.navigate', {url});
let ready = false;
for (let i = 0; i < 240 && !ready; i++) {
  await sleep(500);
  ready = await evaluate('window.viewerState?.ready === true || !!window.viewerState?.error');
}
const first = await evaluate('JSON.stringify(window.viewerState)');
console.log('first load:', first);
if (process.env.SHOT) {
  await sleep(1500);
  const shot = await send('Page.captureScreenshot', {format: 'png'});
  writeFileSync(process.env.SHOT, Buffer.from(shot.data, 'base64'));
  console.log('screenshot', process.env.SHOT);
}
if (process.env.SHOT_ONLY) finish(consoleErrors.length ? 1 : 0);
const raw = await send('Runtime.evaluate', {expression: 'window.selfTest().then(p => JSON.stringify(p))',
  returnByValue: true, awaitPromise: true});
const problems = raw?.result?.value ?? JSON.stringify(raw);
console.log('self-test problems:', problems);
console.log('console errors:', JSON.stringify(consoleErrors.slice(0, 20)));
finish(problems === '[]' && !consoleErrors.length ? 0 : 1);
