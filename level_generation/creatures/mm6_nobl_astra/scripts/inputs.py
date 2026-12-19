"""Measure accepted alpha silhouettes, native-size actors and the original grip frame."""
from pathlib import Path
import numpy as np
from PIL import Image
import sys
P=Path(__file__).resolve().parents[1]
W=P/'work'
R=P/'review'
models=P.parents[2]/'assets_source/worlds/mm6/models'

def reference(i):
    path=next((P/'references_hd').glob('%02d_*.png'%i))
    im=Image.open(path).convert('RGBA')
    mask=np.array(im)[:,:,3]>127
    return im,mask,path.stem

if __name__=='__main__':
    sys.path.insert(0,str(P.parent/'claude_shared/floor'))
    from glb_pose import Model,Glb
    for i in [0,1,2,3,4,6,7,8,9,10]:
        im,a,name=reference(i)
        y,x=np.nonzero(a)
        h=np.ptp(y)+1
        print(name,x.min(),x.max(),y.min(),y.max(),h)
    g=Glb(models/'mm6_nobl_sword.glb')
    print(g.json['nodes'][:1])
    v=g.accessor(g.json['meshes'][0]['primitives'][0]['attributes']['POSITION'])*1000
    for y in np.unique(v[:,1].round(1)):
        pts=v[np.abs(v[:,1]-y)<.06]
        print(y,pts[:,[0,2]].max(0).round(2))
    for name in ('gua','pmn2','cle','figc','pman_v2','nobl'):
        g=Glb(models/f'mm6_{name}.glb')
        m=Model(g)
        world=m.world(m.sample('Standing',0))
        v=[]; tri=[]; n=[]
        for j,(p,f) in enumerate(m.skinned_positions(world)):
            tri.extend(f+len(v))
            v.extend(p)
            a=m.primitives[j]
            normals=g.accessor(g.json['meshes'][0]['primitives'][j]['attributes']['NORMAL'])
            palette=world[m.joints]@m.inverse_binds
            n.extend(np.einsum('vk,vkij,vj->vi',a['weights'],palette[a['joints']][:,:,:3,:3],normals))
        v=np.asarray(v)[:,[0,2,1]]*[1000,-1000,1000]
        print(name,len(tri),v.min(0).round(1),v.max(0).round(1))
        np.savez(W/f'{name}.npz',v=v,tri=tri,n=np.array(n)[:,[0,2,1]]*[1,-1,1])
        if name=='nobl':
            for j,node in enumerate(g.json['nodes']):
                if node.get('name')=='Sword':print(world[j])
