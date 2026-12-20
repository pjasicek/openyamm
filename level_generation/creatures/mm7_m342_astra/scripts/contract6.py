"""Verify the binary against the rollback GLB and prepare the accepted point IDs for pose tests."""
from reduce6 import *
import shutil
import shapely
sys.path.insert(0,str(P.parent/'claude_shared'))
from texture_quality import measure

tag = sys.argv[1]
candidate = stage/f'{tag}.glb'
g,h = Glb(source),Glb(candidate)
d,b = g.json,h.json
assert len(d['meshes'])==8 and len(d['skins'][0]['joints'])==116
assert len(d['animations'])==8 and len(d['extensions']['KHR_materials_variants']['variants'])==9
assert len(h.bin)-b['buffers'][0]['byteLength'] in range(4)
for k in d.keys()-{'buffers','bufferViews','accessors'}:
    assert d[k]==b[k],k
changed = set()
counts = []
report = dict(sha256=hashlib.sha256(candidate.read_bytes()).hexdigest(),bytes=candidate.stat().st_size)
for i,m in enumerate(b['meshes']):
    counts.append([])
    for p in m['primitives']:
        maps = p['extensions']['KHR_materials_variants']['mappings']
        assert sorted(x for a in maps for x in a['variants'])==list(range(9))
        counts[-1].append(b['accessors'][p['indices']]['count']//3)
        if i in (0,4):changed.update([*p['attributes'].values(),p['indices']])
assert [sum(q) for q in counts]==[sum(counts[0]),5200,2400,1218]*2
def data(model,view):
    start=view.get('byteOffset',0)
    return bytes(model.bin[start:start+view['byteLength']])
for i,(a,z) in enumerate(zip(d['accessors'],b['accessors'],strict=True)):
    if i not in changed:assert a==z
edited={d['accessors'][i]['bufferView'] for i in changed}
for i,(a,z) in enumerate(zip(d['bufferViews'],b['bufferViews'],strict=True)):
    if i not in edited:assert data(g,a)==data(h,z)
def check(p,t):
    used,local = np.unique(t,return_inverse=True)
    for k,i in p['attributes'].items():
        assert np.array_equal(g.accessor(i)[used],h.accessor(i)),k
    assert np.array_equal(local.ravel(),h.accessor(p['indices']).ravel())
    return len(used)
offset = 0
caster = []
cuts = []
verts = []
for j,(p,attr,tri,ids,ix) in enumerate(parts(g)):
    table = np.load(stage/f'{tag}_{j}.npy')
    t = table[:,1:]
    verts.append(check(p,t))
    cuts.append(np.column_stack([ix[table[:,0]], ids[t]]))
    caster.append(t+offset)
    offset+=len(ids)
    uv = attr['TEXCOORD_0'][t]
    assert np.linalg.det(uv[:,1:]-uv[:,:1]).max()<0
    polys = shapely.polygons(uv)
    a,z = shapely.STRtree(polys).query(polys)
    keep = a<z
    assert shapely.area(shapely.intersection(polys[a[keep]],polys[z[keep]])).max()<1e-14
check(b['meshes'][4]['primitives'][0],np.vstack(caster))
cut=np.vstack(cuts)
cut=cut[cut[:,0].argsort()]
index,faces=cut[:,0],cut[:,1:]
part=tags[index]
keep = ~np.isin(tags,' '.join(groups).split()) | np.isin(T,fingers).any(1)
test = np.isin(index,np.flatnonzero(keep))
assert np.isin(fixed,faces).all(),np.setdiff1d(fixed,faces)
assert np.array_equal(T[keep],faces[test]),(keep.sum(),test.sum(),np.setdiff1d(np.flatnonzero(keep),index)[:20])
assert np.array_equal(np.intersect1d(T[bound['head']],T[~bound['head']]),
                      np.intersect1d(faces[bound['head'][index]],faces[~bound['head'][index]]))
assert np.array_equal(np.intersect1d(T[tags=='Hair'],T[tags=='Face']),
                      np.intersect1d(faces[part=='Hair'],faces[part=='Face']))
assert len(faces)==sum(counts[0])
stats=measure(candidate)
assert all(m['atlas_pct']>=65 and m['stretch_p90']<=1.5 and m['fragment_surface_pct']<=3
           for m in stats['materials'][:2])
report.update(triangles=counts,vertices=verts,protected_faces=int(keep.sum()),unchanged_views=len(d['bufferViews'])-len(edited),
              parts={k:[int((tags==k).sum()),int((part==k).sum())] for k in sorted(set(tags))},uv=stats['materials'][:2])
print(report,flush=True)
(out/'contract.json').write_text(json.dumps(report,indent=2))
np.savez(stage/'surface.npz',v=np.load(work/'surface.npz')['v'],tri=faces,tags=part)
shutil.copyfile(candidate,export)
assert export.read_bytes()==candidate.read_bytes()
