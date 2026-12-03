"""Verify the revision keeps every other channel and the loaded foot and weapon contracts."""
from pathlib import Path
import json
from common import Glb, Model, ROOT, SHARED, np, names
from head_bob_review import GAITS, OUT
import sys
sys.path.insert(0,str(SHARED/'postprocess'))
import stride_audit

initial = Glb(ROOT/'work/before-head-bob.glb')
revised = Glb(ROOT/'work/revised-head-bob.glb')
a, b = Model(initial), Model(revised)
assert initial.bin == revised.bin[:len(initial.bin)]
for k in ('nodes','skins','meshes','images','materials','textures','extensions'):
    assert initial.json[k] == revised.json[k], k
assert a.clips == b.clips
lookup = names(initial)
allowed = {('Scene Root','translation')}
allowed.update((f'Bip01 {side} {bone}','rotation') for side in ('L','R') for bone in ('Thigh','Calf','Foot'))
def channels(model,gait):
    clip = model.glb.json['animations'][model.clips[gait]]
    return {(model.glb.json['nodes'][ch['target']['node']]['name'], ch['target']['path']):clip['samplers'][ch['sampler']]
            for ch in clip['channels']}
verification = {}
for gait in a.clips:
    old,new = channels(a,gait),channels(b,gait)
    changed = {k for k in old.keys()|new.keys() if old.get(k)!=new.get(k)}
    assert changed <= (allowed if gait in GAITS else set()),(gait,changed)
    if gait not in GAITS: continue
    drift = horizontal = ankle_angle = sole = 0.
    bounds=[1.,-1.]
    old_bounds=[1.,-1.]
    foot_ids = [lookup['Bip01 '+s+' Foot'] for s in ('L','R')]
    from scipy.spatial.transform import Rotation
    for t in np.unique(np.r_[np.linspace(0,max(a.clip_times(gait)),481),b.clip_times(gait)]):
        wa,wb = (m.world(m.sample(gait,t)) for m in (a,b))
        pa,pb = (m.skinned_positions(w)[0][0] for m,w in ((a,wa),(b,wb)))
        old_y=pa[:,1].min()
        new_y=pb[:,1].min()
        goal_y=0 if gait=='Walking' else max(old_y,0)
        sole = max(sole,abs(float(goal_y-new_y)))
        bounds=[min(bounds[0],new_y),max(bounds[1],new_y)]
        old_bounds=[min(old_bounds[0],old_y),max(old_bounds[1],old_y)]
        for j in foot_ids:
            delta=wa[j,:3,3]-wb[j,:3,3]
            drift=max(drift,np.linalg.norm(delta))
            horizontal=max(horizontal,np.linalg.norm(delta[[0,2]]))
            ankle_angle=max(ankle_angle,np.degrees(Rotation.from_matrix(wa[j,:3,:3].T@wb[j,:3,:3]).magnitude()))
    s0=stride_audit.measure(a,gait)[0]; s1=stride_audit.measure(b,gait)[0]
    verification[gait]={'ankle_max_mm':1000*drift,'ankle_horizontal_max_mm':1000*horizontal,'ankle_max_deg':ankle_angle,'sole_goal_error_mm':1000*sole,'absolute_sole_mm':(1000*np.array(bounds)).tolist(),'previous_absolute_sole_mm':(1000*np.array(old_bounds)).tolist(),
                        'old_stride':s0,'new_stride':s1}
    print(gait,verification[gait],flush=True)
    assert horizontal < .002 and bounds[0] > -.002 and sole < .0025 and drift < .08 and abs(s0-s1)/s0 < .12
(OUT/'verification.json').write_text(json.dumps(verification,indent=2))

import yaml, floor_audit
rows=yaml.safe_load((ROOT/'integration/mm7_actors.yml').read_text())
for row in rows:
    row['model']=str(ROOT/'work/revised-head-bob.glb')
result=floor_audit.audit('mm7','Swordsman*',2.5,.01,rows)
(OUT/'floor.json').write_text(json.dumps(result,indent=2))
assert len(result)==3 and not any(r['problems'] for r in result), result
