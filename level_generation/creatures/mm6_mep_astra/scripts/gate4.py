"""Audit serialized colours and casters. Reuse 2B pose samples only after exact motion and skin checks."""
import os,shutil
from scipy.spatial import cKDTree
from inputs import *
sys.path.insert(0,str(root/'tools'))
from creature_workspace import project_guard
sys.path.insert(0,str(P.parent/'claude_shared'))
from reduction_uv_audit import audit
w=work/'s4'
path=w/'final'
o=out/'s4'
file=path/'final.glb'
old=Glb(work/'candidate.glb')
g=Glb(file)
shared_uv=audit(file,w/'Mep.glb')['nodes']['Mep'][:2]
assert all(row['escaping']==0 for level in shared_uv for row in level)
doc=g.json
assert doc['nodes']==old.json['nodes'] and len(doc['nodes'])==110
assert [n['name'] for n in doc['nodes'] if 'mesh' in n]==['Mep']
for a,b in zip(doc['skins'],old.json['skins'],strict=True):
    assert a['joints']==b['joints'] and a['skeleton']==b['skeleton'] and len(a['joints'])==109
    assert np.array_equal(g.accessor(a['inverseBindMatrices']),old.accessor(b['inverseBindMatrices']))
targets=dict(Standing=2,Walking=.8,Walk2=.9,Jog=.72,Running=.6,Sprint=.6,Fidget=4,Attack=1.43333,
             Cast=1.43333,Hit=.5,Death=1.816667,Dead=1)
seconds={}
for a,b in zip(doc['animations'],old.json['animations'],strict=True):
    assert a['name']==b['name'] and a['channels']==b['channels']
    for u,v in zip(a['samplers'],b['samplers'],strict=True):
        assert u['interpolation']==v['interpolation']=='LINEAR'
        for key in ['input','output']:
            assert np.array_equal(g.accessor(u[key]),old.accessor(v[key]))
    times=g.accessor(u['input']).ravel()
    assert times[0]==0 and abs(times[-1]-targets[a['name']])<.01
    seconds[a['name']]=float(times[-1])
assert seconds.keys()==targets.keys()
ext='KHR_materials_variants'
assert [x['name'] for x in doc['extensions'][ext]['variants']]==['mep_a','mep_b','mep_c']
assert doc['meshes'][0]['extras']==dict(openyamm_lods=[1,2,3],openyamm_shadow_lods=[4,5,6,7])
d=np.load(work/'bound.npz')
tree=cKDTree(d['v'])
tris=[]
levels=[]
for i,mesh in enumerate(doc['meshes']):
    shadow=i>=4
    level=i%4
    stats=[]
    assert len(mesh['primitives'])==(1 if shadow else 2)
    faces=[]
    for j,p in enumerate(mesh['primitives']):
        maps=p['extensions'][ext]['mappings']
        assert sorted(k for m in maps for k in m['variants'])==[0,1,2]
        for m in maps:
            mat=doc['materials'][m['material']]
            assert mat.get('alphaMode','OPAQUE')=='OPAQUE'
            if not shadow:
                tier='ABC'[m['variants'][0]]
                assert mat['name']==['mep_','mep_head_'][j]+tier+('' if i<2 else f'_LOD{i}')
                ramps=mat['extras']['openyamm_region_ramps']
                assert len(ramps)==4-j and all(len(r['colors'])==16 for r in ramps)
        at={k:g.accessor(x) for k,x in p['attributes'].items()}
        assert all(np.isfinite(a).all() for a in at.values())
        assert np.allclose(np.linalg.norm(at['NORMAL'],axis=1),1)
        joints=at['JOINTS_0'].astype(int)
        weights=at['WEIGHTS_0']
        assert weights.shape[1]==4 and np.allclose(weights.sum(1),1) and weights.min()>=0 and joints.max()<109
        f=g.accessor(p['indices']).astype(int).reshape(-1,3)
        pos=at['POSITION']@C.T
        xyz=pos[f]
        assert np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1).min()>1e-12
        if not shadow:
            err,ids=tree.query(pos)
            assert err.max()==0
            W=np.zeros((len(ids),109))
            np.add.at(W,(np.arange(len(ids))[:,None],joints),weights)
            assert np.array_equal(W,d['W'][ids])
            faces.append(ids[f])
        stats.append(len(f))
    assert sum(stats)==[10300,4768,1960,1000][level]
    if not shadow:
        t=np.vstack(faces)
        e=np.stack([t,np.roll(t,1,1)],-1).reshape(-1,2)
        assert np.array_equal(np.unique(e,axis=0),np.unique(e[:,::-1],axis=0)) and len(np.unique(e,axis=0))==len(e)
        tris.append(t)
    levels.append(stats)

