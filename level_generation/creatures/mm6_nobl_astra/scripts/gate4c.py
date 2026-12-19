"""Read the actual actor back. Weld seams only if both positions and skin data agree."""
from export4c import *
from scipy.spatial import cKDTree
from collections import Counter
lib=ctypes.CDLL(str(work/'cut.so')).pairs
lib.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_void_p,ctypes.c_int]

def check(g,index,poses,strict,folder=work,results=out):
    arrays=[]
    primitives=g.json['meshes'][index]['primitives']
    offset=0
    triangles=[]
    for pr in primitives:
        a={k:g.accessor(j) for k,j in pr['attributes'].items()}
        assert np.isfinite(np.column_stack(list(a.values()))).all()
        w=a['WEIGHTS_0']
        assert w.shape[1]==4 and w.min()>=0 and abs(w.sum(1)-1).max()<1.e-5
        assert 0<=a['JOINTS_0'].min() and a['JOINTS_0'].max()<110
        f=g.accessor(pr['indices']).astype('i').reshape(-1,3)
        assert f.min()==0 and f.max()==len(w)-1
        triangles.append(offset+f)
        offset+=len(w)
        arrays.append(a)
    a={k:np.vstack([b[k] for b in arrays]) for k in arrays[0]}
    xyz,j,weld=np.unique(a['POSITION'],axis=0,return_index=True,return_inverse=True)
    weld=weld.ravel()
    for k in ['JOINTS_0','WEIGHTS_0']:assert np.array_equal(a[k][j][weld],a[k])
    f=np.ascontiguousarray(weld[np.vstack(triangles)],'i')
    edges=np.stack((f,np.roll(f,1,1)),axis=2).reshape(-1,2)
    undirected,count=np.unique(np.sort(edges,1),axis=0,return_counts=True)
    assert np.all(count==2) and len(np.unique(edges,axis=0))==len(edges)
    n,component=connected_components(coo_matrix((np.ones(len(edges)),edges.T),shape=(len(j),)*2),directed=False)
    assert n==23
    parts=component[f[:,0]]
    cape=component[xyz[:,2].argmin()]
    hem=f[parts==cape]
    assert len(hem)==2*len(np.unique(hem))-4
    grip=0
    if index<4:
        # The stage-specific correspondence also proves that the sheet and export use the same corners.
        src=np.load(folder/f'mesh{len(f)}.npz')
        typ=src['faces'][:,0]>=0
        order=np.r_[np.where(typ&~head)[0],np.where(typ&head)[0]]
        coords=np.zeros_like(uv)
        coords[order]=a['TEXCOORD_0'][np.vstack(triangles)]
        assert np.array_equal(coords[order].astype('f'),src['uv'][order].astype('f'))
        assert np.array_equal(a['NORMAL'][np.vstack(triangles)],src['norm'][order].astype('f'))
        assert np.array_equal(xyz[f],attrs['POSITION'][src['faces'][order]])
        assert np.min(abs(np.linalg.det(coords[order,1:]-coords[order,:1])))>0
        means=evaluate(src['faces'],coords,index)
        assert len(means)==23
        assert all(max(m['linear_Y_error'],m['sRGB_error'])<.03 for m in means.values())
        (results/f'means{index}.json').write_text(json.dumps(means,indent=2))
        gear=Glb(source/sword)
        pr=gear.json['meshes'][index]['primitives'][0]
        blade=gear.accessor(pr['attributes']['POSITION'])
        socket=poses['socket']
        blade=(blade@socket[:,:3,:3].transpose(0,2,1)+socket[:,None,:3,3])@C.T*1000
        combined=np.vstack([f,len(xyz)+gear.accessor(pr['indices']).astype('i').reshape(-1,3)])
        hand=(xyz[f].mean(1)[:,0]<-.34)&(xyz[f].mean(1)[:,1]<1.02)
    p=deform({k:b[j] for k,b in a.items()},poses['matrices'])
    bind=geometry(xyz[f]@C.T)[1]
    matrices=poses['matrices']
    min_dot=1.
    collisions=Counter()
    inverted=Counter()
    contacts=np.empty((30000,2),np.int32)
    smallest=np.inf
    failed=set()
    for frame,points in enumerate(np.concatenate([xyz[None]@C.T*1000,p])):
        u,b,c=points[f].transpose(1,0,2)
        normal=np.cross(b-u,c-u)
        if frame:
            m=matrices[frame-1]
            rot=np.einsum('nk,nkij->nij',a['WEIGHTS_0'][j],m[a['JOINTS_0'][j].astype(int),:3,:3])
            direction=np.einsum('nij,nj->ni',C@rot[f].mean(1)@C.T,bind)
            min_dot=min(min_dot,float(np.min((unit(direction)*unit(normal)).sum(1))))
        volume=np.bincount(parts,(u*normal).sum(1))
        inverted.update(np.flatnonzero(volume<=0).tolist())
        smallest=min(smallest,np.linalg.norm(normal,axis=1).min())
        if index<4 and frame:
            vertices=np.vstack([points,blade[frame-1]])
            hits=lib(len(combined),vertices.ctypes.data,combined.ctypes.data,len(f),len(f),contacts.ctypes.data,len(contacts))
            assert hits>=0
            prop=contacts[:hits,1]>=len(f)
            assert np.all(hand[contacts[:hits,0][prop]])
            grip+=int(prop.any())
            hits-=int(prop.sum())
            contacts[:hits]=contacts[:len(prop)][~prop]
        else:
            hits=lib(len(f),points.ctypes.data,f.ctypes.data,len(f),len(f),contacts.ctypes.data,len(contacts))
        assert hits>=0
        if hits:
            failed.update(f[contacts[:hits]].ravel().tolist())
            for a1,b1 in parts[contacts[:hits]]:
                collisions[tuple(sorted([int(a1),int(b1)]))]+=1
    if failed and not strict:
        problem=xyz[list(failed)]@C.T*1000
        near=cKDTree(v).query(problem)[1]
        print('overlap',Counter(piece[near].tolist()),v[near].min(0).round(),v[near].max(0).round())
    print(index,len(f),len(j),offset,len(hem),'min dot',round(min_dot,4),'area',round(smallest,3),'inversions',inverted,'intersections',collisions.most_common(10),flush=True)
    if strict:
        assert min_dot>0 and smallest>1.e-7 and not inverted and not collisions
        # The glTF importer only loads node-referenced meshes. Point the same node at each level in turn.
        node=next(a for a in g.json['nodes'] if 'mesh' in a)
        node['mesh']=index
        g.write(folder/f'parity{index}.glb')
        node['mesh']=0
        np.savez(folder/f'parity{index}.npz',v=p.astype('f'),bind=xyz@C.T,
                 clips=poses['clips'],times=poses['times'],anchor=poses['socket'][:,:3,3]@C.T*1000)
    return dict(triangles=len(f),vertices=offset,welded=len(j),max_influences=int((a["WEIGHTS_0"]>0).sum(1).max()),grip_contact_frames=grip,
                min_normal_dot=min_dot,pieces=n,closed_cape_triangles=len(hem),smallest_area_mm2=float(smallest/2),
                intersections=sum(collisions.values()),inverted_parts=sum(inverted.values()),open_edges=0)

if __name__=='__main__':
    poses=np.load(work/'poses.npz')
    strict='--publish' in sys.argv
    path=work/actor
    g=Glb(path)
    stats=dict(clips=Counter(poses['clips'].tolist()),samples=len(poses['times']),levels={})
    for i in [1,2,3,5,6,7]:
        if not strict and i<5:continue
        stats['levels'][i]=check(g,i,poses,strict)
    if strict:
        assert len(stats['clips'])==11
        receipt=identity(path)
        shutil.copyfile(path,P/'export'/actor)
        assert identity(P/'export'/actor)==receipt
        (out/'identity.json').write_text(json.dumps(receipt,indent=2))
        (out/'gates.json').write_text(json.dumps(stats,indent=2))
