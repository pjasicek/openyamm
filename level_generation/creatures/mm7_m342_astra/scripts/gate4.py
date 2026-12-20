"""Decode the final binary, validate all mappings and compare the four levels at their switch sizes."""
import io,hashlib
from swatches import *
from takes import Glb,roles
from ramps import looks,maps,out
from texture_quality import measure
from scipy.spatial import cKDTree
path=P/'export/mm7_m342.glb'
old=work/'before_install/mm7_m342.glb'
g=Glb(path)
doc=g.json
backup=work/'s4'
original=Glb(work/'candidate.glb')
assert doc['nodes']==original.json['nodes']
assert doc['skins']==original.json['skins']
for act,prior in zip(doc['animations'],original.json['animations'],strict=True):
    assert act['channels']==prior['channels']
    for s,t in zip(act['samplers'],prior['samplers'],strict=True):
        for k in ('input','output'):
            assert np.array_equal(g.accessor(s[k]),original.accessor(t[k]))
ext='KHR_materials_variants'
assert [v['name'] for v in doc['extensions'][ext]['variants']]==looks
assert [v['name'] for v in doc['animations']]==list(roles)
nodes=[n['name'] for n in doc['nodes']]
assert len(set(nodes))==117 and {'M342','FHP Head','FHP Neck','FHP Spine1'}<=set(nodes)
node=doc['nodes'][nodes.index('M342')]
assert node['mesh']==0 and node['skin']==0 and len(doc['skins'][0]['joints'])==116
lods=doc['meshes'][0]['extras']
assert lods['openyamm_lods']==[1,2,3] and lods['openyamm_shadow_lods']==[4,5,6,7]
cfg=json.loads((maps/'ramps.json').read_text())
def bitmap(ref,model):
    d=model.json
    im=d['images'][d['textures'][ref['index']]['source']]
    v=d['bufferViews'][im['bufferView']]
    i=v.get('byteOffset',0)
    return bytes(model.bin[i:i+v['byteLength']])
def embedded(model,p):
    mat=model.json['materials'][p['material']]
    extra=mat['extras']
    pbr=mat['pbrMetallicRoughness']
    return [bitmap(v,model) for v in [pbr['baseColorTexture'],extra['openyamm_region_mask'],
                                mat['normalTexture'],pbr['metallicRoughnessTexture']]]
def image_set(p,j,l):
    images=embedded(g,p)
    for k,img in zip(['basecolor','mask','normal','mr'],images,strict=True):
        src=out/f'balanced/lod{l}_p{j}_{k}.png' if l else maps/f'{["body","head"][j]}_{k if k!="mr" else "orm"}.png'
        assert img==src.read_bytes()
    return [np.array(Image.open(io.BytesIO(v))) for v in images[:2]]+[cfg['materials'][j]['ramps']]
