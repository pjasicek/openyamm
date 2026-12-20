"""Scratch, LOD0-only test fixtures for the house audits. Metres, glTF axes."""
from performance import *
from gate import moved_normals
def trans(a):return a.swapaxes(-1,-2)
def mv(a,b):return (a@b[...,None])[...,0]
def dot(a,b):return (a*b).sum(-1)
clips={}
for role in roles:
    d=np.load(work/(role+'.npz'))
    clips[role+'X']=d['x']/1000
    clips[role+'R']=d['r']@trans(Qbind)
np.savez(work/'actions.npz',names=keys,parent=parent,h=Hbind/1000,basis=Qbind@axes,weights=W,v=bind/1000,
         tail_normals=moved_normals(bind/1000,tags=='Tail'),**clips)
m=np.load(work/'actions.npz')
V,heads,axes=m['v']*1000,m['h']*1000,m['basis']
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
    q=Rot.from_matrix(a).as_quat()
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
doc['nodes'].append(dict(name='Mep',mesh=0,skin=0))
def primitive(v,f,J,W):
    return dict(attributes=dict(POSITION=acc(v@C/1000,'VEC3'),JOINTS_0=acc(J,'VEC4',True),
         WEIGHTS_0=acc(W,'VEC4')),indices=acc(f.flatten(),'SCALAR',True))
prims=[primitive(V,T,idx,weights)] if __name__=="__main__" else []
doc['meshes'].append(dict(name='Mep',primitives=prims))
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
if __name__=="__main__":
    g.write(work/'candidate.glb')
    model=Model(Glb(work/'candidate.glb'))
    for k,f in roles.items():
        world=model.world(model.sample(k,f/60))
        (q,_),=model.skinned_positions(world)
        expected=np.load(work/(k+'_skin.npy'),mmap_mode='r')[f]
        assert np.max(abs(1000*q@C.T-expected))<.03,k
