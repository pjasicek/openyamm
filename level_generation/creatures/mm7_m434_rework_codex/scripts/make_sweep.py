"""Adapt the repository sweep to freeze both sides at the same role, camera and clip fraction."""
from pathlib import Path
p=Path(__file__).resolve().parents[1]
src=(p.parent/'audit_mm678_20261111/compare_viewer/sweep.mjs').read_text()
src=src.replace("const here = dirname(fileURLToPath(import.meta.url));", "const here = join(dirname(fileURLToPath(import.meta.url)), '../review/viewer');")
src=src.replace('audit_mm678_20261111/compare_viewer/','mm7_m434_rework_codex/review/viewer/')
src=src[:src.index('for (const m of manifest.models)')] + r"""
if (only.includes('--playback')) {
  const { playback } = await import('./playback.mjs');
  await playback({send,evalv,sleep,base,here});
} else for (const m of manifest.models) {
  for (const [tier, row] of m.tiers.entries()) {
    await send('Page.navigate', {url:base+'?tier='+tier+'&view=three-quarter&role=standing&t=0.1#'+m.stem});
    let ok=false;
    for (let i=0;i<180 && !ok;i++) {
      await sleep(350);
      ok=await evalv("document.body?.dataset.ready==='true' && document.querySelector('#title')?.textContent.includes('"+m.stem+"') && document.querySelector('#modelRevision').value==='"+tier+"'");
    }
    if (!ok) throw Error(m.stem+' '+tier+' did not load');
    const poses=[['standing',.10,'three-quarter'],['walking',.34,'side'],['attack_melee',.833333333/1.125,'three-quarter'],
      ['hit',.50,'three-quarter'],['attack_melee',.833333333/1.125,'head close-up']];
    if (!tier && m.stem==='mm7_m434') poses.push(['standing',.68,'underside'],['hit',.5,'front'],
      ['dying',.25,'side'],['dying',.70,'three-quarter'],['dying',.999,'three-quarter']);
    for (const [role,time,view] of poses) {
      await evalv(`(() => {
        document.querySelector('[data-role="${role}"]').click();
        const t=document.querySelector('#scrub');t.value=${time};t.dispatchEvent(new Event('input'));
        const v=document.querySelector('#view');v.value=${JSON.stringify(view)};v.dispatchEvent(new Event('change'));
      })()`);
      await sleep(350);
      const r=JSON.parse(await evalv("JSON.stringify(document.querySelector('#stage').getBoundingClientRect())"));
      const shot=await send('Page.captureScreenshot',{format:'png',clip:{x:r.x,y:r.y,width:r.width,height:r.height,scale:1}});
      if (!shot.result?.data) throw Error(JSON.stringify(shot));
      writeFileSync(join(here,'../shots',row.before.skin+'_'+role+'_'+view.replaceAll(' ','-')+'_'+time.toFixed(3)+'.png'),Buffer.from(shot.result.data,'base64'));
    }
    console.log(row.before.skin, poses.length);
  }
}
await send('Browser.close').catch(()=>{});
"""
# Closing the browser also closes the DevTools transport.
src=src.replace("await send('Browser.close').catch(()=>{});","ws.send(JSON.stringify({id:++id,method:'Browser.close'})); await sleep(300); ws.close(); process.exit(0);")
(p/'scripts/shots.mjs').write_text(src)

