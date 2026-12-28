from pathlib import Path
from fk import G, np, json
from scipy.spatial.transform import Rotation as Rot
from scipy.interpolate import PchipInterpolator, CubicSpline
P=Path(__file__).resolve().parents[1]
W=P/'work'
R=P/'review/stop_a'
repo=P.parents[2]
src=repo/'assets_source/worlds/mm7/models'
model=P/'export/mm7_m302.glb'
club=src/'mm7_m302_club.glb'
def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)
X,Y,Z=np.eye(3)
def rx(a):return Rot.from_euler('x',a,degrees=True).as_matrix()
def ry(a):return Rot.from_euler('y',a,degrees=True).as_matrix()
def rz(a):return Rot.from_euler('z',a,degrees=True).as_matrix()
def swing(axis,v):
    a=unit(axis); b=unit(v)
    return Rot.from_quat([*np.cross(a,b),1+np.dot(a,b)]).as_matrix()
def blend(a,b,t):
    return a@Rot.from_rotvec(t*Rot.from_matrix(a.T@b).as_rotvec()).as_matrix()
def asset(path,level=0):
    g=G('',path)
    verts=[];faces=[];normals=[];cols=[];labels=[];joints=[];weights=[]
    for p in g.j['meshes'][level]['primitives']:
        a=p['attributes']
        faces.append(g.acc(p['indices']).reshape(-1,3).astype(int)+sum(map(len,verts)))
        v=g.acc(a['POSITION']); verts.append(v)
        normals.append(g.acc(a['NORMAL']) if 'NORMAL' in a else np.zeros_like(v))
        if 'JOINTS_0' in a:
            joints.append(g.acc(a['JOINTS_0']).astype(int));weights.append(g.acc(a['WEIGHTS_0']))
        mat=g.j['materials'][p.get('material',0)]
        cols.extend([mat['pbrMetallicRoughness'].get('baseColorFactor',[.4,.4,.4,1])[:3]]*len(v))
        labels.extend([mat['name']]*len(v))
    return g,np.vstack(verts),np.vstack(faces),np.vstack(normals),np.array(cols),np.array(labels),joints,weights
cg,cv,cf,cn,*_=asset(club)
def read(path=model,level=0):
    g,v,f,n,col,lab,j,w=asset(path,level)
    _,cv,cf,cn,*_=asset(club,level%4)
    sk=g.j['skins'][0]
    names=[g.n[i]['name'] for i in sk['joints']]
    ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    j=np.vstack(j); w=np.vstack(w)
    def pose(world):
        skin=np.array([world[k] for k in names])@ib
        M=np.einsum('vk,vkab->vab',w,skin[j,:,:])
        a=world['Sword']
        return np.vstack([np.einsum('vab,vb->va',M[:,:3],np.c_[v,np.ones(len(v))]),cv@a[:3,:3].T+a[:3,3]]),unit(np.vstack([np.einsum('vab,vb->va',M[:,:3,:3],n),cn@a[:3,:3].T]))
    return g,pose,np.vstack([f,cf+len(v)]),np.vstack([col,np.tile([.23,.155,.095],(len(cv),1))])
def turn(d,yaw,pitch):
    out=d.copy()
    half=blend(np.eye(3),ry(yaw)@rx(-pitch),.5)
    for k in ('B_Neck','B_Head'):
        m=np.eye(4);m[:3,:3]=half
        p=out[k][:3,3];m[:3,3]=p-half@p
        def apply(i):
            name=g.n[i]['name']
            out[name]=m@out[name]
            for j in g.n[i].get('children',[]):apply(j)
        apply(g.name[k])
    return out
