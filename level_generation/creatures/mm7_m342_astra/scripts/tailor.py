"""Keep the automatic charts on small parts, cut the prominent panels along their construction seams."""
import bpy,numpy as np,sys,json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas as atlas
work=P/'work'
part=sys.argv[sys.argv.index('--')+1]
assert not (work/'uv.blend').exists()
d=dict(np.load(work/f'base_{part}.npz'))
source=np.load(work/'surface.npz')
V=source['v']/1000
T=source['tri'][d['which']]
tag=d['tags']
original=d['island']
q=V[T].astype(float)
groups=original+1000
if part=='head':
    # Keep one island from the forehead down through both lips and out to the temples.
    groups[np.isin(tag,'Face Eye Pupil Iris Lip Lash Brow'.split())]=1
    groups[tag=='Ear']=2
else:
    # Let the visible split below the belt open the whole overskirt.
    groups[tag=='Skirt']=3
bpy.ops.wm.read_factory_settings(use_empty=True)
me=bpy.data.meshes.new(part)
idx,t=np.unique(T,return_inverse=True)
t=t.reshape(-1,3)
me.from_pydata(V[idx].tolist(),[],t.tolist())
me.update()
ob=bpy.data.objects.new(part,me)
bpy.context.collection.objects.link(ob)
ob.select_set(True)
bpy.context.view_layer.objects.active=ob
border={}
for f in me.polygons:
    for edge in f.edge_keys:border.setdefault(edge,set()).add(groups[f.index])
for e in me.edges:
    e.use_seam=len(border[e.key])>1
me.uv_layers.new(name='Map')
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',iterations=30,fill_holes=True,correct_aspect=False,margin=0.)
bpy.ops.object.mode_set(mode='OBJECT')
uv=np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2)
uv[groups>=100]=d['uv'][groups>=100]
if part=='body':
    # The free corner of the buckle lip crosses the strap. Move it inside the rim.
    def corner(a,b,c):
        f,=np.where(np.isin(T,[a,b,c]).all(1))[0]
        return f,(T[f]==a).argmax()
    i,j=corner(3376,3435,3436)
    other=corner(3376,3436,3377)
    assert np.array_equal(uv[i,j],uv[other])
    uv[i,j]=uv[other]=.56*uv[i,j]+.44*uv[corner(3377,3436,3376)]
    i,j=corner(3371,3430,3370)
    uv[i,j]=uv[corner(3371,3430,3431)]
islands=atlas._islands(uv,t)
area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)*.5
for i in np.unique(islands):
    k=islands==i
    sign=atlas._signed(uv[k])
    if sign.sum()<0:
        uv[k,:,1]*=-1
        sign=-sign
    uv[k]*=np.sqrt(area[k].sum()/max(1e-12,abs(sign).sum()))
    # Retain the requested density classes after opening the larger continuous panels.
    for names,factor in [('Face Eye Pupil Iris Lip Lash Brow Ear',2.30),('Hoop',1.8),
                         ('Hand Nail',1.4),('Cord Grommet Bore',1.55)]:
        detail=np.isin(tag,names.split())
        if part=='body':
            detail=np.isin(T,np.unique(T[detail])).sum(1)>=2
        if area[k&detail].sum()>=.5*area[k].sum():
            uv[k]*=factor
            break
    ratio=atlas._stretch_ratio(uv[k],q[k],area[k])
    if (k.sum()>=100 and min(groups[k])<100) or sign.min()<=0:
        print(i,groups[k][0],k.sum(),np.unique(tag[k]).tolist(),round(ratio,2),'flips',(sign<=0).sum(),flush=True)
print('total',len(np.unique(islands)),atlas._stretch_ratio(uv,q,area),atlas._density_ratio(uv,area))
d.update(uv=uv,island=islands,group=groups)
np.savez(work/f'cut_{part}.npz',**d)
