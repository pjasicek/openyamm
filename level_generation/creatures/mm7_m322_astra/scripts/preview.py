"""Store the measured FHP frames (incl. Sword), per-corner clay normals and neutral study tones."""
from motion import *
data=np.load(W/'motion.npz')
g=Glb.__new__(Glb)
g.bin=bytearray()
doc=g.json=dict(asset={'version':'2.0'},scene=0,scenes=[{'nodes':[0,len(keys)]}],nodes=[],meshes=[],skins=[],
                buffers=[dict(byteLength=0)],animations=[])
def acc(q,typ,integer=False):
    if not integer:return g.append_accessor(q,typ)
    q=np.ascontiguousarray(q,dtype='<u2')
    g.bin+=bytes(-len(g.bin)%4)
    views=doc['bufferViews']
    views.append(dict(buffer=0,byteOffset=len(g.bin),byteLength=q.nbytes))
    g.bin+=q.tobytes()
    doc['accessors'].append(dict(bufferView=len(views)-1,componentType=5123,count=len(q),type=typ))
    doc['buffers'][0]['byteLength']=len(g.bin)
    return len(doc['accessors'])-1
def quat(a):
    q=Rotation.from_matrix(a).as_quat()
    q[1:]*=np.cumprod(np.where(dot(q[:-1],q[1:])<0,-1.,1.))[:,None]
    return q
ibm=[]
for i,k in enumerate(keys):
    p=par[i]
    pre=conv.T if p<0 else frames[p].T
    pos=pre@(heads[i]-(heads[p] if p>=0 else 0))/1000
    doc['nodes'].append(dict(name=k,translation=pos.tolist(),rotation=quat((pre@frames[i])[None])[0].tolist()))
    if p>=0:doc['nodes'][p].setdefault('children',[]).append(i)
    a=np.eye(4)
    a[:3,:3]=frames[i].T@conv
    a[:3,3]=-frames[i].T@heads[i]/1000
    ibm.append(a.T)
doc['skins'].append(dict(inverseBindMatrices=acc(ibm,'MAT4'),joints=list(range(len(keys))),skeleton=0))
doc['nodes'].append(dict(name='Elf',mesh=0,skin=0))
corner=N.astype(float).copy()
corner[hand]=normals(v,ht)
np.save(W/'corner.npy',corner)
table=np.c_[T.ravel(),corner.reshape(-1,3),tone.repeat(3)]
table,indices=np.unique(table,axis=0,return_inverse=True)
j=table[:,0].astype(int)
color=table[:,4:]*[1.,.959,.924]
attrs=dict(POSITION=acc(v[j]@conv/1000,'VEC3'),NORMAL=acc(unit(table[:,1:4])@conv,'VEC3'),
           COLOR_0=acc(color,'VEC3'),JOINTS_0=acc(idx[j],'VEC4',True),WEIGHTS_0=acc(wt[j],'VEC4'))
doc['materials']=[dict(name='Clay',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.84))]
doc['meshes'].append(dict(name='Elf',primitives=[dict(attributes=attrs,indices=acc(indices.ravel(),'SCALAR',True),material=0)]))
for k,(_,n) in roles.items():
    x=data[k+'X']
    r=data[k+'R']
    clip=dict(name=k,samplers=[],channels=[])
    time=acc(np.arange(n+1)/30,'SCALAR')
    for i,p in enumerate(par):
        pre=conv.T if p<0 else frames[p].T@r[:,p].transpose(0,2,1)
        turn=quat(pre@r[:,i]@frames[i])
        tracks=[]
        if p<0:tracks.append(('translation',x[:,i]@conv,'VEC3'))
        else:assert np.max(abs(x[:,i]-x[:,p]-r[:,p]@(heads[i]-heads[p])/1000))<1e-6
        if np.max(abs(turn-turn[0]))>1e-7 or abs(turn[0]@doc['nodes'][i]['rotation'])<1-1.e-10:
            tracks.append(('rotation',turn,'VEC4'))
        for path,val,typ in tracks:
            clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=i,path=path)))
            clip['samplers'].append(dict(input=time,output=acc(val,typ),interpolation='LINEAR'))
    doc['animations'].append(clip)
target.parent.mkdir(exist_ok=True)
g.write(target)
model=Model(Glb(target))
for k,(_,n) in roles.items():
    world=model.world(model.sample(k,(n//2)/30))
    (q,tri),=model.skinned_positions(world)
    expected=skin(data[k+'R'][n//2],data[k+'X'][n//2]*1000)
    assert np.max(abs(1000*q@conv.T-expected[j]))<.01,k
    assert np.array_equal(j[tri],T)
print(target,len(j),len(T))
