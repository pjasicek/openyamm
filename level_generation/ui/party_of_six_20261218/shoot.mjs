// Takes the captures (captures/*.jpg, manifest.js) and checks the viewer: every button combination, page errors,
// missing files, and sideways overflow on a phone-sized page. Run: node shoot.mjs
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync, mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const SHOTS = [
    ['desktop43', '6fit', true, '6', '4:3 desktop: six with pets, shrunk to fit'], ['desktop43', '6', true, '6', '4:3 desktop: six with pets at full size, cut off'],
    ['desktop43', '6fit', false, '6', '4:3 desktop: six without pets'], ['desktop43', '5', true, '6', '4:3 desktop: five with pets, as today'],
    ['desktop169', '6fit', true, '6', '16:9 desktop: six with pets'],
    ['phone21', '6fit', false, 'stack', '2:1 phone: six, Cast above Attack'], ['phone21', '6fit', true, 'stack', '2:1 phone: six with pets, everything open', true],
    ['phone21', '6small', false, 'side', '2:1 phone: six at 85 %, side by side'], ['phone21', '6', false, 'side', '2:1 phone: six at full size, side by side'],
    ['phone21', '5', false, 'side', '2:1 phone: five, as today'], ['phone209', '6fit', true, 'stack', '20:9 phone: six with pets, everything open', true],
    ['phone169', '6fit', false, 'stack', '16:9 phone: six, Cast above Attack'], ['phone169', '5', false, 'side', '16:9 phone: five, as today'],
    ['tablet43', '6fit', false, 'stack', '4:3 tablet: six, Cast above Attack'], ['tablet43', '6fit', true, 'stack', '4:3 tablet: six with pets, everything open', true],
    ['tablet43', '5', false, 'side', '4:3 tablet: five, as today'],
    ['inventory', '6', false, '6', 'Inventory: six at full size, five shields'], ['inventory', '6small', false, '6', 'Inventory: six at 95 %, five shields'],
    ['inventory', '6', false, 'plain', 'Inventory: six at full size, no shields'], ['inventory', '6', false, 'old', 'Inventory: six on today\'s frame'],
    ['inventory', '5', false, '6', 'Inventory: five, as today'], ['house', '6', false, '6', 'House: six at full size, five shields'],
];

