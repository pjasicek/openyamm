"""Audit the submitted binary, including packed far textures, clips and bind corners."""
from plates import *
import hashlib
from scipy.spatial import cKDTree
out=work/'s4'
path=P/'export/mm7_m332.glb'
g=Glb(path)
doc=g.json
original=Glb(work/'candidate.glb')
ext='KHR_materials_variants'
assert [v['name'] for v in doc['extensions'][ext]['variants']]==looks
assert [v['name'] for v in doc['animations']]==['Standing','Walking','Jog','Hit','Death','Dead','Fidget']
nodes=[n['name'] for n in doc['nodes']]
assert len(set(nodes))==len(nodes)==98 and {'Elf','B_Head','B_Neck','B_Spine'}<=set(nodes)
node,=[n for n in doc['nodes'] if 'mesh' in n]
assert node['name']=='Elf' and node['mesh']==0 and node['skin']==0 and len(doc['skins'][0]['joints'])==97
assert doc['nodes']==original.json['nodes']
lods=doc['meshes'][0]['extras']
assert lods['openyamm_lods']==[1,2,3] and lods['openyamm_shadow_lods']==[4,5,6,7]
cfg=json.loads((tex/'final/ramps.json').read_text())
def bitmap(ref):
    im=doc['images'][doc['textures'][ref['index']]['source']]
    v=doc['bufferViews'][im['bufferView']]
    i=v.get('byteOffset',0)
    return bytes(g.bin[i:i+v['byteLength']])
def image_set(p,j,l):
    mat=doc['materials'][p['material']]
    extra=mat['extras']
    pbr=mat['pbrMetallicRoughness']
    images=[bitmap(v) for v in [pbr['baseColorTexture'],extra['openyamm_region_mask'],
                                mat['normalTexture'],pbr['metallicRoughnessTexture']]]
    for k,img in zip(['basecolor','mask','normal','mr'],images,strict=True):
        src=out/f'balanced/lod{l}_p{j}_{k}.png' if l else tex/'final'/f'{["body","head"][j]}_{k if k!="mr" else "orm"}.png'
        assert img==src.read_bytes(),src
    return [np.array(Image.open(BytesIO(v))) for v in images[:2]]+[cfg['materials'][j]['ramps']]
def xyz(a):return a[:,[0,2,1]]*[1,-1,1]
v=data['v']*1000
tree=cKDTree(v)
model=Model(g)
binding=model.world({})[model.joints]@model.inverse_binds
error=float(abs(binding-np.eye(4)).max())
assert error<1e-6
report=dict(bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bind_error=error)
frames={}
for act,prior in zip(doc['animations'],original.json['animations'],strict=True):
    k=act['name']
    pts=np.load(work/(k+'_reimport.npy'),mmap_mode='r')
    records=json.loads((folder/f's4/{k}_contacts.json').read_text())
    assert len(records)==len(pts) and sum(r['pairs'] for r in records)==0
    assert act['channels']==prior['channels']
    for a,b in zip(act['samplers'],prior['samplers'],strict=True):
        assert a['interpolation']==b['interpolation']=='LINEAR'
        for field in ('input','output'):
            assert np.array_equal(g.accessor(a[field]),original.accessor(b[field]))
        times=g.accessor(a['input']).ravel()
        assert np.allclose(times,np.arange(len(pts))/60,rtol=0,atol=2e-7)
    support=pts[:,:,2].min(1)
    assert support.min()>-.03
    frames[k]=dict(seconds=float(times[-1]),samples=len(pts),crossings=0,
                   floor_min_mm=float(support.min()),floor_max_mm=float(support.max()))
assert sum(x['samples'] for x in frames.values())==647
report['clips']=frames
dead=np.load(work/'Dead_reimport.npy')
assert np.max(abs(dead-np.load(work/'Death_reimport.npy')[-1]))<.01
report['dead_min_mm']={s:round(float(dead[0,tri[tags==s],2].min()),4)
                        for s in ('Arm','Vest','Tail','Hair','Hand','Sole')}
counts=[]
levels=[]
for l,part in enumerate(doc['meshes']):
    parts=part['primitives']
    assert len(parts)==(2 if l<4 else 1)
    totals=[]
    pieces=[]
    layers=[]
    for j,p in enumerate(parts):
        mapping=p['extensions'][ext]['mappings']
        assert sorted(i for m in mapping for i in m['variants'])==list(range(9))
        for m in mapping:
            material=doc['materials'][m['material']]
            assert material.get('alphaMode','OPAQUE')=='OPAQUE'
            assert material['pbrMetallicRoughness']['metallicFactor']==0
            assert material['extras']['openyamm_region_ramps']==cfg['materials'][j]['ramps'][looks[m['variants'][0]]]
        attr={k:g.accessor(a) for k,a in p['attributes'].items()}
        assert all(np.isfinite(a).all() for a in attr.values())
        w=attr['WEIGHTS_0']
        assert w.shape[1]==4 and w.min()>=0 and np.allclose(w.sum(1),1) and attr['JOINTS_0'].max()<97
        assert 'WEIGHTS_1' not in attr
        t=g.accessor(p['indices']).astype(int).reshape(-1,3)
        assert t.max()<len(attr['POSITION'])
        totals.append(len(t))
        pos=xyz(attr['POSITION'])*1000
        if l>=4:
            # The shared shadow builder merges the colour primitives, then
            # tucks their corners inward by 0, 2, 4 and 7 mm respectively.
            colour=levels[l-4][0][0]
            delta=np.linalg.norm(pos[t]-v[colour],axis=2)
            assert np.allclose(delta,[0,2,4,7][l-4],atol=.0002)
            src=np.full(len(pos),-1)
            src[t]=colour
            assert np.all(src>=0) and np.array_equal(src[t],colour)
        else:
            err,src=tree.query(pos)
            assert err.max()<.0002
        full=np.zeros((len(src),97))
        np.add.at(full,(np.arange(len(w))[:,None],attr['JOINTS_0'].astype(int)),w)
        assert np.allclose(full,data['W'][src],atol=1e-6)
        if l>=4:continue
        normals=xyz(attr['NORMAL'])[t]
        uv=attr['TEXCOORD_0'][t]
        if not l:
            k=data['head']==j
            assert np.array_equal(src[t],tri[k])
            assert np.allclose(normals,data['normals'][k],atol=1e-6)
            assert np.allclose(uv,data['uv'][k]*[1,-1]+[0,1],atol=1e-7)
        pieces.append((src[t],normals,uv,np.full(len(t),j)))
        layers.append(image_set(p,j,l))
    counts.append(totals)
    if l<4:
        f,n,uv,j=map(np.concatenate,zip(*pieces))
        if l:assert np.array_equal(f,np.load(out/f'level{l}.npy'))
        e=np.stack([f,np.roll(f,1,1)],-1).reshape(-1,2)
        assert np.all(np.unique(np.sort(e,axis=1),axis=0,return_counts=True)[1]==2)
        assert len(np.unique(e,axis=0))==len(e)
        ears=np.intersect1d(f,tri[tags=='Ear'])
        assert min(-v[ears,0].min(),v[ears,0].max())>112
        report[f'height_{l}']=float(v[f,2].max())
        levels.append(((f,n,uv,j),layers))
report['triangles']=counts
assert [sum(q) for q in counts]==[11936,4502,1902,1034]*2
print(report,flush=True)
(folder/'s4/contract.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':
    from sheets4 import compare
    compare(levels)
