"""Scratch, LOD0-only test fixtures for the house audits. Metres, glTF axes."""
from bind import *
from company import Glb,Model
import sys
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
    item=dict(name=name(k),translation=pos[0].tolist(),rotation=quat(R)[0].tolist())
    doc['nodes'].append(item)
    if parent[i]>=0:doc['nodes'][parent[i]].setdefault('children',[]).append(i)
    a=np.eye(4)
    a[:3,:3]=axes[i].T@C
    a[:3,3]=-axes[i].T@heads[i]/1000
    ibm.append(a.T)
doc['skins'].append(dict(inverseBindMatrices=acc(ibm,'MAT4'),joints=list(range(len(keys))),skeleton=0))
doc['nodes'].append(dict(name='M372',mesh=0,skin=0))
# Preserve split normals. Grayscale material values in the colour channel are only review clay.
corner=np.c_[T.ravel(),N.reshape(-1,3).round(5),np.repeat(tone,3)]
corners,indices=np.unique(corner,axis=0,return_inverse=True)
j=corners[:,0].astype(int)
normal=unit(corners[:,1:4])@C
color=np.tile(corners[:,4,None],(1,3))
attrs=dict(POSITION=acc(V[j]@C/1000,'VEC3'),NORMAL=acc(normal,'VEC3'),COLOR_0=acc(color,'VEC3'),
           JOINTS_0=acc(idx[j],'VEC4',True),WEIGHTS_0=acc(weights[j],'VEC4'))
doc['meshes'].append(dict(name='M372',primitives=[dict(attributes=attrs,indices=acc(indices.ravel(),'SCALAR',True))]))
for k,f in roles.items():
    X=m[k+'X']
    R=m[k+'R']
    clip=dict(name=k,samplers=[],channels=[])
    times=np.arange(len(X))/30
    if k=='Hit':times[-1]=.875
    time=acc(times,'SCALAR')
    for i in range(len(keys)):
        v,r=local(X,R,i)
        for path,val,typ in [('translation',v,'VEC3'),('rotation',quat(r),'VEC4')]:
            clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=i,path=path)))
            clip['samplers'].append(dict(input=time,output=acc(val,typ),interpolation='LINEAR'))
    doc['animations'].append(clip)
dest=clay_path
dest.parent.mkdir(exist_ok=True)
g.write(dest)
model=Model(Glb(dest))
for k,f in roles.items():
    world=model.world(model.sample(k,(f//2)/30))
    (q,_),=model.skinned_positions(world)
    expected=skin(m[k+'X'][f//2]*1000,m[k+'R'][f//2])
    assert np.max(abs(1000*q@C.T-expected[j]))<.03,k
np.save(work/'corner_indices.npy',j)
print(dest)