const profile = mkdtempSync(join(tmpdir(), 'party-of-six-'));
const chrome = spawn('google-chrome', ['--headless=new', '--no-sandbox', '--disable-gpu', '--allow-file-access-from-files',
    `--user-data-dir=${profile}`, '--remote-debugging-port=0', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const finish = (code) => {
    chrome.kill('SIGKILL');
    try { rmSync(profile, { recursive: true, force: true, maxRetries: 5 }); } catch {}
    process.exit(code);
};
for (const signal of ['SIGTERM', 'SIGINT', 'SIGHUP']) process.on(signal, () => finish(3));
process.on('uncaughtException', (error) => { console.error(error); finish(4); });
process.on('unhandledRejection', (error) => { console.error(error); finish(4); });
setTimeout(() => { console.error('time limit reached'); finish(5); }, 240000).unref();

const port = await new Promise((resolve) => {
    let text = '';
    chrome.stderr.on('data', (data) => { text += data; const m = /ws:\/\/127\.0\.0\.1:(\d+)\//.exec(text); if (m) resolve(m[1]); });
});
const target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find((t) => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((resolve) => { ws.onopen = resolve; });
let next = 0, loaded = () => {};
const waiting = new Map(), errors = [];
ws.onmessage = ({ data }) => {
    const m = JSON.parse(data);
    if (m.id) { waiting.get(m.id)(m.result); waiting.delete(m.id); }
    if (m.method === 'Page.loadEventFired') loaded();
    if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
    if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') errors.push(`${m.params.entry.text} ${m.params.entry.url || ''}`);
};
const send = (method, params = {}) => new Promise((resolve) => { waiting.set(++next, resolve); ws.send(JSON.stringify({ id: next, method, params })); });
const run = async (expression) => {
    const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) errors.push(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result?.value;
};
const open = async (page, width, height) => {
    await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false });
    const done = new Promise((resolve) => { loaded = resolve; });
    await send('Page.navigate', { url: `file://${HERE}/${page}` });
    await done;
};
// every image of the mockup, its CSS backgrounds and the fonts
const READY = `(async () => { await document.fonts.ready; const broken = [];
  const urls = new Set([...document.querySelectorAll('#screen img')].map((i) => i.src));
  document.querySelectorAll('#screen *').forEach((e) => { for (const m of getComputedStyle(e).backgroundImage.matchAll(/url\\("(.+?)"\\)/g)) urls.add(m[1]); });
  await Promise.all([...urls].map(async (u) => { const i = new Image(); i.src = u; try { await i.decode(); } catch { broken.push(u); } }));
  await Promise.all([...document.querySelectorAll('#screen img')].map((i) => i.decode().catch(() => broken.push(i.src))));
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))); return broken; })()`;
for (const domain of ['Runtime', 'Log', 'Page']) await send(`${domain}.enable`);

rmSync(join(HERE, 'captures'), { recursive: true, force: true });
mkdirSync(join(HERE, 'captures'), { recursive: true });
const manifest = [];
await open('mockup.html', 1200, 900);
for (const [screen, party, pets, variant, caption, everything = false] of SHOTS)
{
    const touch = ['stack', 'side'].includes(variant);
    const file = [screen, party, pets && 'pets', variant !== '6' && variant, everything && 'everything'].filter(Boolean).join('_') + '.jpg';
    const options = { screen, party, pets, everything, frame: touch ? '6' : variant, buttons: touch ? variant : 'side' };
    const width = await run(`drawMockup(document.getElementById('screen'), ${JSON.stringify(options)}); SCREENS['${screen}'].width`);
    await send('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: false });
    errors.push(...(await run(READY)).map((u) => `${file}: missing ${u}`));
    const shot = await send('Page.captureScreenshot', { format: 'jpeg', quality: 88 });
    writeFileSync(join(HERE, 'captures', file), Buffer.from(shot.data, 'base64'));
    manifest.push({ file, caption, options });
}
// The proposed touch layout: nothing may overlap but the Quick Cast badge on Cast, or leave the screen.
const layouts = await run(`(() => { const out = []; const round = new Set(['options', 'attack', 'cast', 'quick', 'pet', 'up', 'down', 'minimap']);
  const gap = (a, b, ar, br) => { const p = (r) => [r[0] + r[2] / 2, r[1] + r[3] / 2];
    if (ar && br) { const [x, y] = p(a), [u, v] = p(b); return Math.hypot(x - u, y - v) - (a[2] + b[2]) / 2; }
    const dx = Math.max(a[0] - b[0] - b[2], b[0] - a[0] - a[2]), dy = Math.max(a[1] - b[1] - b[3], b[1] - a[1] - a[3]); return Math.max(dx, dy); };
  for (const screen of Object.keys(SCREENS).filter((s) => SCREENS[s].touch)) for (const pets of [false, true]) {
    const r = drawMockup(document.getElementById('screen'), { screen, party: '6fit', pets, buttons: 'stack', everything: true });
    const names = Object.keys(r.rects), bad = [], W = SCREENS[screen].width / 900 * 480;
    names.forEach((a, i) => { const [x, y, w, h] = r.rects[a]; if (x < 0 || y < 0 || x + w > W || y + h > 480.01) bad.push(a + ' off screen');
      names.slice(i + 1).forEach((b) => { const g = gap(r.rects[a], r.rects[b], round.has(a), round.has(b));
        if (g < 0 && !(a === 'cast' && b === 'quick')) bad.push(a + '/' + b + ' ' + g.toFixed(1)); }); });
    out.push([screen, pets, r.percent, bad, r.facts.slice(1)]); } return out; })()`);
for (const [screen, pets, percent, bad, facts] of layouts)
{
    console.log(`${screen}${pets ? ' with pets' : ''}: ${percent} % | ${facts.join(' | ')}${bad.length ? ' | OVERLAP ' + bad.join(', ') : ''}`);
    errors.push(...bad.map((b) => `${screen} pets=${pets}: ${b}`));
}
writeFileSync(join(HERE, 'captures/manifest.js'), `window.CAPTURES = ${JSON.stringify(manifest, null, 1)};\n`);

const DRAWN = `new Promise((r) => { const t = () => document.querySelector('#screen .slot') ? r() : requestAnimationFrame(t); t(); })`;
await open('viewer.html', 1280, 1000);
await run(DRAWN);
const table = await run(`(async () => { const out = []; const press = (row, id) => document.querySelector('#' + row + ' [data-id="' + id + '"]').click();
  const ids = (row) => [...document.querySelectorAll('#' + row + ' button')].map((b) => b.dataset.id);
  for (const s of ids('screens')) { press('screens', s); for (const p of ids('parties')) { press('parties', p);
    for (const b of ids('buttons').length ? ids('buttons') : ['']) { if (b) press('buttons', b); for (const e of ids('extras')) { press('extras', e);
      out.push([s, p, b + ' ' + e, document.querySelectorAll('#screen .slot').length, get('facts').innerText.replaceAll('\\n', ' | ')]); } } } }
  return out; })()`);
for (const [s, p, e, slots, facts] of table)
{
    if (slots !== (p === '5' ? 5 : 6)) errors.push(`${s} ${p} ${e}: ${slots} portraits`);
    if (process.argv.includes('--table')) console.log(s, p, facts);
}
if (table.length < 60) errors.push(`only ${table.length} viewer states were checked`);
const gallery = await run(`Promise.all([...document.querySelectorAll('#gallery img')].map((i) => { i.loading = 'eager'; return i.decode().then(() => 1, () => 0); }))`);
if (gallery.includes(0) || gallery.length !== SHOTS.length) errors.push(`gallery: ${gallery}`);
for (const width of [1280, 390])
{
    await open('viewer.html', width, 1000);
    await run(DRAWN);
    await run(READY);
    const wide = await run('document.documentElement.scrollWidth');
    if (wide > width) errors.push(`viewer at ${width}: page is ${wide} wide`);
    const shot = await send('Page.captureScreenshot', { format: 'png' });
    writeFileSync(join(process.env.VIEW_SHOTS || tmpdir(), `viewer_${width}.png`), Buffer.from(shot.data, 'base64'));
}
console.log(`${SHOTS.length} captures, ${table.length} viewer states, ${errors.length} errors`);
errors.forEach((e) => console.log('  ' + e));
finish(errors.length ? 1 : 0);
