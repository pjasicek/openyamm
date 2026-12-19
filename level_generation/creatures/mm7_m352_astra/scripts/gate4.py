"""Decode the final binary, validate all mappings and compare the four levels at their switch sizes."""
import io,hashlib
from swatches import *
from sheets import Glb
from scipy.spatial import cKDTree
path=P/'export/mm7_m352_astra.glb'
old=work/'before_install/mm7_m352.glb'
g=Glb(path)
doc=g.json
backup=work/'s4b'
backup.mkdir(exist_ok=True)
prior=work/'candidate_v1/mm7_m352_v2.glb'
assert hashlib.sha256(prior.read_bytes()).hexdigest()=='2834b122173685cdc19e917b7c884dff682749700a3b84a2270c3a7cb9c9ac77'
original=Glb(prior)
def same(a,b):
    assert np.array_equal(g.accessor(a),original.accessor(b))
for key in ('nodes','skins','animations'):
    assert doc[key]==original.json[key],key
for skin in doc['skins']:same(skin['inverseBindMatrices'],skin['inverseBindMatrices'])
for act in doc['animations']:
    for sampler in act['samplers']:
        for k in ('input','output'):same(sampler[k],sampler[k])
changed_normals={}
for l,(current,previous) in enumerate(zip(doc['meshes'],original.json['meshes'],strict=True)):
    for j,(a,b) in enumerate(zip(current['primitives'],previous['primitives'],strict=True)):
        same(a['indices'],b['indices'])
        aa,bb=a['attributes'],b['attributes']
        assert aa.keys()==bb.keys()
        for k in aa:
            if l not in (2,6) or j!=0 or k!='NORMAL':
                same(aa[k],bb[k])
                continue
            x,h,_=g.accessor(aa['POSITION']).T
            changed=np.any(g.accessor(aa[k])!=original.accessor(bb[k]),axis=1)
            assert np.all((~changed)|((abs(x)<.263)&(h>1.09)&(h<1.395)))
            # The LOD2 shadow inherits the smoothed chest normals during reduction.
            assert changed.sum()>50
            changed_normals[current['name']]=int(changed.sum())
ext='KHR_materials_variants'
assert [v['name'] for v in doc['extensions'][ext]['variants']]==looks
assert [v['name'] for v in doc['animations']]==['Standing','Walking','Jog','Hit','Death','Dead','Fidget']
nodes=[n['name'] for n in doc['nodes']]
assert len(set(nodes))==111 and {'M352','B_Head','B_Neck','B_Spine'}<=set(nodes)
node=doc['nodes'][nodes.index('M352')]
assert node['mesh']==0 and node['skin']==0 and len(doc['skins'][0]['joints'])==110
lods=doc['meshes'][0]['extras']
assert lods['openyamm_lods']==[1,2,3] and lods['openyamm_shadow_lods']==[4,5,6,7]
cfg=json.loads((maps/'ramps.json').read_text())
for mat,prev in zip(doc['materials'],original.json['materials'],strict=True):
    assert mat['name']==prev['name']
    for k in [0,1]:
        assert mat['extras']['openyamm_region_ramps'][k]==prev['extras']['openyamm_region_ramps'][k]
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
    before=embedded(original,original.json['meshes'][l]['primitives'][j])
    for k,img,old_img in zip(['basecolor','mask','normal','mr'],images,before,strict=True):
        src=out/f'balanced/lod{l}_p{j}_{k}.png' if l else maps/f'{["body","head"][j]}_{k if k!="mr" else "orm"}.png'
        assert img==src.read_bytes()
        if j==0:
            if (l,k)==(2,'normal'):
                new=np.array(Image.open(io.BytesIO(img)))
                changed=np.any(new!=np.array(Image.open(io.BytesIO(old_img))),axis=2)
                assert changed.any() and np.all(new[changed]==[128,128,255])
            else:assert img==old_img,src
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
    frames[k]=dict(count=len(pts),crossings=0,max_tab=max(r['tab_max'] for r in records),
                   min_floor_mm=float(pts[:,:,2].min()))
    if k=='Fidget':frames[k]['cuff_gap']=min(r['gap'] for r in records)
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
        if l==1:
            a=original.json['meshes'][l]['primitives'][j]
            verts=xyz(original.accessor(a['attributes']['POSITION']))*1000
            before=tree.query(verts)[1][original.accessor(a['indices']).astype(int).reshape(-1,3)]
            def above(f):
                return {tuple(row) for row in f[v[f,2].min(1)>=155]}
            assert above(before)==above(src[t])
        if l:
            np.save(backup/f'faces{l}_{j}.npy',src[t])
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
for l in (1,2,3):
    welded=np.vstack([np.load(backup/f'faces{l}_{j}.npy') for j in (0,1)])
    edges=np.stack([welded,np.roll(welded,1,1)],-1).reshape(-1,2)
    unique,n=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert np.all(n==2) and len(np.unique(edges,axis=0))==len(edges)
    report[f'closed_edges_{l}']=len(unique)
report['frozen_lod0_and_clips']=True
report['v2_comparison']=dict(chest_normals=changed_normals,identical_body_images=15,
    frozen=['all indices and attributes except LOD2 chest normals on colour and shadow meshes','animations','nodes','skins','tunic and hair ramps'])
report['triangles']=counts
print(report,flush=True)
assert [sum(q) for q in counts]==[12000,4626,1900,1000]*2
assert max(abs(report[f'crown_{i}']-report['crown_0']) for i in range(1,4))<3
(folder/'s4/contract.json').write_text(json.dumps(report,indent=2))
from plates import lods as render_lods
render_lods(levels)
