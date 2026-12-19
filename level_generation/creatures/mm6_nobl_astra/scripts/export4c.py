"""Repack only the six sets of far mesh accessors. Keep all other view bytes and JSON fields."""
from means4c import *
from glb_pose import COMPONENTS
from maps4b import data
import hashlib,shutil

def caster(f,level):
    # A common offset for every split of a point. Use a smaller margin on thin returns.
    points,inv=np.unique(f,return_inverse=True)
    a=attrs['POSITION'].astype(float)
    normals=np.zeros_like(a)
    for k in range(3):np.add.at(normals,t[:,k],norm[:,k])
    normals=unit(normals)
    margin=np.array([0,2,4,7])[level]*.001
    # Keep both layers of thin cloth at full thickness. A tuck at the grip, collar or flexing knees
    # crosses nearby faces under load, so preserve the silhouette there too.
    x,y,z=v[points].T
    safe=(piece[points]==0)&(abs(x)<=350)&(z<=1390)&((z<440)|(z>625))
    delta=np.where(safe,np.where((z>625)&(abs(x)<230),.0004,margin),0.)
    return points,inv.reshape(-1,3),normals[points],delta

def payload(path,counts,faces_only=False):
    g=Glb((work if faces_only else source)/actor)
    replace={}
    def change(pr,ids,faces,n,coords,pos):
        for k,j in dict(pr['attributes'],indices=pr['indices']).items():
            acc=g.json['accessors'][j]
            array={'POSITION':pos,'NORMAL':n,'TEXCOORD_0':coords,'indices':faces.reshape(-1,1)}.get(k)
            if array is None:array=attrs[k][ids]
            raw=np.asarray(array,dtype=COMPONENTS[acc['componentType']])
            assert np.isfinite(raw).all() and np.allclose(raw,array)
            acc['count']=len(raw)
            if 'min' in acc:acc.update(min=raw.min(0).tolist(),max=raw.max(0).tolist())
            assert not acc.get('byteOffset',0)
            replace[acc['bufferView']]=raw.tobytes()
    for level,count in enumerate(counts,1):
        m=np.load((path.parent if faces_only else work)/f'mesh{count}.npz')
        faces=m['faces']
        valid=faces[:,0]>=0
        assert valid.sum()==count
        for i,pr in enumerate(g.json['meshes'][level]['primitives']):
            if faces_only and i==0:continue
            rows=valid&(head==i)
            keys=np.column_stack([faces[rows].ravel(),m['norm'][rows].reshape(-1,3),m['uv'][rows].reshape(-1,2)])
            keys,idx=np.unique(keys.astype('f'),axis=0,return_inverse=True)
            ids=keys[:,0].astype(int)
            change(pr,ids,idx,keys[:,1:4],keys[:,4:6],attrs['POSITION'][ids])
        if faces_only:continue
        shadow=g.json['meshes'][level+4]['primitives'][0]
        ids,idx,n,d=caster(faces[valid],level)
        change(shadow,ids,idx,n,np.zeros((len(ids),2)),attrs['POSITION'][ids]-d[:,None]*n)
    assert len(replace)==(12 if faces_only else 54)
    binary=bytearray()
    for j,view in enumerate(g.json['bufferViews']):
        blob=replace[j] if j in replace else data(g,j)
        binary.extend(bytes(-len(binary)%4))
        view.update(byteOffset=len(binary),byteLength=len(blob))
        binary.extend(blob)
    g.bin=binary
    g.json['buffers'][0]['byteLength']=len(binary)
    g.write(path)

def identity(path,faces_only=False):
    before=work if faces_only else source
    a,b=Glb(before/actor),Glb(path)
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    stats=dict(source=sha(before/actor),export=sha(path),sword=sha(source/sword),images=len(a.json['images']))
    assert (source/sword).read_bytes()==(P/'export'/sword).read_bytes()
    delta={1,2} if faces_only else {1,2,3,5,6,7}
    def indices(j,start=0):
        return {k for pr in a.json['meshes'][j]['primitives'][start:] for k in [pr['indices'],*pr['attributes'].values()]}
    changed=set.union(*(indices(j,int(faces_only)) for j in delta))
    fixed=indices(0)|indices(4)|{a.json['skins'][0]['inverseBindMatrices']}
    if faces_only:
        for j in (1,2,3,5,6,7):fixed.update(indices(j)-changed)
    for clip in a.json['animations']:
        for s in clip['samplers']:fixed.update([s['input'],s['output']])
    assert not changed&fixed and len(changed|fixed)==len(a.json['accessors'])
    views=set()
    for j in changed:
        l,r=[g.json['accessors'][j] for g in [a,b]]
        views.add(l['bufferView'])
        for key in ['count','min','max']:
            if key in l:r[key]=l[key]
    assert len(views)==(12 if faces_only else 54) and not views&{im['bufferView'] for im in a.json['images']}
    sums=[hashlib.sha256(),hashlib.sha256()]
    total=0
    for j,(l,r) in enumerate(zip(a.json['bufferViews'],b.json['bufferViews'],strict=True)):
        if j in views:
            r['byteLength']=l['byteLength']
        else:
            assert data(a,j)==data(b,j),j
            total+=l['byteLength']
            for digest,g in zip(sums,[a,b]):digest.update(data(g,j))
        l.pop('byteOffset',None)
        r.pop('byteOffset',None)
    b.json['buffers'][0]['byteLength']=a.json['buffers'][0]['byteLength']
    assert a.json==b.json
    stats.update(changed_meshes=sorted(delta),compared_views=len(a.json['bufferViews'])-len(views),
                 compared_bytes=total,old_payload=sums[0].hexdigest(),new_payload=sums[1].hexdigest(),
                 matching_json_except_offsets_sizes_and_changed_bounds=True)
    return stats

if __name__=='__main__':
    counts=list(map(int,sys.argv[1:]))
    assert len(counts)==3 and all(c in targets[l] for l,c in enumerate(counts,1))
    path=work/actor
    payload(path,counts)
    print(identity(path))
