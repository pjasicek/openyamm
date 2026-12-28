"""Direct S4 to S5 binary comparison, including the rig, indices and UV seams."""
import hashlib
from pose import *
from scipy.spatial.distance import pdist
from surface_view import pixels
assert final
source=P/'work/s5'
for row in (source/'sha256.txt').read_text().splitlines():
    sha,name=row.split()
    assert hashlib.sha256((source/Path(name).name).read_bytes()).hexdigest()==sha
assert (source/'actors_rows.patch').read_bytes()==(P/'ready/actors_rows.patch').read_bytes()
print('S4 backup hashes verified and actor patch byte-identical')
for file,g in [('mm7_m430.glb',body),('mm7_m430_dagger_astra.glb',knife)]:
    old=G('',source/file)
    for k in ['nodes','scenes','skins','animations','meshes','materials','extensions','textures','samplers']:
        assert old.j.get(k)==g.j.get(k),k
    assert len(old.j['accessors'])==len(g.j['accessors'])
    delta=set()
    if g is body:
        for i in [0,1]:
            for t in g.j['meshes'][i]['primitives']:
                att=t['attributes']['POSITION']
                a=old.acc(att)@C.T
                b=g.acc(att)@C.T
                ids=g.acc(t['indices']).reshape(-1,3)
                name=g.j['materials'][t['material']]['name'].removesuffix('_a')
                ids4=np.load(P/'work/frozen'/(name+'.npz'))['fid']
                s=np.load(P/'work'/f'surface{i}.npz')
                parts=s['labels'][ids4]
                if not (parts=='Temple').any():continue
                delta.add(att)
                hair=np.unique(ids[parts=='Temple'])
                other=np.unique(ids[parts!='Temple'])
                d=np.linalg.norm(a-b,axis=1)*1000
                affected=np.unique(parts[(d[ids]>0).any(1)])
                assert set(affected)=={'Temple','Socket','Skull'}
                assert 0<d[other].max()<=4
                f=s['f'];m=s['labels']
                rim=np.intersect1d(f[m=='Socket'],f[m!='Socket'])
                assert (d[ids][~np.isin(f[ids4],rim) & (parts[:,None]!='Temple')]==0).all()
                errors=[]
                for sign in (-1,1):
                    k=hair[np.sign(a[hair,0])==sign]
                    errors.append(abs(pdist(a[k])-pdist(b[k])).max()*1000)
                    assert (b[k,1]>a[k,1]).all()
                assert max(errors)<.0002
                back=(b[hair,1]-a[hair,1])*1000
                print(name,'rim max mm %.5f, lock distances max error mm %.7f, locks moved back %.1f..%.1f mm'%
                      (d[other].max(),max(errors),back.min(),back.max()))
    for j in range(len(g.j['accessors'])):
        if j not in delta:assert np.array_equal(old.acc(j),g.acc(j)),j
    print(file,len(g.j['accessors'])-len(delta),'identical accessors,',len(delta),'position accessors verified')
    for j,tex in enumerate(g.j['textures']):
        before,now=pixels(old,j),pixels(g,j)
        assert before.shape==now.shape
        if before.ndim==2:assert np.array_equal(before,now)
    print(len(g.j['textures']),'texture dimensions preserved, mask equality verified')
