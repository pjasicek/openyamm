"""Confirm frozen geometry, animations, attachment transforms and identical caster silhouettes."""
from sheets4 import *
import hashlib,io
def arrays(file,p):
    idx=file.accessor(p['indices']).astype(int).reshape(-1,3)
    return {k:file.accessor(i)[idx] for k,i in p['attributes'].items()}
def compare(path,file):
    old=Glb(work/'stage5'/path.name)
    def payload(f,i):
        v=f.json['bufferViews'][i['bufferView']]
        j=v['byteOffset']
        return f.bin[j:j+v['byteLength']]
    def same(i):
        a,b=old.json['accessors'][i],file.json['accessors'][i]
        assert a==b
        assert payload(old,a)==payload(file,b)
    for k in ('nodes','scenes','skins','animations','extensions','materials','textures'):
        assert old.json.get(k)==file.json.get(k)
    for skin in file.json.get('skins',[]):
        i=skin['inverseBindMatrices']
        same(i)
    curves=0
    for clip in file.json.get('animations',[]):
        for s in clip['samplers']:
            for i in [s['input'],s['output']]:
                same(i)
            curves+=1
    for l in range(4):
        before=old.json['meshes'][l]['primitives']
        after=file.json['meshes'][l]['primitives']
        current=[arrays(file,q) for q in after]
        if l<2:
            for j in ([l,l+4] if file is g else [l]):
                assert old.json['meshes'][j]==file.json['meshes'][j]
                for pr in file.json['meshes'][j]['primitives']:
                    for i in [*pr['attributes'].values(),pr['indices']]:
                        same(i)
        if file is g:
            casters=arrays(g,file.json['meshes'][4+l]['primitives'][0])
            for k,v in casters.items():
                flat=np.vstack([q[k] for q in current])
                if l==0:
                    order=np.concatenate([np.load(work/f'{key}_uv.npz')['which'] for key in ('body','head')])
                    v=v[order]
                assert np.array_equal(v,flat),(l,k)
    totals=[]
    for f in (old,file):
        total=0
        for i in f.json['images']:
            w,y=Image.open(io.BytesIO(payload(f,i))).size
            while True:
                total+=w*y
                if max(w,y)==1:break
                w,y=max(1,w//2),max(1,y//2)
        totals.append(total)
    for a,b in zip(old.json['images'],file.json['images'],strict=True):
        assert a['name']==b['name']
        if not a['name'].endswith(('_LOD2','_LOD3')):assert payload(old,a)==payload(file,b)
    assert totals[1]<=totals[0]
    return dict(texels_with_mips=totals,prior_bytes=(work/'stage5'/path.name).stat().st_size,bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                curves=curves,lod0_identical=True,lod1_identical=True,levels_checked=4)
report={q.name:compare(q,f) for q,f in [(actor,g),(prop,h)]}
for i in range(4):
    contacts=json.loads((r4/f'contacts{i}.json').read_text())
    assert sum(a['frames'] for a in contacts.values())==785 and not any(a['pairs'] for a in contacts.values())
assert not any(x for level in json.loads((r4/'through.json').read_text()).values() for x in level.values())
print(report)
(r4/'freeze.json').write_text(json.dumps(report,indent=2))
