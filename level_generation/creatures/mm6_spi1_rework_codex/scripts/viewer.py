from common import P, save
import yaml,json
rows=yaml.safe_load((P/'work/before_rework/actors.yml').read_text())
tiers=json.loads((P/'review/tiers.json').read_text())
viewer=P/'review/viewer'
page=(P.parent/'audit_mm678_20261111/compare_viewer/index.html').read_text().replace('../../mm6_goblin/','../../../mm6_goblin/')
page=page.replace('MM6–MM8 before / after','MM6 Spider · Abandoned Temple').replace('After (installed)','Private candidate').replace('Left: before the 2026-11-11 fixes (assets_source HEAD). Right: installed now.','Approved MM6 body and LoMM SPIDER bite and SPIDER2 gait. The bound impact is 0.442 s.')
page=page.replace('<title>','<link rel="icon" href="data:,"><title>').replace('scale / (t.before.scale || 1)','scale / 130').replace('g.position.y = box.min.y','g.position.y = 0')
page=page.replace('let target = centre.clone(), dist = h * 2.2, dir;', 'let target = new THREE.Vector3(0,0.28,0), dist = Math.max(4.65, 3.15 / camera.aspect), dir;')
page=page.replace('target.y = box.max.y - size.y * 0.12; dist = h * 0.55;',"""target.copy(sides.after.root.getObjectByName('Fang_L').getWorldPosition(new THREE.Vector3())).lerp(sides.after.root.getObjectByName('Fang_R').getWorldPosition(new THREE.Vector3()),0.5);dist=.52*tier().after.scale/130;""")
page=page.replace("['dying', 'Death'],","['dying', 'Death'], ['dead','Dead'], ['sprint','Sprint'],").replace("fraction = Number(qt); setFraction();","fraction = Number(qt); setFraction(); frameCamera($('view').value);")
page=page.replace('<input id="search"', '<p><a style="color:#aacee6" href="../game/comparison.mp4">Temple wander and chase</a> · <a style="color:#aacee6" href="../donors.jpg">Donor comparison</a> · <a style="color:#aacee6" href="../game/after/game-switches.jpg">Game LODs and shadows</a> · <a style="color:#aacee6" href="../metrics.json">Tier metrics</a></p><input id="search"')
(viewer/'index.html').write_text(page)
entries=[]
for t,r in zip(tiers,rows):
    b=dict(skin=r['skin'],scale=t['model_scale'],yaw=r['yaw_offset'],attachments=[],clips={**r['clips'],**{k:r['animation'][k] for k in ('cast','run','sprint')}})
    entries.append(dict(descriptor=t['name']+' · '+t['descriptor'],before=b,after=b))
save(viewer/'manifest.json',dict(models=[dict(stem='mm6_spi1',name='Spider',worlds=['mm6'],streams=['rebuild'],before='../../work/before_rework/mm6_spi1.glb',after='../../export/mm6_spi1.glb',tiers=entries,notes=[dict(stream='rebuild',status='Private pilot',text='LoMM Hattack1 fitted onto both MM6 fangs. SPIDER2 drives the swing and knees at the three bound strides. Fidget now completes in the native slot.')])]))
