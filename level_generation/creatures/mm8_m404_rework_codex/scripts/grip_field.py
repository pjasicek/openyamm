"""Distance to the immutable hilt patch and complete sword in the same socket coordinates used by the shared gate."""
from pathlib import Path
import numpy as np,sys,json
from mathutils import Vector
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared/gates'))
import run_gates as gg
cfg=json.loads((p/'gates.json').read_text());meshes=gg.load_meshes(gg.Glb(p/'work/before_rework/mm8_m404_sword.glb'))
origin=np.array([-.125,-.080,-.205]);step=.002
axes=[np.arange(lo,hi+step,step) for lo,hi in zip(origin,[.125,.080,.235])]
for l,mesh in enumerate(meshes):
    solid=gg.Surface(mesh,np.ones(len(mesh.rest),bool)).build(mesh.rest)
    hilt=gg.Surface(mesh,mesh.select(cfg['props'][0]['hands'][0]['surface'])).build(mesh.rest)
    f=np.empty(tuple(map(len,axes))+(2,),'float32')
    for j,y in enumerate(axes[1]):
        for k,z in enumerate(axes[2]):
            # Ray parity over the physical triangles, including cap, guard and pommel. Offset grazing scanlines.
            hits=[];start=Vector((-.5,y+2e-7,z+5e-7))
            for _ in range(32):
                q,_,idx,_=solid.tree.ray_cast(start,Vector((1,0,0)))
                if idx is None:break
                hits.append(q.x);start=q+Vector((2e-6,0,0))
            signs=1-2*(np.searchsorted(hits,axes[0])%2)
            for i,x in enumerate(axes[0]):
                v=Vector((x,y,z));f[i,j,k]=solid.tree.find_nearest(v)[3]*signs[i],hilt.tree.find_nearest(v)[3]
    # Open or overlapping reduced parts need the common surface's oriented, component-specific parity.
    q=np.stack(np.meshgrid(*axes,indexing='ij'),axis=-1);f[...,0]=abs(f[...,0])
    ix=np.argwhere(((q>=solid.lo)&(q<=solid.hi)).all(-1)&(f[...,0]<.042))
    for block in np.array_split(ix,max(1,len(ix)//1500)):
        a=tuple(block.T);ds,_=solid.signed(q[a]);f[...,0][a]=ds
    np.savez(p/f'work/correction1/field{l}.npz',origin=origin,step=step,field=f)
    print('shaft/solid',l,flush=True)
