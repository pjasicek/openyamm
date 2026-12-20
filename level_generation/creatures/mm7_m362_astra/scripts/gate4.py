"""Decode the final binary, validate all mappings and compare the four levels at their switch sizes."""
import io,hashlib
from swatches import *
from sheets import Glb
from scipy.spatial import cKDTree
path=P/'export/mm7_m362_astra.glb'
old=work/'before_install/mm7_m362.glb'
g=Glb(path)
doc=g.json
out=work/'s4'
ext='KHR_materials_variants'
assert [v['name'] for v in doc['extensions'][ext]['variants']]==looks
assert [v['name'] for v in doc['animations']]==['Standing','Walking','Jog','Hit','Death','Dead','Fidget']
nodes=[n['name'] for n in doc['nodes']]
assert len(set(nodes))==111 and {'M362','Bip01 Head','Bip01 Neck','Bip01 Spine1','Belt hanger'}<=set(nodes)
node=doc['nodes'][nodes.index('M362')]
assert node['mesh']==0 and node['skin']==0 and len(doc['skins'][0]['joints'])==110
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
    frames[k]=dict(count=len(pts),crossings=0,hand_to_rapier_mm=min(r['hand'] for r in records),
                   min_floor_mm=float(pts[:,:,2].min()))
assert sum(v['count'] for v in frames.values())==611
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
        assert np.allclose(attr['WEIGHTS_0'].sum(1),1) and attr['JOINTS_0'].max()<110
        t=g.accessor(p['indices']).astype(int).reshape(-1,3)
        assert np.isfinite(attr['POSITION']).all() and t.max()<len(attr['POSITION'])
        totals.append(len(t))
        if l>=4:continue
        pos=xyz(attr['POSITION'])*1000
        err,src=tree.query(pos)
        assert err.max()<.0002
        np.save(out/f'faces{l}_{j}.npy',src[t])
        w=np.zeros((len(src),110))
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
for l in range(4):
    welded=np.vstack([np.load(out/f'faces{l}_{j}.npy') for j in (0,1)])
    edges=np.stack([welded,np.roll(welded,1,1)],-1).reshape(-1,2)
    unique,n=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert np.all(n==2) and len(np.unique(edges,axis=0))==len(edges)
    report[f'closed_edges_{l}']=len(unique)
assert [m['name'] for m in doc['meshes']]==[n+s for s in ('','_Shadow')
                for n in ('M362','M362_LOD1','M362_LOD2','M362_LOD3')]
report['triangles']=counts
print(report,flush=True)
assert [sum(q) for q in counts]==[11998,4500,1900,1000]*2
assert max(abs(report[f'crown_{i}']-report['crown_0']) for i in range(1,4))<3
(folder/'s4/contract.json').write_text(json.dumps(report,indent=2))
import yaml,floor_audit
actors=yaml.safe_load((folder/'proposed_binding.yml').read_text())
assert len(actors)==9 and [a['skin'] for a in actors]==looks
for a in actors:
    a['model']=str(path)
    assert a['animation']['stride_length']==1.33 and a['animation']['run_stride_length']==1.9433333
result=floor_audit.audit('mm7',None,2.5,.01,actors)
(folder/'s4/floor.json').write_text(json.dumps(result,indent=2))
assert len(result)==9 and not any(r['problems'] for r in result)
grid('lods',4,[(f'LOD {i}   /   {len(m[1]):,} triangles',render(m,ims,10,[0,0,850],1770,380,800,looks[0]))
    for i,(m,ims) in enumerate(levels)])
panels=[]
for i,h in enumerate((450,300,180),1):
    for angle,j in [(0,2),(34,4)]:
        for l in [0,i]:
            m,ims=levels[l]
            size=round(300*h/1700)
            face=render(m,ims,angle,[0,-30,1580],size*1700/h,size,size,looks[j],ss=4)
            panels.append((f'{h} px   /   {looks[j][-2:]}   /   LOD {l}',face.resize((310,310),Image.Resampling.NEAREST)))
grid('lods/faces',4,panels)
