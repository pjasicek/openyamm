from common import *
import json,yaml,hashlib
rows=yaml.safe_load((P/'work/before_rework/actors_entries.yml').read_text())
v=P/'review/viewer';v.mkdir(exist_ok=True)
html=(P.parent/'rework_20261202/compare_viewer/index.html').read_text().replace('../../mm6_goblin/','../../../mm6_goblin/')
html=html.replace("  await Promise.all([loadSide('before', current.before, t.before), loadSide('after', current.after, t.after)]);","")
html=html.replace('staged donor-rig pilot','staged Human2 model').replace("  switch (view) {", """  if (['belt and hands','neck and chest','boots'].includes(view)) {
    target.y = box.min.y + size.y * ({'neck and chest':.79,'belt and hands':.53,'boots':.15}[view]);
    dir = new THREE.Vector3(.5,.03,1); dist = h * (view==='neck and chest' ? .66 : view==='belt and hands' ? 1.66 : 1.12);
  } else switch (view) {""").replace('<option>head close-up</option>','<option>head close-up</option><option>neck and chest</option><option>belt and hands</option><option>boots</option>')
html=html.replace('select(start);', """select(start);""")
html=html.replace('s.root.scale.setScalar(scale / (t.before.scale || 1));','s.root.scale.setScalar(scale / (t.before.scale || 1));\n    s.root.position.y = b.floorOffset || 0;')
html=html.replace('camera.near = h / 500;', "if (view==='side' && ['dying','dead'].includes(role)) dist = Math.max(dist, 1.14*size.z/(2*Math.tan(camera.fov*Math.PI/360)*camera.aspect));\n  if (new URLSearchParams(location.search).has('fullbody')) dist *= 1.13;\n  camera.near = h / 500;")
(v/'index.html').write_text(html)
pref='/'+P.relative_to(ROOT).as_posix()+'/'
tiers=[]
for r in rows:
    b=dict(skin=r['skin'],scale=r['scale'],yaw=r['yaw_offset'],attachments=[],clips=dict(r['clips'],cast='Standing',run='Jog'))
    tiers.append(dict(descriptor=r['descriptor'],before=b,after=b))
model=dict(stem='mm7_m362',worlds=['mm7'],name='Peasant Human2 Male',streams=['rebuild'],tiers=tiers,before=pref+'work/before_rework/mm7_m362.glb',after=pref+'export/mm7_m362.glb?v='+hashlib.sha256(OUT.read_bytes()).hexdigest()[:16],notes=[dict(stream='rebuild',status='Private candidate',text='Both attack bindings play Walking. The rapier stays in its sheath.')])
donor=dict(model,stem='donor',name='MM9 PeasantMale to MM7 Human2',before=pref+'work/01_pmale.glb',
           tiers=[dict(t,before=dict(t['before'],skin='',floorOffset=.824115,clips=dict(standing='stand1',walking='walk3',run='run',hit='wince1',fidget='fidget2',dying='die1',attack_melee='walk3',attack_ranged='walk3',cast='stand1'))) for t in tiers[:1]])
(v/'manifest.json').write_text(json.dumps(dict(models=[model,donor]),indent=1))
