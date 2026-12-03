import yaml
from common import C, OLD, P, save
page=(C/'audit_mm678_20261111/compare_viewer/index.html').read_text().replace('../../mm6_goblin/','../../../mm6_goblin/')
page=page.replace('Left: before the 2026-11-11 fixes (assets_source HEAD). Right: installed now.','Installed MM7 shark on the left. Fitted MM9 motion on the right.').replace('After (installed)','Pilot')
page=page.replace('let target = centre.clone(), dist = h * 2.2, dir;',
                  'let target = new THREE.Vector3(0,0.38,0.20), dist = Math.max(3.6, 5.25 / camera.aspect), dir;')
page=page.replace('target.y = box.max.y - size.y * 0.12; dist = h * 0.55;',
    "target.copy(sides.before.root.getObjectByName('Jaw').getWorldPosition(new THREE.Vector3())).lerp(sides.after.root.getObjectByName('Jaw').getWorldPosition(new THREE.Vector3()),0.5); dist = Math.max(1.7,1.98/camera.aspect);")
page=page.replace("case 'head close-up':", "case 'gills': dir = new THREE.Vector3(1,.08,.08); target.set(0,.32,.55); dist=Math.max(1.6,1.55/camera.aspect); break;\n    case 'head close-up':")
page=page.replace('<option>back</option>', '<option>back</option><option>gills</option>')
page=page.replace('g.position.y = box.min.y','g.position.y = 0')
page=page.replace('Same camera, same tier.', 'Same camera, same tier. <a href="../shoals.mp4">Shoals at 1×</a> · <a href="../native-and-model.jpg">Native profiles</a>')
(P/'review/viewer/index.html').write_text(page)
tiers=[]
labels=('394 Giant Shark','395 Piranha Shark','396 Dragon Shark')
for row,label in zip(yaml.safe_load((OLD.parent/'mm7_actors.yml').read_text()),labels,strict=True):
    b=dict(skin=row['skin'],scale=row['scale'],yaw=row['yaw_offset'],attachments=[],
           clips={**row['clips'],'run':row['animation']['run']})
    tiers.append(dict(descriptor=f"{label} · {row['descriptor']}",before=b,after=b))
save(P/'review/viewer/manifest.json',dict(models=[dict(stem='mm7_m394',name='Sea Monster',worlds=['mm7'],
    streams=['rebuild'],tiers=tiers,before='../../work/before_rework/mm7_m394.glb',after='../../export/mm7_m394.glb',
    notes=[dict(stream='rebuild',status='A18 pilot',text='The bite lands at 0.593 s. Walking is one swim cycle per 251.7 world units.')])]))
