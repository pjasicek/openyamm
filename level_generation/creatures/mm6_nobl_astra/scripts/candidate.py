"""LOD0 review candidate. Keep the equipped sword external to the skinned mesh."""
from actions import *
import sys
from materials import paint,uv_for
painted='paint' in sys.argv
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
    pos,D=local(heads[None]/1000,np.tile(I,(1,len(keys),1,1)),i)
    item=dict(name=k,translation=pos[0].tolist(),rotation=quat(D)[0].tolist())
    doc['nodes'].append(item)
    if parent[i]>=0:doc['nodes'][parent[i]].setdefault('children',[]).append(i)
    a=np.eye(4)
    a[:3,:3]=axes[i].T@C
    a[:3,3]=-axes[i].T@heads[i]/1000
    ibm.append(a.T)
doc['skins'].append(dict(inverseBindMatrices=acc(ibm,'MAT4'),joints=list(range(len(keys))),skeleton=0))
doc['nodes'].append(dict(name='Swordsman',mesh=0,skin=0))
def primitive(v,f,J,W):
    return dict(attributes=dict(POSITION=acc(v@C/1000,'VEC3'),JOINTS_0=acc(J,'VEC4',True),
         WEIGHTS_0=acc(W,'VEC4')),indices=acc(f.flatten(),'SCALAR',True))

prims=[]
doc['materials']=[]
head=(T[:,0]<s['chest'][0][0])|((T[:,0]>=s['collar'][0])&(T[:,0]<s['collar'][1]))
if painted:head=np.load(W/'bound.npz')['head']
for i,chosen in enumerate((~head,head)):
    corners=np.column_stack([T[chosen].ravel(),bindNormals[chosen].reshape(-1,3)])
    if painted:corners=np.column_stack([corners,uv_for(('body','head')[i])])
    split,indices=np.unique(corners,axis=0,return_inverse=True)
    mask=split[:,0].astype(int)
    pr=primitive(V[mask],indices,idx[mask],wg[mask])
    pr['attributes']['NORMAL']=acc(unit(split[:,1:4])@C,'VEC3')
    if painted:pr['attributes']['TEXCOORD_0']=acc(split[:,4:],'VEC2')
    doc['materials'].append(dict(name=('Tunic','Head')[i],pbrMetallicRoughness=dict(
        baseColorFactor=[.57,.54,.49,1],metallicFactor=0,roughnessFactor=.80)))
    pr['material']=i
    prims.append(pr)
doc['meshes'].append(dict(name='Swordsman',primitives=prims))
for k in durations:
    a=np.load(W/f'{k}.npz')
    X=a['x']*.001
    R=a['r']
    clip=dict(name=k,samplers=[],channels=[])
    time=acc(a['t'],'SCALAR')
    for i in range(len(keys)):
        v,r=local(X,R,i)
        for path,val,typ in [('translation',v,'VEC3'),('rotation',quat(r),'VEC4')]:
            clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=i,path=path)))
            clip['samplers'].append(dict(input=time,output=acc(val,typ),interpolation='LINEAR'))
    doc['animations'].append(clip)
np.savez(W/'sword_bind.npz',keys=keys,socket=socket,anchor=anchor)
if painted:paint(g,['body','head'])
if 'runtime' in sys.argv:
    g.write(W/'paint.glb')
    sys.exit()
g.write(W/'candidate.glb')
print(len(doc['animations']),len(keys))
# Separate attachment. Coordinates are already in the installed grip frame.
g=Glb.__new__(Glb)
g.bin=bytearray()
doc=g.json=dict(asset={'version':'2.0'},scene=0,scenes=[{'nodes':[0]}],nodes=[dict(name='Sword',mesh=0)],
                meshes=[],buffers=[dict(byteLength=0)])
normal=blade['n'].copy()
v=blade['v'][blade['tri']]
pommel=v[:,:,1].max(1)<-82.5
normal[pommel]=unit((v[pommel]+[0,105,0])*[1,1.08,1])
corners=np.column_stack([blade['tri'].ravel(),normal.reshape(-1,3)])
if painted:corners=np.column_stack([corners,uv_for('sword')])
split,index=np.unique(corners,axis=0,return_inverse=True)
points=blade['v'][split[:,0].astype(int)]/1000
pr=dict(attributes=dict(POSITION=acc(points,'VEC3'),NORMAL=acc(unit(split[:,1:4]),'VEC3')),
        indices=acc(index.ravel(),'SCALAR',True))
doc['meshes'].append(dict(name='Sword',primitives=[pr]))
if painted:
    pr['attributes']['TEXCOORD_0']=acc(split[:,4:],'VEC2')
    paint(g,['sword'])
g.write(W/'candidate_sword.glb')
assert np.max(abs(Glb(W/'candidate_sword.glb').accessor(0)-points))<.000001
