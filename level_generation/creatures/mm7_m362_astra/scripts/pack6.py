"""Compact only the twelve LOD0 accessors, then verify every surviving row and untouched buffer view."""
import hashlib
from reduce6 import *
from region_variants import write_glb
from reduction_uv_audit import view_bytes
from texture_quality import measure

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
original='7f466e8604939787a0c9a343fd37f8e176ab7d8be37e666442789fff067ef2d2'
assert sha(source)==sha(P/'export/mm7_m362_s5.glb')==original
g,b=read_glb(source)
reduced=np.load(stage/'reduced.npz')
parts=g['meshes'][0]['primitives']
split=int(reduced['split'])
changed={}
buffers={}
def replace(index,rows):
    ac=g['accessors'][index]
    k=ac['bufferView']
    assert not ac.get('byteOffset',0) and index not in changed and k not in buffers
    assert 'byteStride' not in g['bufferViews'][k]
    ac['count']=len(rows)
    if 'min' in ac:
        ac['min']=rows.min(0).tolist()
        ac['max']=rows.max(0).tolist()
    changed[index]=rows
    buffers[k]=rows.tobytes()

counts=[]
for i,p in enumerate(parts):
    corners=reduced['corners']
    t=corners[(corners[:,0]>=split)==i]-i*split
    used,tri=np.unique(t,return_inverse=True)
    assert used.min()>=0 and used.max()<g['accessors'][p['attributes']['POSITION']]['count']
    for key,a in p['attributes'].items():
        rows=accessor(g,b,a)[used]
        if key=='WEIGHTS_0':assert np.max(abs(rows.sum(1)-1))<2e-7
        replace(a,rows)
    replace(p['indices'],tri.ravel().astype('<u2'))
    counts.append({'triangles':len(t),'vertices':len(used)})
assert len(changed)==12
for mesh in g['meshes'][1:]:
    for p in mesh['primitives']:
        assert not set(changed).intersection([*p['attributes'].values(),p['indices']])
packed=bytearray()
for j,view in enumerate(g['bufferViews']):
    data=buffers[j] if j in buffers else view_bytes(g,b,j)
    packed.extend(bytes((-len(packed))%4))
    view.update(byteOffset=len(packed),byteLength=len(data))
    packed.extend(data)
temp=stage/'check.glb'
write_glb(temp,g,packed)
d,bin2=read_glb(temp)
before,bin1=read_glb(source)
digest=hashlib.sha256()
for a,expected in changed.items():
    assert accessor(d,bin2,a).tobytes()==expected.tobytes()
    for key in ['count','min','max']:
        if key in d['accessors'][a]:d['accessors'][a][key]=before['accessors'][a][key]
for i,view in enumerate(d['bufferViews']):
    old=before['bufferViews'][i]
    if i not in buffers:
        row=view_bytes(d,bin2,i)
        assert row==view_bytes(before,bin1,i)
        digest.update(row)
    else:view['byteLength']=old['byteLength']
    for v in (view,old):v.pop('byteOffset',None)
d['buffers']=before['buffers']
assert d==before
temp.replace(export)
quality=measure(export)
(out/'quality.json').write_text(json.dumps(quality,indent=2))
report=dict(before=original,sha256=sha(export),parts=counts,bytes=export.stat().st_size,
            unchanged_views=len(d['bufferViews'])-len(buffers),unchanged_sha256=digest.hexdigest(),
            changed_accessors=list(changed),parts_by_tag={})
for j,name in enumerate(groups):
    report['parts_by_tag'][name]=[int((a==j).sum()) for a in (region,region[reduced['ids']])]
print(report,quality['materials'][:2])
(out/'contract.json').write_text(json.dumps(report,indent=2))
