"""Emit either the LOD0 pose fixture or the same rig with the frozen per-corner paint."""
from motion import *
from steel import out, V, T, names as keys, parents as parent, heads, idx, weights
m=np.load(out/'motion.npz')
axes=m['basis']
assert np.array_equal(m['v'],V) and np.array_equal(m['tri'],T)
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
    item=dict(name=k,translation=pos[0].tolist(),rotation=quat(R)[0].tolist())
    doc['nodes'].append(item)
    if parent[i]>=0:doc['nodes'][parent[i]].setdefault('children',[]).append(i)
    a=np.eye(4)
    a[:3,:3]=axes[i].T@C
    a[:3,3]=-axes[i].T@heads[i]/1000
    ibm.append(a.T)
doc['skins'].append(dict(inverseBindMatrices=acc(ibm,'MAT4'),joints=list(range(len(keys))),skeleton=0))
doc['nodes'].append(dict(name='FighterChain',mesh=0,skin=0))
def primitive(v,f,J,W):
    return dict(attributes=dict(POSITION=acc(v@C/1000,'VEC3'),JOINTS_0=acc(J,'VEC4',True),
         WEIGHTS_0=acc(W,'VEC4')),indices=acc(f.flatten(),'SCALAR',True))
paint='--paint' in sys.argv
if paint:
    prims=[]
    d=np.load(out/'bound.npz')
    assert np.array_equal(T,d['tri']) and np.max(abs(V-d['v']*1000))<.001
    for part in ('body','head'):
        a=np.load(out/f'{part}_uv.npz')
        j=a['which']
        # Only split a vertex where its normal or its UV differs between corners.
        corners=np.column_stack([T[j].ravel(),d['normals'][j].reshape(-1,3),a['uv'].reshape(-1,2)])
        split,indices=np.unique(corners,axis=0,return_inverse=True)
        ids=split[:,0].astype(int)
        pr=primitive(d['v'][ids]*1000,indices,idx[ids],weights[ids])
        uv=split[:,4:6].copy()
        uv[:,1]=1-uv[:,1]
        pr['attributes'].update(NORMAL=acc(split[:,1:4]@C,'VEC3'),TEXCOORD_0=acc(uv,'VEC2'))
        prims.append(pr)
else:
    prims=[primitive(V,T,idx,weights)]
doc['meshes'].append(dict(name='FighterChain',primitives=prims))
for k,f in roles.items():
    X=m[k+'X']
    R=m[k+'R']
    clip=dict(name=k,samplers=[],channels=[])
    time=acc(timekeys(k),'SCALAR')
    for i in range(len(keys)):
        v,r=local(X,R,i)
        for path,val,typ in [('translation',v,'VEC3'),('rotation',quat(r),'VEC4')]:
            clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=i,path=path)))
            clip['samplers'].append(dict(input=time,output=acc(val,typ),interpolation='LINEAR'))
    doc['animations'].append(clip)
if paint:
    from export import embed
    embed(g,work)
    sys.exit(0)
g.write(work/'candidate.glb')
model=Model(Glb(work/'candidate.glb'))
for k in roles:
    v=np.load(out/(k+'_skin.npy'),mmap_mode='r')
    for f in [0,len(v)//2,-1]:
        world=model.world(model.sample(k,timekeys(k)[f]))
        q=list(model.skinned_positions(world))[0][0]
        allpoints=[q@C.T*1000]
        for name in props:
            a=world[keys.index(name)]
            allpoints.append((ref[name]@C@a[:3,:3].T+1000*a[:3,3])@C.T)
        assert np.max(abs(np.vstack(allpoints)-v[f]))<.03,k
