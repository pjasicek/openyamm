import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {join} from 'node:path';

// Sample the same renderer at exact frame times so browser scheduling cannot add a hitch to the review movie.
export async function deathMovie({send,evalv,sleep,base,here}) {
  await send('Emulation.setDeviceMetricsOverride',{width:1290,height:670,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:base+'?comparison=death&role=dying&view=three-quarter&t=0&v=death2#mm6_bat'});
  for(let i=0;i<120 && !await evalv("document.body?.dataset.ready==='true'");i++)await sleep(150);
  if(await evalv("document.querySelector('#lb')?.textContent")!=='Previous pilot')throw Error('Incorrect comparison');
  await evalv("document.querySelector('#scrub').step='any'");
  async function sample(t) {
    const s=document.getElementById('scrub');s.value=t;s.dispatchEvent(new Event('input'));
    await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
    const main=document.getElementById('canvas'),out=document.createElement('canvas');
    out.width=960;out.height=496;const ctx=out.getContext('2d');
    ctx.fillStyle='#21262b';ctx.fillRect(0,0,960,496);
    const scale=Math.min(960/main.width,432/main.height),w=main.width*scale,h=main.height*scale;
    ctx.drawImage(main,(960-w)/2,37+(432-h)/2,w,h);
    ctx.fillStyle='white';ctx.textAlign='center';ctx.font='bold 20px sans-serif';
    ctx.fillText('Previous pilot',240,26);ctx.fillText('Corrected pilot',720,26);
    ctx.font='16px sans-serif';ctx.fillText('MM6 Bat   ·   Death at 1×   ·   '+t.toFixed(2)+' s'+(t===1?'   ·   settled':''),480,486);
    return out.toDataURL('image/png').split(',')[1];
  }
  const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate','60','-i','-','-c:v','libx264','-threads','2','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',join(here,'../death_revision/death-comparison.mp4')],{stdio:['pipe','ignore','inherit']});
  const exit=once(ff,'close');
  for(let i=0;i<=60;i++){
    const r=await send('Runtime.evaluate',{expression:'('+sample.toString()+')('+i+'/60)',awaitPromise:true,returnByValue:true});
    const bytes=Buffer.from(r.result.result.value,'base64');
    for(let n=0;n<(i===0?13:i===60?66:1);n++)if(!ff.stdin.write(bytes))await once(ff.stdin,'drain');
  }
  ff.stdin.end();if((await exit)[0]!==0)throw Error('Movie encoding failed');
}
