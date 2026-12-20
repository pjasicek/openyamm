"""Sample the MM9 world-space performances and the named library comparisons."""
import sys,json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parents[1]
work=P/'work'
out=P/'review'
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
I=np.eye(3)
C=I[[0,2,1]]*[1,1,-1]
def model(n):
    if n=='lib':path=P.parent/'mm9_peasantf8_claude/source/mm9_lib/pfemale.glb'
    elif n=='old':path=work/'before_install/mm7_m342.glb'
    elif n=='new':path=work/'candidate.glb'
    else:path=P.parents[2]/('assets_source/worlds/mm9/models/mm9_'+n+'.glb')
    return Model(Glb(path))
roles=dict(Standing=75,Walk2=30,Walking=30,Jog=21,Hit=22,Death=54,Dead=30,Fidget=84)
casts=dict(Standing=['peasantf1 Standing','peasanthof1 Standing'],Walking=['peasantf1 Walking','peasanthof1 Walking'],
           Jog=['peasanthof1 Running','ebora Running'],Hit=['peasanthof1 Hit','lib Wince2'],
           Death=['peasanthof1 Death','lib Die1'], Fidget=['peasanthof1 Fidget','lib Fidget3'])
sides=['L ','R ']
digits=['Thumb','Index','Middle','Ring','Pinky']
spine=['Pelvis','Spine1','Spine2','Spine3','Neck','Head']
core=spine+[s+k for s in sides for k in ('Thigh','Calf','Foot','Toe0','Clavicle','UpperArm','Forearm','Hand')]
def label(n):return n.removeprefix('Bip01 ').removeprefix('FHP ')

def fetch(n,c,phase,mirror=False):
    o=model(n)
    names=[label(a.get('name','')) for a in o.glb.json['nodes']]
    t=o.clip_times(c)[-1]
    def lookup(k):
        if k not in names and k.endswith('Thigh'):k='Pelvis'
        if k=='Spine3' and k not in names:k='Spine2'
        assert k in names,k
        return names.index(k)
    sel=[lookup(k) for k in core]
    rest=o.world({})[sel]
    data=np.array([o.world(o.sample(c,u*t))[sel] for u in phase])
    p=data[:,:,:3,3]@C.T*1000
    rot=Rotation.from_matrix((C@data[:,:,:3,:3]).reshape(-1,3,3)).as_matrix().reshape(len(p),-1,3,3)
    r=rot@Rotation.from_matrix(C@rest[:,:3,:3]).as_matrix().transpose(0,2,1)
    if mirror:
        order=[core.index(('R' if k[0]=='L' else 'L')+k[1:] if k[1]==' ' else k) for k in core]
        mirror=np.diag([-1,1,1])
        p=p[:,order]@mirror
        r=mirror@r[:,order]@mirror
    return dict(zip(core,p.swapaxes(0,1))),dict(zip(core,r.swapaxes(0,1))),t
def sample():
    for role,choices in casts.items():
        for i,cast in enumerate(choices):
            name,clip=cast.split()
            p,r,t=fetch(name,clip,np.linspace(0,1,121),False)
            print(role,i,cast,round(t,3),flush=True)
            np.savez(work/f'{role}{i}.npz',t=t,**p,**{'r'+k:a for k,a in r.items()})
if __name__=='__main__':sample()
