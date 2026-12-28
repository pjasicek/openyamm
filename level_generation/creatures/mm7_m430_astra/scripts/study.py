"""Uncorrected donor auditions on the exported body. Aim along each segment without borrowing wrist roll."""
from boards import *
from motion import rest,parent,donors
from scipy.interpolate import CubicSpline
assert names==list(__import__('motion').bones)
def aim(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b)
    v=np.cross(a,b)
    return Rotation.from_quat([*v,1+a@b]).as_matrix()
def test(key,u):
    a=donors[key]
    q=CubicSpline(a[:,0],a[:,1:])(u).reshape(9,3)
    v=rest.copy()
    R=[];H=np.tile(np.eye(4),(len(v),1,1))
    v[0]=q[0]
    for i,k in enumerate(names):
        j=parent[i];r=R[j] if j>=0 else np.eye(3)
        if i:v[i]=v[j]+r@(rest[i]-rest[j])
        if k.startswith('Skirt'):
            v[i]=rest[i]+(q[0]-rest[0])*(rest[i,2]/1.04)
            r=np.eye(3)
        if k.startswith('B_Spine'):r=aim([0,0,1],q[2]-q[0])
        if k.startswith(('B_R_','B_L_')):
            n=3 if k.startswith('B_R') else 6
            if k.endswith('UpperArm'):r=aim([0,0,-1],q[n+1]-q[n])
            if k.endswith('Forearm'):r=aim([0,-1,0],q[n+2]-q[n+1])
        if k.startswith('Shreds'):r=np.eye(3)
        R.append(r)
        H[i,:3,:3]=r@C;H[i,:3,3]=v[i]-r@rest[i]
    bodyx=np.einsum('vk,vkij,vj->vi',weights,H[joints],points[:gear])
    d=names.index('Dagger')
    return np.vstack([bodyx[:,:3],points[gear:,:3]@C.T@R[d].T+v[d]])
for keys,title in [('FLGW','gait'),('ABCDEO','stab'),('SHIJKZ','other')]:
    rows=[]
    for k in keys:
        samples=np.linspace(0,1,7)
        xs=[test(k,u) for u in samples]
        for a in [0,-90]:
            rows.append([cap(pic(x,a,0,(0,0,.96),2.52,320),f'{k}    {u:.2f}    {a}°') for x,u in zip(xs,samples)])
    tile(rows,'fit_'+title)
