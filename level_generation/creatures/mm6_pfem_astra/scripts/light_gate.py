"""Reduced PeasantF1 meshes against the installed full-detail source."""
import csv, hashlib, json, sys
import numpy as np
from scipy.spatial import cKDTree
from light import work,interior
from light import roles
from light import Glb, Model, source, folder, attr, joint_ids, posed, palette, norm
from light_views import meshdata

trial=folder/sys.argv[1]
candidate=trial/'pfem.glb'
old,g,raw=map(Glb,(source,candidate,trial/'reduced.glb'))
doc=g.json
record=dict(sha256=hashlib.sha256(candidate.read_bytes()).hexdigest())

def image(model,i):
    item=model.json['images'][i].copy()
    view=model.json['bufferViews'][item.pop('bufferView')]
    a=view['byteOffset']
    return item,model.bin[a:a+view['byteLength']]

for key in set(doc)|set(old.json):
    if key not in ('buffers','meshes','images','accessors','bufferViews'):
        assert doc[key]==old.json[key],key
assert doc['meshes']==old.json['meshes']
assert doc['images']==old.json['images']
fixed=[*range(2285),*range(2297,2303)]
for i in fixed:assert doc['accessors'][i]==old.json['accessors'][i]
payload=hashlib.sha256()
size=0
for i in [*range(2291),*range(2303,2309),2315]:
    v=doc['bufferViews'][i]
    assert v==old.json['bufferViews'][i]
    a=v.get('byteOffset',0)
    b=a+v['byteLength']
    assert g.bin[a:b]==old.bin[a:b]
    payload.update(g.bin[a:b])
    size+=b-a
for i in range(7):assert image(g,i)==image(old,i)
record['parity']=dict(bytes=size,sha256=payload.hexdigest(),identical_accessors=len(fixed),identical_images=7)
print('Identical',record['parity'],flush=True)
outline=json.loads((trial/'outline.json').read_text())
means=json.loads((trial/'means.json').read_text())
assert len(means)==15
record['max_channel_pct']={k:max(v[k]['max_channel_pct'] for v in means.values()) for k in ('2','3')}
assert max(record['max_channel_pct'].values())<3

def geom(model,l,key):
    return attr(model,model.json['meshes'][l],key)
def skin(model,l):
    return np.hstack([geom(model,l,key) for key in ('JOINTS_0','WEIGHTS_0')])
def close(v,t):
    _,first,ix=np.unique(v,axis=0,return_index=True,return_inverse=True)
    t=ix.ravel()[t]
    e=np.stack([t.ravel(),np.roll(t,1,1).ravel()],1)
    assert np.all(e[:,0]!=e[:,1]) and len(np.unique(e,axis=0))==len(e)
    assert np.all(np.unique(np.sort(e,axis=1),axis=0,return_counts=True)[1]==2)
    a,b,c=v[first[t]].transpose(1,0,2)
    volume=np.einsum('ij,ij->',a,np.cross(b,c))/6
    assert volume>0 and len(first)*2==len(t)
    return float(volume),first,ix.ravel()
chain=joint_ids(g)
angles=[('Standing',0,y,p) for y in (-60,0,60) for p in (-35,0,35)]
matrices=np.asarray([palette(Model(g),chain,*args)[chain[1][0]] for args in angles])
keys=[(name,i/2,0,0) for name in roles for i in range(len(np.load(work/f'{name}.npy',mmap_mode='r')))]
assert len(keys)==622
contacts=json.loads((trial/'contacts.json').read_text())
assert len(contacts)==4
for level in contacts.values():
    assert not level['vertices'],level['vertices']
    assert sum(c['samples'] for c in level['clips'].values())==len(keys)
    assert max(c['lift_mm'] for c in level['clips'].values())<.05
