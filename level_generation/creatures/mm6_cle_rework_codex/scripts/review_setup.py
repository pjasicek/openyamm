"""Make a local compare viewer, gait binding and gate intent for this export."""
import importlib.util
import json
from pathlib import Path
import sys
import yaml
import numpy as np
from rig import *
sys.path.insert(0,str(CROOT/'claude_shared/postprocess'))
import stride_audit
src=P/'export/mm6_cle.glb'
model=Model(Glb(src))
actors=yaml.safe_load((P/'work/before_rework/actors.yml').read_text())
measured={c:stride_audit.measure(model,c) for c in ('Walking','Jog')}
print('stride',measured)
for actor in actors['actors']:
    for clip,field in (('Walking','stride_length'),('Jog','run_stride_length')):
        val=measured[clip]
        if val: actor['animation'][field]=round(float(val[0] if isinstance(val,tuple) else val),4)
(P/'export/actors.yml').write_text(yaml.safe_dump(actors,sort_keys=False))

view=CROOT/'audit_mm678_20261111/compare_viewer'
spec=importlib.util.spec_from_file_location('compare',view/'build.py')
compare=importlib.util.module_from_spec(spec);spec.loader.exec_module(compare)
tiers=[]
for i in range(3):
    variants={}
    for key,path in [('before','work/before_rework'),('after','export')]:
        binding=next(iter(compare.bindings((P/path/'actors.yml').read_text()).values()))[i]
        variants[key]={k:binding[k] for k in ('clips','skin','scale','yaw')}
        variants[key]['attachments']=[{'url':f'../../{path}/mm6_cle_staff.glb','node':'Staff'}]
    tiers.append(dict(descriptor=binding['descriptor'],**variants))
dest=P/'review/viewer'
entry=dict(stem='mm6_cle',worlds=['mm6'],name='Cleric of Baa',before='../../work/before_rework/mm6_cle.glb',
           after='../../export/mm6_cle.glb',notes=[],tiers=tiers,streams=['rebuild'])
clips={k:{'duration':v['duration']} for k,v in json.loads((P/'work/roles.json').read_text()).items()}
(dest/'manifest.json').write_text(json.dumps({'models':[entry], 'clips':clips},indent=1))
html=(view/'index.html').read_text().replace('../../mm6_goblin/','../../../mm6_goblin/')
html=html.replace('before the 2026-11-11 fixes (assets_source HEAD). Right: installed now.','backed-up source. Right: staged candidate.')
html=html.replace('After (installed)','Candidate').replace('<option>head close-up</option>','<option>head close-up</option><option>grip close-up</option><option>shoulders</option>')
html=html.replace("case 'side':","case 'grip close-up': { const grips=['before','after'].map(k=>sides[k].gltf.scene.getObjectByName('Staff').getWorldPosition(new THREE.Vector3())); target.copy(grips[0]).lerp(grips[1],.5); dist=.54+grips[0].distanceTo(grips[1])*2.4; dir=new THREE.Vector3(.6,.15,1); break; }\n    case 'shoulders': target.y=box.max.y-size.y*.24; dist=h*.78; dir=new THREE.Vector3(.3,.08,1);break;\n    case 'side':")
html=html.replace("document.body.dataset.ready = 'true';","window.reviewState=()=>({tier:tier().descriptor, before:sides.before.clipName, after:sides.after.clipName, fraction, cam:camera.matrixWorld.toArray(),staff:['before','after'].map(k=>sides[k].gltf.scene.getObjectByName('Staff')?.children.some(o=>o.type==='Group'))});document.body.dataset.ready = 'true';")
# Keep the entire staff and hem inside each half of a narrow review viewport.
html=html.replace('dist = h * 2.2','dist = Math.max(h * 2.45, Math.hypot(size.x,size.z) * 2.25 / Math.max(camera.aspect,.6))')
html=html.replace("target.y = box.max.y - size.y * 0.12; dist = h * 0.55;",
                  "const heads=['before','after'].map(k=>sides[k].gltf.scene.getObjectByName('Head').getWorldPosition(new THREE.Vector3())); target.copy(heads[0]).lerp(heads[1],.5); target.y+=.045; dist=.58+1.9*heads[0].distanceTo(heads[1]);")
(dest/'index.html').write_text(html)
# Hand and hinge axes are encoded in each fitted joint's own coordinate frame.
rest=model.world({});idx={n['name']:i for i,n in enumerate(model.glb.json['nodes'])}
hands={};bones={'B_Pelvis':'Bip01 Pelvis','B_Neck':'neck','B_Head':'Head'}
for s,full in [('L','Left'),('R','Right')]:
    for j in ('UpperArm','Forearm','Hand','Thigh','Calf','Foot','Toe0'):
        bones['B_'+s+'_'+j]='Bip01 '+s+' '+j
    handname='Bip01 '+s+' Hand';mat=rest[idx[handname]]
    org=mat[:3,3]
    if s=='L': normal=rest[idx['Staff'],:3,3]-np.mean([rest[idx['Bip01 L '+f],:3,3] for f in ('Index','Pinky')]+[org],axis=0)
    else:normal=np.array([1.,0,0])
    arm=rest[idx['Bip01 '+s+' UpperArm']];fore=rest[idx['Bip01 '+s+' Forearm']]
    hinge=np.cross(fore[:3,3]-arm[:3,3],org-fore[:3,3])
    before=Model(Glb(BASE))
    bb=before.world(before.sample('Standing',0))
    bn={node['name']:n for n,node in enumerate(before.glb.json['nodes'])}
    u,e,h=[bn[full+n] for n in ('Arm','ForeArm','Hand')]
    original_hinge=np.cross(bb[e,:3,3]-bb[u,:3,3],bb[h,:3,3]-bb[e,:3,3])
    hinge=before.world({})[u,:3,:3]@bb[u,:3,:3].T@original_hinge
    hands[s]=dict(fingers=['Bip01 '+s+' '+f for f in FINGERS],palm_axis=unit(mat[:3,:3].T@normal).tolist(),
                  elbow_hinge_axis=unit(arm[:3,:3].T@hinge).tolist())
config=dict(version=1,bones=bones,hands=hands,clips=dict(rest=['Standing'],run=['Running','Jog'],walk=['Walking'],attack=['Attack']),
            props=[dict(name='staff',file='export/mm6_cle_staff.glb',node='Staff',kind='other',hands=[dict(side='L')],grip_point=[0,0,0],
                        grip_surface={'bounds':[[-.06,-.06,-1.10],[.06,.06,.36]]})],
            cloth=[dict(name='cloak',surface={'component_seeds':[[0,.22,.35]]},
                        samples={'weights':['Bip01 * Calf','Bip01 * Thigh'],'weight_min':.7},containment=False,opening={'axis':[0,0,1]})],
            posture={'*':dict(pelvis_min_m=.55,pelvis_max_m=1.1,trunk_lean_deg=50),
                     'Death':dict(pelvis_min_m=.02,pelvis_max_m=1.1,trunk_lean_deg=180),
                     'Dead':dict(pelvis_min_m=.02,pelvis_max_m=.4,trunk_lean_deg=180)})
(P/'gates.json').write_text(json.dumps(config,indent=2))

