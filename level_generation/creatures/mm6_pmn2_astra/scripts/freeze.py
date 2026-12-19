"""Lock three UV maps on the final triangles. Save an editable rig and static bake meshes."""
import bpy,numpy as np,sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from tailor import polish
w=P/'work/s3a'
bpy.ops.wm.open_mainfile(filepath=str(w/'stage2.blend'))
bpy.context.preferences.filepaths.save_version=0
mage=bpy.data.objects['Mage']
staff=bpy.data.objects['Ash staff']
a=np.load(w/'actions.npz')
d=np.load(w/'bind.npz')
pole=np.load(w/'pole.npz')
T,tags=d['tri'],d['tags']
V=np.array([v.co[:] for v in mage.data.vertices])
assert np.array_equal(T,[p.vertices[:] for p in mage.data.polygons])
assert np.array_equal(V,a['v'].astype('f'))
W=np.zeros_like(a['weights'])
for v in mage.data.vertices:
    for m in v.groups:W[v.index,m.group]=m.weight
assert np.array_equal(W,a['weights'].astype('f'))
uv=np.zeros((*T.shape,2),'f')
part=np.full(len(T),-1)
for k,name in enumerate(('body','head')):
    u=np.load(w/f'{name}_uv.npz')
    ix=u['which']
    assert np.array_equal(V[T[ix]],u['positions']) and np.array_equal(tags[ix],u['tags'])
    assert np.allclose(W[np.unique(T[ix])],u['weights'])
    part[ix]=k
    uv[ix]=u['uv']
assert (part>=0).all()
def normals(v,t,labels):
    def unit(x):return x/np.linalg.norm(x,axis=-1,keepdims=True)
    labels=labels.copy()
    labels[np.isin(labels,['Hand','Neck','Ear','Brow','Lip','Lash','Hair','Beard','Arm'])]='Face'
    group=np.unique(labels,return_inverse=True)[1]
    ids=np.unique(t+group[:,None]*100000,return_inverse=True)[1].reshape(t.shape)
    a,b,c=v[t].transpose(1,0,2)
    n=unit(np.cross(b-a,c-a))
    out=np.zeros((ids.max()+1,3))
    for j in range(3):np.add.at(out,ids[:,j],n)
    out=unit(out)
    if len(t)==len(T):polish(out,ids,labels,t)
    return out[ids]
def apply(me,layout,ns):
    me.uv_layers.new(name='UVMap').data.foreach_set('uv',layout.astype('f').ravel())
    links={}
    for p in me.polygons:
        p.use_smooth=True
        for j,k in enumerate(p.vertices):
            other=(j+1)%3
            e=me.edges[me.loops[p.loop_start+j].edge_index]
            entry=links.setdefault(e.index,{})
            for l in (j,other):
                u=layout[p.index,l]
                n=ns[p.index,l]
                v,m=entry.setdefault(p.vertices[l],(u,n))
                if not np.array_equal(u,v):e.use_seam=True
                if not np.array_equal(n,m):e.use_edge_sharp=True
    me.update()
    me.normals_split_custom_set(ns.reshape(-1,3).tolist())
    out=np.array([c.vector[:] for c in me.corner_normals]).reshape(ns.shape)
    assert np.isfinite(out).all()
    return out

me=mage.data
me.materials.clear()
for name in ['Mage_A','MageHead']:
    me.materials.append(bpy.data.materials.new(name))
me.polygons.foreach_set('material_index',part.astype('i'))
names,ids=np.unique(tags,return_inverse=True)
me['parts']=','.join(names)
me.attributes.new('part','INT','FACE').data.foreach_set('value',ids.astype('i'))
N=apply(me,uv,normals(V,T,tags))
staff.data=bpy.data.meshes.new('Ash')
wood=staff.data
pole_v=pole['v']/1000
pole_t=pole['tri']
wood.from_pydata(pole_v.tolist(),[],pole_t.tolist())
wood.materials.append(bpy.data.materials.new('Ash'))
wood.update()
wood_tags=np.where((pole_t.max(1)<16)|(pole_t.min(1)>=284),'End','Staff')
wood_uv=np.load(w/'staff_uv.npz')['uv']
wood_n=apply(wood,wood_uv,normals(pole_v,pole_t,wood_tags))
assert len(bpy.data.actions)==10 and len(T)==11988 and len(pole_t)==592
np.savez(w/'bound.npz',v=V,tri=T,tag=tags,W=W,normals=N,uv=uv,head=part==1,wood=wood_n)
bpy.ops.wm.save_as_mainfile(filepath=str(w/'uv.blend'))
bpy.ops.wm.read_factory_settings(use_empty=True)
for k,name in enumerate(('body','head','staff')):
    m=bpy.data.meshes.new(name)
    if k==2:v,t,layout,n=pole_v,pole_t,wood_uv,wood_n
    else:
        idx,t=np.unique(T[part==k],return_inverse=True)
        v,t,layout,n=V[idx],t.reshape(-1,3),uv[part==k],N[part==k]
    m.from_pydata(v.tolist(),[],t.tolist())
    m.update()
    assert not m.validate()
    apply(m,layout,n)
    obj=bpy.data.objects.new(name,m)
    bpy.context.collection.objects.link(obj)
    if k==2:obj.location.x=-1.2
bpy.ops.wm.save_as_mainfile(filepath=str(w/'bake.blend'))
