// Loads the review page in headless Chrome and checks it: no script error, every image loaded, every effect has its
// frames, a strip click switches the large frame, every sound's audio loads (metadata, a duration over 0). Saves a
// screenshot at 1400 px and one at 390 px (phone).
// Usage: node check_viewer.mjs <url> <screenshot.png> <phone.png>
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const [url, shot, phone] = process.argv.slice(2);
const profile = mkdtempSync(join(tmpdir(), 'summoner-viewer-'));
const port = 9600 + Math.floor(Math.random() * 150);
const chrome = spawn('google-chrome', ['--headless=new', '--no-sandbox', `--user-data-dir=${profile}`,
  `--remote-debugging-port=${port}`, '--window-size=1400,1000', '--autoplay-policy=no-user-gesture-required',
  'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const finish = code => { chrome.kill('SIGKILL'); try { rmSync(profile, { recursive: true, force: true }); } catch {}
  process.exit(code); };

let target;
for (let i = 0; i < 50 && !target; i++) {
  await sleep(200);
  try { target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(t => t.type === 'page'); }
  catch {}
}
if (!target) { console.error('Chrome did not start'); finish(2); }
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
let id = 0; const pending = new Map(); const errors = [];
ws.onmessage = event => {
  const msg = JSON.parse(event.data);
  if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg.result); pending.delete(msg.id); }
  if (msg.method === 'Runtime.exceptionThrown') errors.push(msg.params.exceptionDetails.exception?.description
    || msg.params.exceptionDetails.text);
  if (msg.method === 'Runtime.consoleAPICalled' && msg.params.type === 'error')
    errors.push(msg.params.args.map(a => a.value ?? a.description).join(' '));
  if (msg.method === 'Log.entryAdded' && msg.params.entry.level === 'error') errors.push(msg.params.entry.text);
};
const send = (method, params = {}) => new Promise(resolve => { const n = ++id; pending.set(n, resolve);
  ws.send(JSON.stringify({ id: n, method, params })); });
const evaluate = async expression => (await send('Runtime.evaluate', { expression, returnByValue: true,
  awaitPromise: true })).result.value;
const screenshot = async (path, width, height) => {
  await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: width < 600 });
  await sleep(600);
  const result = await send('Page.captureScreenshot', { format: 'png' });
  writeFileSync(path, Buffer.from(result.data, 'base64'));
};

await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');
await send('Page.navigate', { url });
await sleep(2500);
await evaluate(`(async () => { const images = [...document.images].filter(i => i.getAttribute('src'));
  images.forEach(i => { i.loading = 'eager'; });
  await Promise.all(images.map(i => i.decode().catch(() => {}))); })()`);
const report = await evaluate(`(async () => {
  const audios = [...document.querySelectorAll('audio')];
  const durations = await Promise.all(audios.map(a => new Promise(resolve => {
    if (a.readyState >= 1) return resolve(a.duration);
    a.preload = 'metadata'; a.onloadedmetadata = () => resolve(a.duration); a.onerror = () => resolve(-1); a.load();
    setTimeout(() => resolve(-2), 8000); })));
  const section = document.querySelector('.fx:nth-of-type(1)');
  const buttons = section.querySelectorAll('.strip button');
  buttons[buttons.length - 1].click();
  const switched = section.querySelector('.stage img').getAttribute('src') === buttons[buttons.length - 1].dataset.src;
  return {
    effects: document.querySelectorAll('.fx').length,
    frames: [...document.querySelectorAll('.fx')].map(s => s.querySelectorAll('.strip button').length),
    images: document.images.length,
    broken: [...document.images].filter(i => i.getAttribute('src')).filter(i => !i.complete || !i.naturalWidth)
      .map(i => i.getAttribute('src')),
    sounds: audios.length,
    badAudio: audios.filter((a, i) => !(durations[i] > 0)).map(a => a.getAttribute('src')),
    switched,
    overflow: document.documentElement.scrollWidth > innerWidth,
  }; })()`);
await screenshot(shot, 1400, 1000);
const phoneOverflow = await evaluate('document.documentElement.scrollWidth > innerWidth');
await screenshot(phone, 390, 844);
report.phoneOverflow = phoneOverflow;
report.errors = errors;
console.log(JSON.stringify(report, null, 1));
const ok = !errors.length && !report.broken.length && !report.badAudio.length && report.switched
  && report.frames.every(n => n > 0) && !report.overflow && !report.phoneOverflow;
console.log(ok ? 'viewer OK' : 'viewer FAILED');
finish(ok ? 0 : 1);
