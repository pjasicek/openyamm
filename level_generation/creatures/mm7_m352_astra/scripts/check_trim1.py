"""Verify the packed LOD1 and sample both cuts against the same exported skeleton."""
import json,io
from PIL import Image
from trim1 import *
import balance4 as b
from transfer_textures import rasterize
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Glb,Model

path=w/'trim.glb'
g=Glb(path)
d=g.json
for k in doc.keys()|d.keys():
    if k not in ('buffers','bufferViews','accessors'):assert d[k]==doc[k],k
edited=set()
for mesh in (1,5):
    p=d['meshes'][mesh]['primitives'][0]
    edited.update([*p['attributes'].values(),p['indices']])
assert len(edited)==12
for i,(a,c) in enumerate(zip(doc['accessors'],d['accessors'],strict=True)):
    if i not in edited:assert a==c
    else:
        for k in ('componentType','type','normalized','bufferView'):assert a.get(k)==c.get(k)

def image_bytes(i):
    view=d['bufferViews'][i]
    start=view.get('byteOffset',0)
    return bytes(g.bin[start:start+view['byteLength']])
allowed={d['accessors'][i]['bufferView'] for i in edited}
allowed.update(im['bufferView'] for im in d['images'] if im['name'].startswith('Townsman_AA_lod1_'))
allowed.update(im['bufferView'] for im in d['images'] if im['name']=='TownsmanHead_AA_lod1_normal')
for level,mesh in enumerate(d['meshes']):
    if level==1:continue
    for part in mesh['primitives']:
        used={part['material']}|{a['material'] for a in part['extensions']['KHR_materials_variants']['mappings']}
        for index in used:
            for t in material_maps(d['materials'][index]).values():
                assert d['images'][d['textures'][t]['source']]['bufferView'] not in allowed
changed=[]
for i,(a,c) in enumerate(zip(doc['bufferViews'],d['bufferViews'],strict=True)):
    start=a.get('byteOffset',0)
    if raw[start:start+a['byteLength']]!=image_bytes(i):changed.append(i)
    if i not in allowed:assert {**a,'byteOffset':0}=={**c,'byteOffset':0}
assert set(changed)==allowed and len(changed)==17
result=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),identical_views=len(d['bufferViews'])-len(changed))
print(result,flush=True)

def read(p,k):
    return g.accessor(p['attributes'][k])
def faces(p):
    return g.accessor(p['indices']).astype(int).reshape(-1,3)
def resolved(p):
    pos=read(p,'POSITION')
    err,ids=tree.query(pos)
    assert err.max()<2e-7
    return ids[faces(p)]

def topology(i):
    parts=d['meshes'][i]['primitives']
    points=[]
    tris=[]
    offset=0
    for p in parts:
        pos=read(p,'POSITION')
        t=faces(p)
        assert np.isfinite(pos).all() and t.max()<len(pos)
        assert np.allclose(np.linalg.norm(read(p,'NORMAL'),axis=1),1,atol=.0001)
        assert np.allclose(read(p,'WEIGHTS_0').sum(1),1) and read(p,'JOINTS_0').max()<110
        tris.append(t+offset)
        points.append(pos)
        offset+=len(pos)
    unique,ids=np.unique(np.vstack(points),axis=0,return_inverse=True)
    t=ids.ravel()[np.vstack(tris)]
    edges=np.column_stack([t.ravel(),np.roll(t,1,1).ravel()])
    assert np.unique(edges,axis=0).shape==edges.shape
    assert (np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2).all()
    q=unique[t]
    area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)
    assert area.min()>1e-10
    return len(t)

assert [topology(i) for i in range(8)]==[12000,3536,1900,1000]*2
p=d['meshes'][1]['primitives'][0]
f=resolved(p)
assert np.array_equal(f,np.load(w/'faces.npy'))
assert np.isin(f,old).all()
result['counts']=counts(f)
assert all(after>far_count for before,after,far_count in result['counts'].values())
points=read(p,'POSITION')
chest=(points[:,1]>1.09)&(points[:,1]<1.395)&(abs(points[:,0])<.263)
assert np.unique(points[chest],axis=0).shape[0]==np.unique(
    np.column_stack((points[chest],read(p,'NORMAL')[chest])),axis=0).shape[0]
