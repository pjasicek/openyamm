"""Build the shared comparison viewer against this project's two pairs of GLBs."""
from pathlib import Path
import json
import yaml
P=Path(__file__).resolve().parents[1]
src=P.parent/'audit_mm678_20261111/compare_viewer'
out=P/'review/viewer'
page=(src/'index.html').read_text().replace('../../mm6_goblin/','../../../mm6_goblin/')
page=page.replace('Left: before the 2026-11-11 fixes (assets_source HEAD). Right: installed now.','Left shows the approved Flying Eye. Right shows the MM9 motion pilot.').replace('After (installed)','Candidate')
page=page.replace('let target = centre.clone(), dist = h * 2.2, dir;', 'let target = new THREE.Vector3(0,0.59,0.07), dist = 2.98, dir;')
page=page.replace("target.y = box.max.y - size.y * 0.12; dist = h * 0.55;",
  "target.copy(sides.before.root.getObjectByName('EyeBall').getWorldPosition(new THREE.Vector3())).lerp(sides.after.root.getObjectByName('EyeBall').getWorldPosition(new THREE.Vector3()),0.5); dist = 1.39;")
page=page.replace("case 'back':", "case 'underside': dir = new THREE.Vector3(0.18,-0.62,1); target.set(0,0.22,0.34); dist = 1.28; break;\n    case 'back':")
page=page.replace('<option>back</option>', '<option>back</option><option>underside</option>')
page=page.replace('if (qt !== null && !playing) { fraction = Number(qt); setFraction(); }','if (qt !== null && !playing) { fraction = Number(qt); setFraction(); frameCamera($(\'view\').value); }')
page=page.replace('g.position.y = box.min.y','g.position.y = 0')
page=page.replace("['dying', 'Death'],", "['dying', 'Death'], ['dead','Dead'],")
# Ring follows the actual bound node and offset. Regular material comparisons leave it hidden.
page=page.replace("side.scene.add(root);", """side.scene.add(root);
  if (new URLSearchParams(location.search).has('socket')) {
    const bone=root.getObjectByName('Head');
    const marker=new THREE.Mesh(new THREE.SphereGeometry(.010,12,8),new THREE.MeshBasicMaterial({color:0xff41dc,depthTest:false}));
    marker.position.fromArray(binding.socket); marker.renderOrder=10; bone.add(marker);
  }""")
page=page.replace("g.position.y = 0", "g.position.y = 0; g.visible = view !== 'underside'")
page=page.replace("  return scene;", """  const bounce = new THREE.DirectionalLight(0xffe6ca, 0.75);
  bounce.position.set(1,-3,2); scene.add(bounce);
  return scene;""")
(out/'index.html').write_text(page)

tiers=[]
for world in ('mm6','xeen'):
    before=yaml.safe_load((P/f'work/before_rework/{world}_actors.yml').read_text())
    after=yaml.safe_load((P/f'integration/{world}_actors.yml').read_text())
    for a,b in zip(before,after):
        def binding(row):
            anim=row['animation']
            return dict(skin=row['skin'],scale=row['scale'],yaw=row['yaw_offset'],attachments=[],
                clips=dict(row['clips'],cast=anim['cast'],run=anim['run']),socket=anim['sockets']['head']['offset'])
        tiers.append(dict(descriptor=a['descriptor'],before=binding(a),after=binding(b)))
model=dict(stem='mm6_bh',worlds=['mm6','xeen'],name='Flying Eye',streams=['rebuild'],
    before='../../work/before_rework/mm6_bh.glb',after='../../export/mm6_bh.glb',tiers=tiers,
    notes=[dict(stream='rebuild',status='A15',text='EVILEYETERROR bite at 0.421 s, cast at 0.411 s. Add ?socket=1 to see the bound release point.')])
(out/'manifest.json').write_text(json.dumps({'models':[model]},indent=2))
