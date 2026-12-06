import {writeFileSync} from 'node:fs';
import {join} from 'node:path';

async function runFall(sync, recordMovie) {
  const el=id=>document.getElementById(id);
  const frame=()=>new Promise(resolve=>requestAnimationFrame(resolve));
  function seek(t) { el('scrub').value=t; el('scrub').dispatchEvent(new Event('input')); }
  const main=el('canvas');
  const stamp=document.createElement('canvas');stamp.width=320;stamp.height=180;
  const pixels=async()=>{await frame();await frame();const c=stamp.getContext('2d',{willReadFrequently:true});c.drawImage(main,0,0,320,180);return c.getImageData(0,0,320,180).data;};
  const diff=(a,b)=>a.reduce((s,n,i)=>s+Math.abs(n-b[i]),0)/a.length;
  document.querySelector('[data-role="dying"]').click(); el('sync').checked=sync; seek(0);
  const startImage=await pixels();
  const output=document.createElement('canvas'); output.width=960; output.height=496;
  const ctx=output.getContext('2d');
  const video=output.captureStream(0);const track=video.getVideoTracks()[0];
  const recorder=new MediaRecorder(video,{mimeType:'video/webm;codecs=vp8',videoBitsPerSecond:3500000});
  const chunks=[];recorder.ondataavailable=e=>chunks.push(e.data);
  const done=new Promise(resolve=>recorder.onstop=()=>{const r=new FileReader();r.onload=()=>resolve(r.result.split(',')[1]);r.readAsDataURL(new Blob(chunks,{type:'video/webm'}));});
  if(recordMovie)recorder.start();
  const st=performance.now();let played=null;const samples=[];
  while(performance.now()-st<2350) {
    await frame();
    const now=performance.now();const f=Number(el('scrub').value);
    samples.push([(now-st)/1000,f]);
    if(recordMovie){
      ctx.fillStyle='#21262b';ctx.fillRect(0,0,960,496);
      const h=432; const scale=Math.min(960/main.width,h/main.height);
      const w=main.width*scale,ht=main.height*scale;
      ctx.drawImage(main,(960-w)/2,37+(h-ht)/2,w,ht);
      ctx.fillStyle='#f0f3f5';ctx.textAlign='center';ctx.font='bold 20px sans-serif';
      ctx.fillText(el('lb').textContent,240,26);ctx.fillText(el('la').textContent,720,26);
      ctx.font='16px sans-serif';ctx.fillText('MM6 Bat   ·   Death at 1×   ·   '+f.toFixed(2)+' s'+(f===1?'   ·   settled':''),480,486);
      track.requestFrame();
    }
    if(played===null && now-st>=180){played=(now-st)/1000;el('play').click();}
  }
  let movie;
  if(recordMovie){recorder.stop();movie=await done;} track.stop();
  if(el('play').textContent!=='Replay' || Number(el('scrub').value)!==1)throw Error('Death failed to hold');
  const held=await pixels();
  seek(.39);const scrubImage=await pixels();seek(1);const restored=await pixels();
  document.querySelector('[data-role="dead"]').click();seek(0);const dead=await pixels();
  document.querySelector('[data-role="dying"]').click();seek(1);el('play').click();await frame();await frame();
  const replayPhase=Number(el('scrub').value);
  if(replayPhase>=.3 || el('play').textContent!=='Pause')throw Error('Replay failed');
  const outcome={played,samples,replayPhase,first_vs_end:diff(startImage,held),mid_vs_end:diff(scrubImage,held),scrub_end_error:diff(restored,held),dead_error:diff(dead,held)};
  if(outcome.first_vs_end<.15 || outcome.mid_vs_end<.15 || outcome.scrub_end_error>.06 || outcome.dead_error>.06)throw Error(JSON.stringify({...outcome,samples:undefined}));
  const at=samples.find(row=>row[1]===1)[0]-played;
  if(Math.abs(at-1)>.11 || samples.some((r,i)=>i && r[1]<samples[i-1][1]) || new Set(samples.map(r=>Math.floor(10*r[1]))).size<11)throw Error('Incomplete 1x fall '+at);
  const fly=document.querySelector('[data-role="standing"]');fly.click();seek(.96);el('play').click();
  await new Promise(resolve=>setTimeout(resolve,200));
  const flyPhase=Number(el('scrub').value); if(flyPhase>=.9 || el('play').textContent!=='Pause')throw Error('Flight loop failed');
  return {outcome:{...outcome,flyPhase,wall_fall_s:at},movie};
}
export async function deathReview({send,evalv,sleep,base,here}) {
  await send('Emulation.setDeviceMetricsOverride',{width:1290,height:670,deviceScaleFactor:1,mobile:false});
  const results=[];
  for(const [name,query,sync,recordMovie] of [['pilot','comparison=death',true,true],['installed','role=dying',false,true],['pilot-unsynced','comparison=death',false,false],['installed-synced','role=dying',true,false]]){
    await send('Page.navigate',{url:base+'?'+query+'&view=three-quarter&t=0&v=death2#mm6_bat'});
    let ready=false;
    for(let i=0;i<120&&!ready;i++){await sleep(150);ready=await evalv("document.body?.dataset.ready==='true'");}
    if(!ready)throw Error('Bat viewer failed to load');
    const reply=await send('Runtime.evaluate',{expression:'('+runFall.toString()+')('+sync+','+recordMovie+')',awaitPromise:true,returnByValue:true});
    const result=reply.result?.result?.value;if(!result?.outcome)throw Error(JSON.stringify(reply.result?.exceptionDetails||reply));
    if(recordMovie)writeFileSync(join(here,'../death_revision',name+'-fall.webm'),Buffer.from(result.movie,'base64'));
    results.push({name,sync,...result.outcome});
    writeFileSync(join(here,'../death_revision/browser.json'),JSON.stringify(results,null,2));
  }
}