result['smooth_chest_corners']=int(chest.sum())
# Shadow uses the same triangles and skin, offset inwards by the house 2 mm margin.
shadow=d['meshes'][5]['primitives'][0]
for k in ('JOINTS_0','WEIGHTS_0','NORMAL','POSITION'):
    joined=np.concatenate([read(q,k)[faces(q)] for q in d['meshes'][1]['primitives']])
    other=read(shadow,k)[faces(shadow)]
    if k=='POSITION':
        assert np.allclose(np.linalg.norm(joined-other,axis=2),.002,atol=.000001)
    else:assert np.array_equal(joined,other)

def surface(i,part):
    q=d['meshes'][i]['primitives'][part]
    mat=d['materials'][q['material']]
    maps=material_maps(mat)
    def img(k):
        ref=d['images'][d['textures'][maps[k]]['source']]
        return np.asarray(Image.open(io.BytesIO(image_bytes(ref['bufferView']))))
    rgb,mask=img('basecolor'),img('mask')
    uv=read(q,'TEXCOORD_0')[faces(q)].astype(float)
    xyz=read(q,'POSITION')[faces(q)][:,:,[0,2,1]]*[1000,-1000,1000]
    t,x,y,bary=rasterize(uv,len(rgb))
    pts=np.einsum('ij,ijk->ik',bary,xyz[t])
    weights=b.density(xyz,uv)[t]
    rgb,mask=rgb[y,x],mask[y,x]
    labels=b.group(rgb,mask,pts,part)
    mapping=q['extensions']['KHR_materials_variants']['mappings']
    b.ramps={k:d['materials'][m['material']]['extras']['openyamm_region_ramps'] for m in mapping for k in m['variants']}
    assert list(b.ramps)==list(range(9))
    return {b.names[l]:b.measures(rgb[labels==l],weights[labels==l],mask[labels==l]) for l in np.unique(labels)}
means=[surface(i,0)|surface(i,1) for i in (0,1)]
assert set(means[0])==set(means[1])==set(b.names)
result['max_pct']={k:round(float(100*np.max(abs(means[1][k]/means[0][k]-1))),4) for k in means[0]}
print(result['max_pct'],flush=True)
assert max(result['max_pct'].values())<3

# All LOD1 positions retain their LOD0 joints and weights, so a single deformation
# of the indexed bind vertices supplies both surfaces for stretch and ankle tests.
model=Model(g)
original=Glb(source)
ref={}
for k in ['POSITION','JOINTS_0','WEIGHTS_0']:
    ref[k]=np.zeros((len(v),read(body,k).shape[1]),np.float32)
    for part in lod0['primitives']:
        ids=tree.query(read(part,'POSITION'))[1]
        ref[k][ids]=read(part,k)
    for data in [original,g]:
        attrs=near['primitives'][0]['attributes']
        ids=tree.query(data.accessor(attrs['POSITION']))[1]
        assert np.array_equal(data.accessor(attrs[k]),ref[k][ids])
joint=ref['JOINTS_0'].astype(int)
verts=np.column_stack([ref['POSITION'],np.ones(len(v))])
def cloth(t):
    t=t[np.isin(regions(t),'Tunic Sleeve Cuff Collar Binding Lining Skirt Trousers Belt Strap Hole'.split())]
    edges=np.column_stack((t.ravel(),np.roll(t,1,1).ravel()))
    i,j=np.unique(np.sort(edges,axis=1),axis=0).T
    return i,j,np.linalg.norm(verts[i]-verts[j],axis=1)*1000
before,after=cloth(old),cloth(f)
result['motion']={}
for clip in model.clips:
    times=model.clip_times(clip)
    frames=[]
    for time in times:
        palette=model.world(model.sample(clip,time))[model.joints]@model.inverse_binds
        blend=np.einsum('vk,vkij->vij',ref['WEIGHTS_0'],palette[joint])
        frames.append(np.einsum('vij,vj->vi',blend,verts)[:,[0,2,1]]*[1000,-1000,1000])
    frames=np.array(frames,'f')
    np.save(w/f'{clip}.npy',frames)
    def stretch(i,j,length):
        return float((np.linalg.norm(frames[:,i]-frames[:,j],axis=2)/length).max())
    a,c=stretch(*before),stretch(*after)
    print(clip,len(times),a,c,flush=True)
    assert c<=a+1e-6 and c<3
    result['motion'][clip]=dict(samples=len(times),before=a,after=c)
assert sum(k['samples'] for k in result['motion'].values())==611
(w/'gates.json').write_text(json.dumps(result,indent=2))
