"""Reference GLB trajectories in the sculpt's frame, scaled by the measured leg."""
from pathlib import Path
import numpy as np,sys
from functools import lru_cache
from scipy.interpolate import CubicSpline
P=Path(__file__).resolve().parents[1]
work=P/'work'
out=P/'review/s3'
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
C=np.array([[1.,0,0],[0,0,1],[0,-1,0]])
def source(who):
    return P.parents[2]/'assets_source/worlds'/('mm7/models/mm7_m426.glb' if who=='old' else f'mm9/models/mm9_{who}.glb')
@lru_cache(None)
def actor(who):return Model(Glb(source(who)))
@lru_cache(None)
def motion(who,clip):
    m=actor(who)
    names={n.get('name','').replace('Bip01 ',''):j for j,n in enumerate(m.glb.json['nodes'])}
    duration=m.clip_times(clip)[-1]
    t=np.linspace(0,duration,round(duration*30)+1)
    w=np.array([m.world(m.sample(clip,s)) for s in t])
    mirror=who=='lichking'
    xyz=w[:,:,:3,3]@C*([-1,1,1] if mirror else [1,1,1])
    d={}
    for s,k in zip('LR','RL' if mirror else 'LR'):
        for part in ('Thigh','Calf','Foot','UpperArm','Forearm','Hand'):
            n=k+' '+part
            if mirror and n=='L Hand':n='L Finger0'
            d[s+part]=xyz[:,names[n]]
    for n in ('Head','Neck','Spine2'):d[n]=xyz[:,names[n]]
    d['Pelvis']=(d['LThigh']+d['RThigh'])/2
    scale=852/sum(np.linalg.norm(d['L'+a][0]-d['L'+b][0]) for a,b in [('Thigh','Calf'),('Calf','Foot')])
    d={k:v*scale for k,v in d.items()}
    for n,part in [('yaw','UpperArm'),('roll','Thigh')]:
        v=d['L'+part]-d['R'+part]
        d[n]=np.degrees(np.unwrap(np.arctan2(v[:,1],v[:,0])))
    return duration,scale,{k:CubicSpline(t,v) for k,v in d.items()}
def sample(who,clip,t):
    length,_,curves=motion(who,clip)
    return {k:f(t*length) for k,f in curves.items()}
sources={'Standing':('lichking','Standing'),'Walking':('ebora','Walking'),'Jog':('ebora','Running'),
         'Attack':('lichking','AttackMelee'),'Cast':('lichking','ResurrectSpell'),'Hit':('lichking','Hit2'),
         'Death':('ebora','Death'),'Dead':('ebora','Death'),'Fidget':('tryggva','Fidget'),
         'Evil':('evilsorcerer','Walking'),'King':('lichking','Walking'),'Fall':('evilsorcerer','Death2'),
         'Coil':('lichking','AttackRanged'),'Gather':('evilsorcerer','AttackRanged'),'Stance':('ebora','Standing')}
if __name__=='__main__':
    for name in sys.argv[1:] or sources:
        args=sources[name]
        d=sample(*args,np.linspace(0,1,11))
        print(name,motion(*args)[:2])
        for i in range(11):
            print(i,round(d['yaw'][i]),' '.join('/'.join(map(str,np.round(d[k][i]/10).astype(int))) for k in ('Pelvis','Spine2','LHand','RHand','LFoot','RFoot')))
