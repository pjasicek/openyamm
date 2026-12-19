"""Walk the actual GLB vertex graph after identifying UV and normal splits at coincident positions."""
from steel import *
from source_motion import Glb,C
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import breadth_first_order,connected_components
from scipy.spatial import cKDTree
import json

def audit(mesh):
    vertices=[]
    tri=[]
    for pr in mesh['primitives']:
        tri.append(g.accessor(pr['indices']).astype(int).reshape(-1,3)+sum(map(len,vertices)))
        vertices.append(g.accessor(pr['attributes']['POSITION'])@C.T*1000)
    points=np.vstack(vertices)
    v,inv=np.unique(points,axis=0,return_inverse=True)
    t=inv.ravel()[np.vstack(tri)]
    edges=np.sort(np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),axis=1)
    edges,count=np.unique(edges,axis=0,return_counts=True)
    i,j=edges.T
    graph=coo_matrix((np.ones(len(i)),(i,j)),shape=(len(v),len(v))).tocsr()
    tree=cKDTree(v)
    def nearest(x):
        return int(tree.query(x)[1])
    n,group=connected_components(graph,directed=False)
    bib=nearest([0,-145,1295])
    result=dict(triangles=len(t),welded=len(v),shells=n)
    for s,(inner,rings,grid,*_) in enumerate(sides_data):
        sign=1-2*s
        # The outer sleeve, the cuff and the centre bib must be in the same component.
        sleeve=nearest(V[rings[5,0]])
        cuff=nearest(V[rings[-1,6]])
        path=[bib]
        _,prev=breadth_first_order(graph,sleeve,directed=False)
        while path[-1]!=sleeve:
            assert prev[path[-1]]>=0,(mesh['name'],path)
            path.append(int(prev[path[-1]]))
        path.reverse()
        x,y,z=v[edges].mean(1).T
        shoulder=(x*sign>55)&(x*sign<360)&(z>1150)&(z<1530)&(abs(y)<175)
        border=edges[shoulder&(count==1)]
        print(mesh['name'],'LR'[s],'open',len(border),'walk',*path)
        result['LR'[s]]=dict(walk=path,border=len(border),cuff=int(group[cuff]==group[bib]),
            low=float(v[path,2].min()),high=float(v[path,2].max()))
    return result

def changes():
    delta=mag(V-z["v"])
    fitted=np.load(out/'motion.npz')
    assert not np.any(delta)
    assert np.array_equal(W,z['weights'])
    preserved=sorted(set(roles)-set(clips))
    for k in preserved:
        for attr in ('R','X'):
            assert np.array_equal(z[k+attr],fitted[k+attr])
    motion=np.zeros(len(V))
    for k in roles:
        old=np.load(prior/f'{k}_skin.npy',mmap_mode='r')
        new=np.load(out/f'{k}_skin.npy',mmap_mode='r')
        if k in preserved: assert np.array_equal(old,new)
        motion=np.maximum(motion,mag(old[:,:len(V)]-new[:,:len(V)]).max(axis=0))
    def ranges(mask):
        ids=np.flatnonzero(mask)
        return [[int(g[0]),int(g[-1])] for g in np.split(ids,np.flatnonzero(np.diff(ids)>1)+1) if len(g)]
    weights=(np.abs(W[:,:len(z['names'])]-z['weights'])>1e-8).any(1)
    return dict(bind=ranges(delta>1e-5),posed=ranges(motion>.001),weights=ranges(weights),
        counts=[int(x.sum()) for x in (delta>1e-5,motion>.001,weights)],
        max_mm=[float(delta.max()),float(motion.max())],equipment_identical=preserved)

g=Glb(P/'export/mm6_figc_astra.glb')
# Verify the delivered binary directly, including interleaved data, textures and keys.
old=Glb(prior/'export/mm6_figc_astra.glb')
assert old.json['animations']==g.json['animations']
before=old.bin.copy()
changeset={}
for take in g.json['animations']:
    k=take['name']
    count=0
    for sample in take['samplers']:
        i=sample['output']
        if g.accessor(i).tobytes()==old.accessor(i).tobytes():continue
        count+=1
        left,right=old.json['accessors'][i],g.json['accessors'][i]
        for field in ('min','max'):
            if field in left:left[field]=right[field]
        assert left==right
        block=g.json['bufferViews'][right['bufferView']]
        n=block.get('byteOffset',0)
        end=n+block['byteLength']
        assert end-n==g.accessor(i).nbytes
        before[n:end]=g.bin[n:end]
    changeset[k]=count
assert {k for k,n in changeset.items() if n}==set(clips)
assert before==g.bin and old.json==g.json
summary=dict(changed_outputs=changeset,identical_meshes=len(g.json['meshes']),identical_images=len(g.json['images']),
             other_binary_changes=0)
(P/'review/s8/identity.json').write_text(json.dumps(summary,indent=2))
result={mesh['name']:audit(mesh) for mesh in g.json['meshes']}
(P/'review/s8/topology.json').write_text(json.dumps(result,indent=2))
(P/'review/s8/vertices.json').write_text(json.dumps(changes(),indent=2))
assert len(result)==8 and all(v[s]['border']==0 and v[s]['cuff'] for v in result.values() for s in 'LR')
