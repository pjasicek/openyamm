"""Stage the existing synchronized viewer against the verified snapshots."""
from common import *
import hashlib
import yaml
import os
d=P/'review/viewer';tiers=[]
source=yaml.safe_load((OLD.parent/'mm7_actors.yml').read_text())
after=yaml.safe_load((P/'integration/mm7_actors.yml').read_text())
scales=effective_scales(after)
for i,(a,b) in enumerate(zip(source,after)):
    def side(row,path):
        return dict(skin=row['skin'],scale=scales[i],yaw=row['yaw_offset'],
                    attachments=[dict(node='Sword',url=os.path.relpath(path,d))],
                    clips=dict(row['clips'],run=row['animation']['run'],sprint=row['animation']['sprint']))
    tiers.append(dict(descriptor=a['descriptor'],before=side(a,AXE),after=side(b,OUT.with_name(AXE.name))))
save(d/'manifest.json',dict(models=[dict(stem='mm7_m190',worlds=['mm7'],name='Dwarven Soldier, Lieutenant and Commander',
     streams=['rebuild'],tiers=tiers,before=os.path.relpath(OLD,d),after=os.path.relpath(OUT,d)+'?v='+hashlib.sha256(OUT.read_bytes()).hexdigest()[:16],notes=[])]))
s=(C/'rework_20261202/compare_viewer/index.html').read_text().replace('../../mm6_goblin/','../../../mm6_goblin/')
s=s.replace('scale / (t.before.scale || 1)','scale / 104.69')
s=s.replace('  const size = box.getSize','  box.min.set(-.56,0,-.4); box.max.set(.56,1.56,.4);\n  const size = box.getSize')
s=s.replace('<option>head close-up</option>','<option>head close-up</option><option>grip</option><option>boots</option><option>skirt</option>')
s=s.replace('  switch (view) {',"""  switch (view) {
    case 'grip': case 'boots': case 'skirt': {
      const bone = view === 'grip' ? 'Sword' : view === 'boots' ? 'B_R_Foot' : 'B_Pelvis';
      target = sides.after.gltf.scene.getObjectByName(bone).getWorldPosition(new THREE.Vector3());
      if (view === 'skirt') target.y -= .13;
      dir = new THREE.Vector3(view === 'grip' ? -.75 : .35,.12,1);
      dist = h * (view === 'grip' ? .61 : .8); break;
    }""")
s=s.replace("  await Promise.all([loadSide('before', current.before, t.before), loadSide('after', current.after, t.after)]);","")
s=s.replace('target.y = box.max.y - size.y * 0.12; dist = h * 0.55','target.y = 1.10 * (tier().after.scale/104.69); dist = h * 0.75')
s=s.replace("case 'side': dir = new THREE.Vector3(1, 0.05, 0); break;",
            "case 'side': dir = new THREE.Vector3(-1, 0.05, 0); target.z=.44; dist=h*3.5; break;")
s=s.replace("case 'three-quarter': dir = new THREE.Vector3(0.7, 0.15, 0.7); break;",
            "case 'three-quarter': dir=new THREE.Vector3(.7,.15,.7); target.y=.81; target.z=.08; dist=h*2.48; break;")
(d/'index.html').write_text(s)