assert contacts['2']['clips']['Standing']['clasp_mm'][1]*.18/1.6613 < 1
heights0=1000*np.concatenate([np.load(work/f'{clip}.npy',mmap_mode='r')[:,:,2].min(1) for clip in roles])
actor=Model(g)
clips=[palette(actor,chain,*key) for key in keys]
record.update(limits_degrees=[60,35],look_samples=len(angles),clips=len(roles),frames=len(keys),meshes={})
for level,mesh in enumerate(doc['meshes']):
    l=level%4
    pos=geom(g,level,'POSITION')
    tri=meshdata(g,level)[0]
    vol,first,ix=close(pos,tri)
    weights=skin(g,level)
    assert np.allclose(weights,weights[first[ix]],rtol=0,atol=1.e-6)
    if level>=4:
        ref=geom(raw,l,'POSITION')
        assert np.array_equal(weights,skin(raw,l))
        assert np.array_equal(tri,meshdata(raw,l)[0])
        calf=(ref[:,1]<.37)&(abs(ref[:,0])<.19)&(abs(ref[:,2])<.1)
        assert np.all(norm(pos-ref)<np.where(calf & (l==3),.0241,.0151))
    else:
        # Include the skin in the correspondence so a changed or interpolated row cannot pass.
        reference=np.column_stack([geom(old,0,'POSITION'),skin(old,0)])
        assert cKDTree(reference).query(np.column_stack([pos,weights]))[0].max()==0
    head=((weights[:,:4]==chain[1][0])*weights[:,4:]).sum(1)==1.
    assert head.any()
    actual=posed(g,level,angles)[:,head]
    expected=np.einsum('ijk,nk->inj',matrices,np.column_stack([pos[head],np.ones(head.sum())]))
    drift=norm(actual-expected).max()*1000
    assert drift<1.e-6
    data=record['meshes'][mesh['name']]=dict(rigid_rows=int(head.sum()),drift_mm=float(drift),
            triangles=len(tri),closed_volume_m3=vol,open_edges=0)
    if level>=4:
        data['inset_mm']=float(1000*norm(pos-ref).max())
    if 0<level<4:
        frames=posed(g,level,keys,clips)
        assert np.isfinite(frames).all()
        heights=1000*frames[:,:,1].min(1)
        data['max_floor_error_mm']=float(abs(heights-heights0).max())
        assert data['max_floor_error_mm']<.05,data
        data['floor_mm']={}
        for name in roles:
            h=heights[[k[0]==name for k in keys]]
            data['floor_mm'][name]=[float(h.min()),float(h.max())]
        del frames
    print(mesh['name'],data,flush=True)

# Check all nine reduced-caster / receiver pairs at higher density than the shared bind probe.
from light import P
sys.path.insert(0,str(P.parent/'audit_mm678_20261111/lod_audit'))
from shadow_check import Model as ShadowModel, merged, signed_outside, surface_samples
model=ShadowModel(candidate)
record['shadow_samples_per_pair']=30000
record['shadow_peak_units']={}
record['interior_samples']={}
for s in (1,2,3):
    q=surface_samples(*merged(model,s+4),30000,np.random.default_rng(42))
    for level in range(s+1):
        surface=merged(model,level)
        d=signed_outside(q,*surface)*106.6034
        high=d>.75
        inside=interior(q[high],*surface)
        record['interior_samples'][f's{s}c{level}']=dict(quick_peak=float(d.max()),inside=int(inside.sum()))
        d[high]=np.where(inside,0,d[high])
        peak=float(d.max())
        record['shadow_peak_units'][f's{s}c{level}']=peak
        print(s,level,peak,flush=True)
print('Shadow peak',max(record['shadow_peak_units'].values()))
(trial/'geometry.json').write_text(json.dumps(record,indent=2)+'\n')
assert max(record['shadow_peak_units'].values())<1, record['shadow_peak_units']
with open(trial/'pfem_audit/scores.tsv') as table:
    for row,limit in zip(csv.DictReader(table,delimiter='\t'),[1,3,5],strict=True):
        assert float(row['vs_lod0_outline'])<=limit and outline[row['lod']]['worst']<=limit
(trial/'gate.json').write_text(json.dumps(record,indent=2)+'\n')
