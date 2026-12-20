"""Verify the approved additive look sweeps and the level of both shoulder rims."""
import aim as a
import json,numpy as np

p=a.P
w=p/'work'
asset=a.Model(a.Glb(p/'export/mm7_m332.glb'))
prior=np.load(w/'Look_skin.npy',mmap_mode='r')
contacts=json.loads((w/'Look_contacts.json').read_text())
assert len(prior)==len(contacts)==5900 and not any(r['pairs'] for r in contacts)
assert [asset.glb.json['nodes'][i]['name'] for i in asset.joints]==list(map(a.full,a.keys))
error=shoulder=offset=0
for role in ('Standing','Walking'):
    for i in range(a.roles[role]*2+1):
        world=asset.world(asset.sample(role,i/60))
        bones=world[asset.joints]
        x=bones[:,:3,3]@a.C.T*1000
        r=a.C@bones[:,:3,:3]@a.trans(a.axes)
        q=a.turns(x,r)
        error=max(error,float(np.linalg.norm(prior[offset:offset+len(q)]-q,axis=2).max()))
        offset+=len(q)
        if role=='Standing':
            z=[x[a.keys.index(s+'UpperArm'),2] for s in a.sides]
            shoulder=max(shoulder,float(abs(z[0]-z[1])))
assert error<.001 and offset==len(prior) and shoulder<10
report=dict(checked=offset,angles=a.angles,max_delta_mm=error,joint_difference_mm=shoulder,rim_difference_mm=[])
v=np.load(w/'Standing_reimport.npy')
for level in range(4):
    t=np.load(w/f's4/level{level}.npy') if level else a.T
    z=[v[:,np.intersect1d(t,rows[:3]),2].max(1) for _,_,rows in a.armspec]
    report['rim_difference_mm'].append(float(abs(z[0]-z[1]).max()))
assert max(report['rim_difference_mm'])<10
print(report)
(p/'review/s4/poses.json').write_text(json.dumps(report,indent=2))
