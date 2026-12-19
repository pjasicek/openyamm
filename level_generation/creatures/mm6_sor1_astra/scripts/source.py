"""Lich King tracks, in Blender millimetres. Keep the donor rest axes in armature space."""
from inputs import *
from scipy.spatial.transform import Rotation
C=np.array([[1,0,0],[0,0,-1],[0,1,0.]])
def actor(name):
    return Model(Glb(root/f'assets_source/worlds/mm9/models/mm9_{name}.glb'))
king=actor('lichking')
def labels(m):return [n.get('name','').removeprefix('Bip01 ') for n in m.glb.json['nodes']]
def read(m,clip=None,time=0):
    a=np.array(m.world(m.sample(clip,time) if clip else {}))
    u=C@a[:,:3,:3]
    u/=np.linalg.norm(u,axis=1,keepdims=True)
    return a[:,:3,3]@C.T*1000,u
if __name__=='__main__':
    p,r=read(king)
    names=labels(king)
    for k,n in enumerate(names):print(k,n,*p[k].round(1))
    print([(a['name'],round(float(king.clip_times(a['name'])[-1]),3)) for a in king.glb.json['animations']])
    print(labels(actor("evilsorcerer")))
