"""Cross-check the retimed world motion against source keys sampled at the same rate."""
from motion import *
m=np.load(W/'sampled.npz')
def travel(r):
    d=r[1:]@r[:-1].transpose(0,1,3,2)
    a=Rotation.from_matrix(d.reshape(-1,3,3)).as_rotvec().reshape(-1,r.shape[1],3)
    return [round(float(np.degrees(np.linalg.norm(x,axis=2).max())),3) for x in (a,np.diff(a,axis=0))]
groups={'head':['B_Head'],'arms':['LeftArm','LeftForeArm','RightArm','RightForeArm'],
        'hands':['LeftHand','RightHand'],'feet':['LeftFoot','RightFoot']}
measure={}
for role,(clip,n) in roles.items():
    seconds=float(donor.clip_times(clip)[-1])
    times=np.linspace(0,seconds,round(60*seconds)+1) if role!='Dead' else [seconds]*3
    d=np.stack([source(clip,t) for t in times])
    r=m[role+'R']
    x=m[role+'X']
    line=dict(source=clip,seconds=seconds,source_head_excursion_mm=float(np.ptp(d[:,42,2,3])),
              fitted_head_excursion_mm=float(np.ptp(x[:,J['B_Head'],2])))
    for label,group in groups.items():
        line[label]=dict(donor=travel(d[:,[src[k] for k in group],:3,:3]),
                         fitted=travel(r[:,[J[k] for k in group]]))
    print(role,' '.join(f"{key} {line[key]['donor']} to {line[key]['fitted']}" for key in groups))
    measure[role]=line
    assert np.isfinite(r).all() and len(r)==n*2+1
if 'test' not in sys.argv:(W2/'timing.json').write_text(json.dumps(measure,indent=2))
