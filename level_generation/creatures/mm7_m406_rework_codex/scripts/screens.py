"""Adapt the audit compare viewer capture harness for a single pilot, including the sword and native impact."""
from common import *
src=(ROOT.parent/'audit_mm678_20261111/compare_viewer/sweep.mjs').read_text()
start=src.index('const manifest'); end=src.index('const chrome')
src=src[:start]+"""const base = 'http://127.0.0.1:18406/review/viewer/';
const port = 17406;
"""+src[end:]
src=src[:src.index('for (const m of manifest.models)')]+"""
const choose = async(id,value,event='change') => evalv(`(() => {const e=document.getElementById('${id}');e.value=${JSON.stringify(value)};e.dispatchEvent(new Event('${event}'));})()`);
async function ready() {
  for(let i=0;i<240;i++){await sleep(250);if(await evalv("document.body?.dataset.ready==='true'"))return;}
  throw Error('viewer load timeout');
}
await send('Page.navigate',{url:base+'?t=0&role=standing#mm7_m406'});
await ready();
for (const tier of [0,1,2]){
  if(tier){await choose('modelRevision',String(tier));await ready();}
  for(const [clip,frac,view,tag] of [
    ['Standing',.2,'three-quarter','standing'],['Walking',.33,'three-quarter','walk'],['Attack',.61,'three-quarter','attack'],
    ['Hit',.47,'front','hit'],['Standing',.2,'head close-up','face'],['Standing',.2,'grip close-up','grip'],
    ...(tier===0?[['Dead',.45,'corpse overhead','corpse'],['Sprint',.27,'side','sprint'],['Fidget',.48,'front','fidget'],['Standing',.2,'off-hand close-up','offhand'],['Walking',.33,'feet','feet'],['Attack',.61,'back','attack_back'],['Attack',.61,'front','attack_front'],['Attack',.61,'side','attack_side']]:[])]){
    await choose('clip',clip); await choose('scrub',frac,'input');await choose('view',view); await sleep(220);
    const r=JSON.parse(await evalv("JSON.stringify(document.getElementById('stage').getBoundingClientRect())"));
    const shot=await send('Page.captureScreenshot',{format:'png',clip:{x:r.x,y:r.y,width:r.width,height:r.height,scale:1}});
    writeFileSync(join(here,'../review/shots',`${'abc'[tier]}_${tag}.png`),Buffer.from(shot.result.data,'base64'));
    console.log(tier,tag);
  }
}
await send('Browser.close'); process.exit(0);
"""
(ROOT/'scripts/captures.mjs').write_text(src)
