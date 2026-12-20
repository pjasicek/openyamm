"""Run pmn2's 61-sample comparison with the FHP names and all eight binding roles."""
from capture import *
import json
# Original timing and measurement, using the house GLB sampler to handle FHP's packed channels.
def motion(m,clip,prefix,repeat=False,mirror=False):
    names=[q.get('name') for q in m.glb.json['nodes']]
    ids=[names.index(prefix+k) for k in ['Pelvis','Spine2','L UpperArm','R UpperArm','L Hand','R Hand']]
    end=m.clip_times(clip)[-1]
    times=np.linspace(0,end,61)
    q=np.array([m.world(m.sample(clip,t))[ids,:3,3] for t in (np.full(61,end) if repeat else times)])
    if mirror:q=q[:,[0,1,3,2,5,4]]*[-1,1,1]
    sh=q[:,2]-q[:,3]
    twist=np.degrees(np.ptp(np.unwrap(np.arctan2(sh[:,2],sh[:,0]))))
    speed=np.linalg.norm(np.diff(q[:,4:],axis=0),axis=2).max(0)/times[1]
    return np.r_[1 if repeat else end,np.ptp(q[:,:2],axis=0).ravel()*100,twist,speed]

if __name__=='__main__':
    dest=P/'review/s2'
    models=[Model(Glb(work/'before_install/mm7_m372.glb')),Model(Glb(P/'export/mm7_m372_astra.glb'))]
    rows={};table=['# Motion strength','','Pelvis and chest ranges in cm, in glTF X / Y / Z order. Twist is the horizontal shoulder range over 61 samples. Speeds are peak wrist speeds in m/s.','',
        '| Clip | Source | s | Pelvis | Chest | Twist ° | Left | Right |','|---|---|---:|---|---|---:|---:|---:|']
    for k in roles:
        who,clip=library[{'Walking':'Walk2','Dead':'Death'}.get(k,k)]
        donor=motion(source(who),clip,'FHP ' if who in ('installed','peasantf1') else 'Bip01 ',k=='Dead',k=='Fidget')
        data=[donor]+[motion(m,k,'FHP ') for m in models]
        rows[k]=[r.tolist() for r in data]
        # Compare ranges to the displayed millimetre and speeds to 0.01 m/s.
        donor,installed,own=data
        assert np.all(own[1:8].round(1)>=installed[1:8].round(1)),k
        assert np.all(own[8:].round(2)>=installed[8:].round(2)),k
        assert np.all(own[4:8]+.01>=.85*donor[4:8]),k
        for label,r in zip([who+' '+clip,'installed','Astra'],data):
            fields=[' / '.join(f'{v:.1f}' for v in group) for group in [r[1:4],r[4:7]]]
            table.append(f'| {k} | {label} | {r[0]:.3f} | {fields[0]} | {fields[1]} | {r[7]:.1f} | {r[8]:.2f} | {r[9]:.2f} |')
        print(k,np.round(np.stack(data)[:,4:],2).tolist(),flush=True)
    (dest/'motion.md').write_text('\n'.join(table)+'\n')
    (work/'motion_strength.json').write_text(json.dumps(rows,indent=2))
