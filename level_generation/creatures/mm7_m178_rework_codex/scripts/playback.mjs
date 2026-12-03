import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

// Record the actual comparison stage and sample its clip clock while it plays.
async function record(clip, speed, duration, view) {
  const el = id => document.getElementById(id);
  const select = (id, value) => {
    el(id).value = value;
    el(id).dispatchEvent(new Event('change'));
  };
  select('clip', clip);
  select('view', view);
  select('speed', String(speed));
  el('scrub').value = 0;
  el('scrub').dispatchEvent(new Event('input'));
  await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
  const stream = document.querySelector('#stage canvas').captureStream(30);
  const recorder = new MediaRecorder(stream, {mimeType:'video/webm;codecs=vp8'});
  const chunks = [];
  recorder.ondataavailable = event => chunks.push(event.data);
  const video = new Promise(resolve => {
    recorder.onstop = () => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result.split(',')[1]);
      reader.readAsDataURL(new Blob(chunks, {type:'video/webm'}));
    };
  });
  const samples = [];
  recorder.start();
  el('play').click();
  const start = performance.now();
  await new Promise(resolve => {
    function frame() {
      const seconds = (performance.now() - start) / 1000;
      samples.push([seconds, Number(el('scrub').value)]);
      if (seconds * speed < Math.max(2.2,duration * 1.15)) requestAnimationFrame(frame);
      else resolve();
    }
    requestAnimationFrame(frame);
  });
  el('play').click();
  recorder.stop();
  const data = await video;
  stream.getTracks().forEach(t => t.stop());
  return {samples,data};
}

export async function playback({ send, evalv, sleep, base, here }) {
  const dir = join(here, '../playback');
  mkdirSync(dir, {recursive:true});
  await send('Emulation.setDeviceMetricsOverride', {width:1120,height:560,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate', {url:base+'?view=three-quarter&t=0#mm7_m178'});
  let ready = false;
  for (let i=0; i<180 && !ready; ++i) {
    await sleep(350);
    ready = await evalv("document.body?.dataset.ready==='true'");
  }
  if (!ready) throw Error('Playback viewer did not load');
  const durations = {'Attack': 2.1666667461395264, 'Dead': 1.0, 'Death': 3.6666667461395264, 'Fidget': 5.400000095367432, 'Hit': 0.8666666746139526, 'Running': 0.8666666746139526, 'Standing': 3.0, 'Walking': 1.4333332777023315, 'Walk2': 1.0, 'Jog': 0.6800000071525574};
  const clips=Object.keys(durations);
  const report = [];
  const runs=clips.map(clip=>[clip,1,'three-quarter']);
  for(const view of ['front','side','back'])for(const [clip,speed] of [['Attack',1],['Walk2',.86],['Jog',.85],['Jog',1.28]])runs.push([clip,speed,view]);
  {
    for (const [clip,speed,view] of runs) {
      const expr = '('+record.toString()+')('+JSON.stringify(clip)+','+speed+','+durations[clip]+','+JSON.stringify(view)+')';
      const reply = await send('Runtime.evaluate', {expression:expr,awaitPromise:true,returnByValue:true});
      const result = reply.result?.result?.value;
      if (!result?.data) throw Error(JSON.stringify(reply.result?.exceptionDetails || reply.error));
      if (new Set(result.samples.map(s=>s[1])).size < 4) throw Error('Playback stalled '+clip);
      writeFileSync(join(dir,clip+'-'+speed+(view==='three-quarter'?'':'-'+view)+'.webm'),Buffer.from(result.data,'base64'));
      report.push({clip,speed,view,duration:durations[clip],samples:result.samples});
      console.log(clip,speed,result.samples.length);
    }
  }
  writeFileSync(join(dir,'playback.json'),JSON.stringify(report,null,2)+'\n');
}
