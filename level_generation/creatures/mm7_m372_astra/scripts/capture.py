"""Source motion in Blender world space. Cache once, keeping the complete joint transforms."""
from company import P, Model, Glb, np
from review import work
from scipy.spatial.transform import Rotation
from functools import lru_cache

roles=dict(Standing=75,Walk2=30,Walking=30,Jog=21,Hit=26,Fidget=91,Death=56,Dead=30)
library=dict(Standing=('peasantf1','Standing'),Walk2=('peasantf1','Walking'),Jog=('ebora','Running'),
             Hit=('installed','Hit'),Fidget=('peasantf1','Conv1'),Death=('peasantf1','Death'))
cycles=('Standing','Walk2','Walking','Jog')
C=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
links=['Pelvis','Spine1','Spine2','Spine3','Neck','Head']+[s+' '+k for s in 'LR'
    for k in ('Clavicle','UpperArm','Forearm','Hand','Calf','Foot','Toe0')]

@lru_cache(None)
def source(who):
    if who=='installed':return Model(Glb(work/'before_install/mm7_m372.glb'))
    path=P.parents[2]/'assets_source/worlds/mm9/models'/f'mm9_{who}.glb'
    return Model(Glb(path))

def tracks(who,clip,times):
    m=source(who)
    prefix='FHP ' if who in ('peasantf1','installed') else 'Bip01 '
    names=[q.get('name') for q in m.glb.json['nodes']]
    renamed={'Spine1':'B_Spine','Neck':'B_Neck','Head':'B_Head'} if who=='installed' else {}
    ids=[names.index(renamed.get(k,prefix+k)) for k in links]
    a=np.stack([m.world(m.sample(clip,t) if clip else {})[ids,:3] for t in times])
    a=C@a
    a[:,:,:,3]*=1000
    rot=a[:,:,:,:3]
    rot[:]=Rotation.from_matrix(rot.reshape(-1,3,3)).as_matrix().reshape(rot.shape)
    return a

if __name__=='__main__':
    data={'bind':tracks('peasantf1',None,[0])[0]}
    for role,(who,clip) in library.items():
        end=source(who).clip_times(clip)[-1]
        t=np.linspace(0,1,roles[role]+1)
        if role=='Hit':
            # Compress the rising stroke, leaving more time to recover.
            t+=.055*np.sin(t*np.pi*2)*np.exp(-((t-.18)/.21)**2)
        a=tracks(who,clip,t*end)
        if role=='Fidget':
            a[:,6:]=np.roll(a[:,6:],7,axis=1)
            a[:,:,0]*=-1
            a[:,:,:,0]*=-1
        if role in cycles:a[-1]=a[0]
        data[role]=a
        assert np.isfinite(a).all()
    np.savez(work/'capture.npz',**data)