v=data['v']*1000
tree=cKDTree(v)
motion=np.load(work/'motion.npz')
rotations=motion['StandingR'][0]
pose=np.load(work/'Standing_reimport.npy',mmap_mode='r')[0]
report=dict(bytes=path.stat().st_size,installed_bytes=old.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
frames={}
for act in doc['animations']:
    k=act['name']
    pts=np.load(work/(k+'_reimport.npy'),mmap_mode='r')
    records=json.loads((work/(k+'_contacts.json')).read_text())
    assert len(records)==len(pts) and sum(r['pairs'] for r in records)==0
    frames[k]=dict(count=len(pts),crossings=0,
                   min_floor_mm=float(pts[:,:,2].min()))
    if k=='Fidget':frames[k]['cuff_gap']=min(r['gap'] for r in records)
assert sum(v['count'] for v in frames.values())==700
report['contacts']=frames
counts=[]
levels=[]
def xyz(a):return a[:,[0,2,1]]*[1,-1,1]
for l,mesh in enumerate(doc['meshes']):
    parts=mesh['primitives']
    assert len(parts)==(2 if l<4 else 1)
    totals=[]
    vertices=[]
    faces=[]
    normals=[]
    uv=[]
    kind=[]
    images=[]
    for j,p in enumerate(parts):
        mapping=p['extensions'][ext]['mappings']
        assert sorted(i for m in mapping for i in m['variants'])==list(range(9))
        for m in mapping:
            material=doc['materials'][m['material']]
            assert material.get('alphaMode','OPAQUE')=='OPAQUE'
            assert material['pbrMetallicRoughness']['metallicFactor']==0
            assert material['extras']['openyamm_region_ramps']==cfg['materials'][j]['ramps'][looks[m['variants'][0]]]
        attr={k:g.accessor(a) for k,a in p['attributes'].items()}
        assert np.allclose(attr['WEIGHTS_0'].sum(1),1) and attr['JOINTS_0'].max()<116
        t=g.accessor(p['indices']).astype(int).reshape(-1,3)
        assert np.isfinite(attr['POSITION']).all() and t.max()<len(attr['POSITION'])
        totals.append(len(t))
        if l>=4:continue
        pos=xyz(attr['POSITION'])*1000
        err,src=tree.query(pos)
        assert err.max()<.0002
        np.save(backup/f'faces{l}_{j}.npy',src[t])
        w=np.zeros((len(src),116))
        np.add.at(w,(np.arange(len(w))[:,None],attr['JOINTS_0'].astype(int)),attr['WEIGHTS_0'])
        assert np.allclose(w,data['W'][src],atol=1e-6)
        faces.append(t.astype(int)+sum(len(a) for a in vertices))
        vertices.append(pose[src])
        normals.append(unit(np.einsum('ijk,ik->ij',np.einsum('ij,jkl->ikl',w,rotations),xyz(attr['NORMAL'])))[t])
        uv.append(attr['TEXCOORD_0'][t])
        kind.append(np.full(len(t),j))
        images.append(image_set(p,j,l))
        if j==1:
            # Rigid head vertices retain the exact rest positions and weights at every switch.
            crown=src[v[src,2]>1644]
            assert len(crown)
            report[f'crown_{l}']=float(pose[crown,2].max())
    counts.append(totals)
    if l<4:levels.append((tuple(np.concatenate(a) for a in (vertices,faces,normals,uv,kind)),images))
for l in (0,1,2,3):
    welded=np.vstack([np.load(backup/f'faces{l}_{j}.npy') for j in (0,1)])
    edges=np.stack([welded,np.roll(welded,1,1)],-1).reshape(-1,2)
    unique,n=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert np.all(n==2) and len(np.unique(edges,axis=0))==len(edges)
    report[f'closed_edges_{l}']=len(unique)
    ids=np.unique(welded)
    for k in roles:
        pts=np.load(work/(k+'_reimport.npy'),mmap_mode='r')
        ground=pts[:,ids,2].min(1)
        frames[k][f'floor_{l}']=[round(float(f),4) for f in (ground.min(),ground.max())]
        assert ground.min()>-20
assert np.array_equal(np.load(work/'Walk2_reimport.npy'),np.load(work/'Walking_reimport.npy'))
report['triangles']=counts
print(counts,flush=True)
assert [sum(q) for q in counts]==[11996,5200,2400,1218]*2
assert max(abs(report[f'crown_{i}']-report['crown_0']) for i in range(1,4))<3
quality=measure(path)['materials'][:2]
print(quality,flush=True)
assert [a['texture'] for a in quality]==[2048,1024]
assert all(a['atlas_pct']>=65 and a['stretch_p90']<=1.5 and a['fragment_surface_pct']<=3 for a in quality)
report['uv']=quality
(folder/'s4/contract.json').write_text(json.dumps(report,indent=2))
faces=[]
shots=[]
for i,(mesh,images) in enumerate(levels):
    name=f'LOD {i}    {len(mesh[1]):,} tris'
    faces.append((render(mesh,images,0,[0,0,1543],282,296,300,looks[0]),name))
    shots.append((render(mesh,images,9,[0,0,850],1770,326,601,looks[4]),name))
grid(faces,4,folder/'lods/faces.png')
grid(shots,4,folder/'lods/levels.png')
