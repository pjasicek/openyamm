"""Scratch, LOD0-only test fixtures for the house audits. Metres, glTF axes."""
from motion import *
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
    if p<0:return X[:,i]@C,C.T@R[:,i]@axes[i]
    inv=axes[p].T@trans(R[:,p])
    return mv(inv,X[:,i]-X[:,p]), inv@R[:,i]@axes[i]
def quat(a):
    q=Rotation.from_matrix(a).as_quat()
    q[1:]*=np.cumprod(np.where(dot(q[:-1],q[1:])<0,-1.,1.))[:,None]
    return q
ibm=[]
for i,k in enumerate(keys):
    pos,R=local(heads[None]/1000,np.tile(I,(1,len(keys),1,1)),i)
    item=dict(name=full(k),translation=pos[0].tolist(),rotation=quat(R)[0].tolist())
    doc['nodes'].append(item)
    if parent[i]>=0:doc['nodes'][parent[i]].setdefault('children',[]).append(i)
    a=np.eye(4)
    a[:3,:3]=axes[i].T@C
    a[:3,3]=-axes[i].T@heads[i]/1000
    ibm.append(a.T)
doc['skins'].append(dict(inverseBindMatrices=acc(ibm,'MAT4'),joints=list(range(len(keys))),skeleton=0))
doc['nodes'].append(dict(name='Guard',mesh=0,skin=0))
def primitive(v,f,J,W):
    return dict(attributes=dict(POSITION=acc(v@C/1000,'VEC3'),JOINTS_0=acc(J,'VEC4',True),
         WEIGHTS_0=acc(W,'VEC4')),indices=acc(f.flatten(),'SCALAR',True))
prims=[primitive(V,T,idx,weights)]
doc['meshes'].append(dict(name='Guard',primitives=prims))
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
g.write(work/'candidate.glb')
def steel_fixture(v,t):
    v=(v-propX)@propR@axes[11].T+heads[11]
    return primitive(v,t,np.tile([11,0,0,0],(len(v),1)),np.tile([1,0,0,0],(len(v),1)))
prims.append(steel_fixture(prop,ref['tri']))
g.write(work/'weapon.glb')
model=Model(Glb(work/'weapon.glb'))
for k,f in roles.items():
    world=model.world(model.sample(k,f/60))
    for (q,_),suffix in zip(model.skinned_positions(world),['_skin','_prop']):
        expected=np.load(work/(k+suffix+'.npy'),mmap_mode='r')[f]
        assert np.max(abs(1000*q@C.T-expected))<.03,k
# grip_gate fits PCA to the first Xbase primitive. Group the original grip faces separately
# so the crescent and spike do not bias that fit. Keep every face of the unmodified prop.
faces=ref['tri']
shaft=((pole[:,2]>400)&(pole[:,2]<1240))[faces].all(axis=1)
assert shaft.sum()==48
prims.pop()
for mask in [shaft,~shaft]:
    ids,t=np.unique(faces[mask],return_inverse=True)
    t=t.reshape(-1,3)
    assert np.array_equal(ids[t],faces[mask])
    prims.append(steel_fixture(prop[ids],t))
g.write(work/'shaft.glb')
