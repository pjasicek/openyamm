"""Stage 6 checks against the frozen, installed Stage 5 source asset."""
import csv, hashlib, json, sys
import numpy as np
from scipy.spatial import cKDTree
from head_turn import tree, rigid, C
from anatomy import roles
from light import Glb, Model, source, folder, attr, joint_ids, posed, palette, norm
from light_views import meshdata

trial=folder/sys.argv[1]
candidate=trial/'peasant.glb'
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
for i in [0,4]:
    assert doc['meshes'][i]==old.json['meshes'][i]
# Geometry, skin, action accessors, six maps and the full-detail shadow precede any reduced mesh.
assert doc['accessors'][:2125]==old.json['accessors'][:2125]
assert doc['bufferViews'][:2131]==old.json['bufferViews'][:2131]
assert max(a['bufferView'] for a in doc['accessors'][:2125])==2130
last=doc['bufferViews'][2130]
end=last['byteOffset']+last['byteLength']
assert g.bin[:end]==old.bin[:end]
for i in range(7):
    assert image(g,i)==image(old,i)
record['parity']=dict(prefix_bytes=end,sha256=hashlib.sha256(g.bin[:end]).hexdigest(),
                      identical_accessors=2125,identical_images=7,region_mask_bytes=len(image(g,6)[1]))
print('Identical',record['parity'],flush=True)
outline=json.loads((trial/'outline.json').read_text())
with open(trial/'peasant_audit/scores.tsv') as table:
    for row,limit in zip(csv.DictReader(table,delimiter='\t'),[1,3,5],strict=True):
        assert float(row['vs_lod0_outline'])<=limit and outline[row['lod']]['worst']<=limit
means=json.loads((trial/'means.json').read_text())
assert len(means)==12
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
    assert volume>0 and len(first)*2==len(t)+4
    return float(volume),first,ix.ravel()
chain=joint_ids(g)
angles=[('Standing',0,y,p) for y in (-45,0,45) for p in (-20,0,20)]
matrices=np.asarray([palette(Model(g),chain,*args)[chain[2]] for args in angles])
keys=[(name,i/2,0,0) for name,n in roles.items() for i in range(n*2+1)]
assert len(keys)==615
record.update(limits_degrees=[45,20],look_samples=len(angles),clips=len(roles),frames=len(keys),meshes={})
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
        assert norm(pos-ref).max()<.0151
    else:
        ref=pos
        src=[0,1] if l==1 else [0]
        # Include the skin in the correspondence so a changed or interpolated row cannot pass.
        reference=np.vstack([np.column_stack([geom(old,i,'POSITION'),skin(old,i)]) for i in src])
        assert cKDTree(reference).query(np.column_stack([pos,weights]))[0].max()==0
    _,indices=tree.query(ref@C.T*1000)
    head=np.isin(indices,rigid)
    assert head.any() and np.all(((weights[:,:4]==chain[2])*weights[:,4:]).sum(1)[head]==1.)
    actual=posed(g,level,angles)[:,head]
    expected=np.einsum('ijk,nk->inj',matrices,np.column_stack([pos[head],np.ones(head.sum())]))
    drift=norm(actual-expected).max()*1000
    assert drift<1.e-6
    data=record['meshes'][mesh['name']]=dict(rigid_rows=int(head.sum()),drift_mm=float(drift),
            triangles=len(tri),closed_volume_m3=vol,open_edges=0)
    if 0<level<4:
        frames=posed(g,level,keys)
        assert np.isfinite(frames).all()
        heights=1000*frames[:,:,1].min(1)
        assert np.abs(heights).max()<.1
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
for s in (1,2,3):
    q=surface_samples(*merged(model,s+4),30000,np.random.default_rng(42))
    for level in range(s+1):
        peak=float(signed_outside(q,*merged(model,level)).max()*101.19956)
        record['shadow_peak_units'][f's{s}c{level}']=peak
        assert peak<1,(s,level,peak)
print('Shadow peak',max(record['shadow_peak_units'].values()))
(trial/'gate.json').write_text(json.dumps(record,indent=2)+'\n')
