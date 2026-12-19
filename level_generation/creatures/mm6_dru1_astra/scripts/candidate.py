"""Plain region-colour LOD0. Verify against the Blender-space deformation for each take."""
from frozen import *
from regions import linear
keys,parent,work=names,par,w
C=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
m=np.load(work/'motion.npz')
g=Glb.__new__(Glb)
g.bin=bytearray()
doc=g.json=dict(asset={'version':'2.0'},scene=0,scenes=[{'nodes':[0,len(keys)]}],nodes=[],meshes=[],skins=[],
                buffers=[dict(byteLength=0)],animations=[])
def acc(q,typ,integer=False):
    if not integer:return g.append_accessor(q,typ)
    q=np.ascontiguousarray(q,dtype='<u2')
    g.bin+=b'\0'*(-len(g.bin)%4)
    views=doc['bufferViews']
    views.append(dict(buffer=0,byteOffset=len(g.bin),byteLength=q.nbytes))
    g.bin+=q.tobytes()
    doc['accessors'].append(dict(bufferView=len(views)-1,componentType=5123,count=len(q),type=typ))
    doc['buffers'][0]['byteLength']=len(g.bin)
    return len(doc['accessors'])-1
def local(X,R,i):
    p=parent[i]
    if p<0:return X[:,i]@C,C.T@R[:,i]@C
    inv=C.T@R[:,p].transpose(0,2,1)
    return (inv@(X[:,i]-X[:,p])[:,:,None])[:,:,0], inv@R[:,i]@C
def quat(a):
    q=Rotation.from_matrix(a).as_quat()
    q[1:]*=np.cumprod(np.where(np.sum(q[:-1]*q[1:],axis=1)<0,-1.,1.))[:,None]
    return q
ibm=[]
for i,k in enumerate(keys):
    pos,R=local(H[None],np.tile(I,(1,len(keys),1,1)),i)
    item=dict(name=k,translation=pos[0].tolist(),rotation=quat(R)[0].tolist())
    doc['nodes'].append(item)
    if parent[i]>=0:doc['nodes'][parent[i]].setdefault('children',[]).append(i)
    a=np.eye(4)
    a[:3,3]=-H[i]@C
    ibm.append(a.T)
doc['skins'].append(dict(inverseBindMatrices=acc(ibm,'MAT4'),joints=list(range(len(keys))),skeleton=0))
doc['nodes'].append(dict(name='Druidess',mesh=0,skin=0))
from review import N
prims=[]
indices=[]
doc['materials']=[]
for tag in np.unique(G):
    keep=G==tag
    # Retain sharp edges and the sculpt's corner normals.
    pairs,ii=np.unique(np.c_[T[keep].ravel(),N[keep].reshape(-1,3).round(5)],axis=0,return_inverse=True)
    ids=pairs[:,0].astype(int)
    indices.append(ids)
    J=np.argsort(-W[ids])[:,:4]
    weights=np.take_along_axis(W[ids],J,axis=1)
    assert np.allclose(weights.sum(1),1)
    mat=dict(name=str(tag),pbrMetallicRoughness=dict(baseColorFactor=linear(tag),metallicFactor=0,roughnessFactor=.85))
    doc['materials'].append(mat)
    attrs=dict(POSITION=acc(V[ids]@C,'VEC3'),NORMAL=acc(unit(pairs[:,1:])@C,'VEC3'),
               JOINTS_0=acc(J,'VEC4',True),WEIGHTS_0=acc(weights,'VEC4'))
    prims.append(dict(attributes=attrs,indices=acc(ii.ravel(),'SCALAR',True),material=len(prims)))
doc['meshes'].append(dict(name='Druidess',primitives=prims))
for k,f in roles.items():
    X=m[k+'X']
    R=m[k+'R']
    clip=dict(name=k,samplers=[],channels=[])
    time=acc(np.arange(len(X))/60,'SCALAR')
    for i in range(len(keys)):
        v,r=local(X,R,i)
        for path,val,typ in [('translation',v,'VEC3'),('rotation',quat(r),'VEC4')]:
            clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=i,path=path)))
            clip['samplers'].append(dict(input=time,output=acc(val,typ),interpolation='LINEAR'))
    doc['animations'].append(clip)
path=work/'stage2_candidate.glb'
g.write(path)
model=Model(Glb(path))
for k,(_,_,f) in roles.items():
    expected=np.load(work/(k+'_skin.npy'),mmap_mode='r')
    for frame in [0,f,2*f]:
        world=model.world(model.sample(k,frame/60))
        actual=list(model.skinned_positions(world))
        assert len(actual)==len(indices)
        for (q,_),ids in zip(actual,indices):
            err=abs(q@C.T-expected[frame,ids]).max()
            assert err<.00003,(k,frame,err)
print(path,len(keys),len(roles),len(T))