meta=np.load(w/'10300/level0.npz')
assert np.array_equal(tris[0],meta['tri'])
protected={}
for name in 'Face Beard Moustache Eye Iris Pupil Brow Lip Hand Nail Arm Sleeve Neck Collar Button Strap Hair Tail'.split():
    q=np.where(d['tag']==name)[0]
    assert len(q)>0,name
    selected=meta['source'][meta['tags']==name]
    assert np.array_equal(np.sort(selected),q)
    assert np.array_equal(tris[0][meta['tags']==name],d['tri'][selected])
    protected[name]=len(q)
def areas(v,t):
    a=v[:,t]
    return np.linalg.norm(np.cross(a[:,:,1]-a[:,:,0],a[:,:,2]-a[:,:,0]),axis=2)
sleeve=d['tri'][d['tag']=='Sleeve']
ref=areas(d['v'][None]*1000,sleeve)
motion={}
for k in seconds:
    v=np.load(work/f'{k}_actual.npy',mmap_mode='r')
    peak=areas(v,sleeve)/ref
    floor=[]
    for t in tris:
        z=v[:,np.unique(t),2].min(1)
        assert abs(z).max()<20
        floor.append([float(z.min()),float(z.max())])
    motion[k]=dict(seconds=seconds[k],floor_mm=floor,frames=len(v),sleeve_ratio=float(peak.max()),
                   peak_sample=int(np.argmax(peak.max(1))))
assert sum(r['frames'] for r in motion.values())==960
assert round(max(r['sleeve_ratio'] for r in motion.values()),3)==round(motion['Attack']['sleeve_ratio'],3)==2.233
contacts={}
for key,n in [('contacts',960),('look',8640)]:
    result=json.loads((w/f'10300/{key}.json').read_text())
    assert sum(a['frames'] for a in result.values())==n and not any(a['hits'] for a in result.values())
    contacts[key]=dict(samples=n,intersections=0)
means=json.loads((path/'means.json').read_text())
worst=max(m[str(i)]['max_channel_pct'] for m in means.values() for i in [2,3])
assert worst<3
uv=json.loads((path/'uv.json').read_text())
assert len(uv)==8 and all(m['degenerate']==m['overlaps']==0 for m in uv.values())
for i in [2,3]:
    for j in [0,1]:
        assert uv[f'mesh{i}_{j}']['margin']*(512>>(i-2+j))>2.5
height=float(np.load(work/'Standing_actual.npy')[0,np.unique(tris[0]),2].max())
report=dict(sha256=hashlib.sha256(file.read_bytes()).hexdigest(),triangles=levels,standing_mm=height,
            original_triangles=protected,contacts=contacts,motion=motion,uv=uv,far_max_pct=worst)
with project_guard(P,os.environ['CREATURE_3D_TOKEN']):
    shutil.copyfile(file,P/'export/mm6_mep.glb')
    assert (P/'export/mm6_mep.glb').read_bytes()==file.read_bytes()
    (o/'checks.json').write_text(json.dumps(report,indent=2))
    shutil.copyfile(path/'means.json',o/'means.json')
    shutil.copyfile(path/'guarded.txt',o/'transfer.txt')
print(levels,height,contacts,worst)
