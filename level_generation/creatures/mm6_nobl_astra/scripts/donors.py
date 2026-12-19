from inputs import *
from functools import lru_cache
from scipy.spatial.transform import Rotation
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
C=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
@lru_cache(None)
def source(who):
    return Model(Glb(models/'mm6_nobl.glb' if who=='old' else models.parents[1]/f'mm9/models/mm9_{who}.glb'))
def data(who):
    m=source(who)
    names=[a.get('name','').split(':')[-1].removeprefix('Bip01 ') for a in m.glb.json['nodes']]
    return m,names
def poses(who,clip,t):
    m,names=data(who)
    A=np.array([m.world(m.sample(clip,v)) for v in t]) if clip else m.world({})
    return A[...,:3,3]@C.T*1000,C@A[...,:3,:3]
if __name__=='__main__':
    for who in sys.argv[1:]:
        m,names=data(who)
        print(who,{k:round(m.clip_times(k)[-1],3) for k in m.clips if k in ['Standing','Attack','AttackMelee','Walking','Running','Fidget2','Taunt','Death','Hit','Hit2','Death2']})
        print([a.get('name') for a in m.glb.json['nodes']][:12])
        X,A=poses(who,None,None)
        for i in m.order:
            n=names[i]
            if (n not in data('nobleman')[1] and 'LOD' not in n and who!='old'):
                print(n,names[m.parent[i]] if m.parent[i]>=0 else '-',*X[i].round().astype(int))
        if who=='old':print(names[:60])
        if who not in ('nobleman','highwayman'):continue
        t=np.arange(0,.841,.04)
        x,r=poses(who,'AttackMelee',t)
        d={k:x[:,i] for i,k in enumerate(names)}
        yaw=d['L UpperArm']-d['R UpperArm']
        print('t twist root shoulder elbow hand left')
        for j,h in enumerate(t):print(round(h,2),round(np.rad2deg(np.arctan2(yaw[j,1],yaw[j,0]))),*(' '.join(map(str,d[k][j].round().astype(int))) for k in ['Pelvis','R UpperArm','R Forearm','R Hand','L Hand']))
