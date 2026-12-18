"""Cross sections of the skin in mm, before and after the cheek pass."""
import numpy as np,json
from pathlib import Path
from scipy.interpolate import PchipInterpolator as spline
P=Path(__file__).resolve().parents[1]
w=P/'work'
src=w/'before_s4b'
out=P/'review/s4c'
out.mkdir(exist_ok=True)
data=dict(np.load(src/'bound.npz'))
T,tags=data['tri'],data['tag']
V=data['v']*1000
face=T[np.isin(tags,['Face','Lip'])]
tissue=T[np.isin(tags,['Face','Neck'])]
def sections(tri,z):
    a=tri
    b=np.roll(tri,1,1)
    m=(a[:,:,2]<z)!=(b[:,:,2]<z)
    x,y=a[m],b[m]
    return (x+(y-x)*((z-x[:,2])/(y[:,2]-x[:,2]))[:,None]).reshape(-1,2,3)
def widths(tri,z):
    seg=sections(tri,z)
    q=seg.reshape(-1,3)
    front=q[:,1].min()
    vals=[]
    for d in [40,55,70]:
        a,b=seg.transpose(1,0,2)
        m=(a[:,1]<front+d)!=(b[:,1]<front+d)
        x,y=a[m],b[m]
        vals.append(max(abs(x[:,0]+(y[:,0]-x[:,0])*(front+d-x[:,1])/(y[:,1]-x[:,1])),default=0))
    return np.array([front,*vals,*q[q[:,0].argmax(),:2]])
def projected(q):
    x,y,z=q.T
    t=np.deg2rad(-3)
    return np.array([629+3.35*(np.cos(t)*x+np.sin(t)*(y+18)),43+3.35*(1649.7-z)]).T
def edges(tri,row,cut=1e3):
    q=sections(tri,1649.7-(row-43)/3.35).reshape(-1,3)
    x=projected(q[q[:,1]<cut])[:,0]
    return np.array([np.min(x),np.max(x)]) if len(x) else np.array([0,0])
dz=[20,30,40,45,50,55,60]
def scan(A):
    for i in [*dz,65,68,70]:
        print(i,widths(A[face],1490-i).round(1))
    for row in [467,640,680,720,740,750,765,780,790,805,815,820,824]:
        print(row,edges(A[face],row).round(),edges(A[face],row,-50).round(),edges(A[tissue],row).round())
def ease(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def sculpt():
    Q=V.copy()
    # Wider arcs on the lower three loops, rolling under the chin to meet the throat.
    # X and Z in mm on the positive half. Keep profile depths, central stations and neck.
    loops=[
    (295,[0,4.6,10.2,16.3,22.6,28.6,33.6,37.4,40.5,42.9,45.4,47.1,48.3,49.5,50.4],
         [1426.7,1426.83,1427.3,1428.3,1429.7,1431.5,1433.5,1435.2,1436.6,1438,1439,1440,1441,1442,1442.16]),
    (310,[0,4.8,10.4,16.6,23,29.8,34.4,37.3,39.5,41,43.4,44.9,46.6,48.6,51.2],
         [1419.7,1419.85,1420.3,1421.5,1423.25,1426.2,1429.3,1431,1432.6,1433.5,1434.7,1435.8,1436.8,1437.6,1437.17]),
    (325,[0,5,10.2,16,22,28.4,32.7,35.6,37.6,38.6,39.7,40.55,42.7],
         [1416.5,1416.68,1417.24,1418.48,1420.4,1423.2,1426.1,1428.1,1429.8,1430.8,1431.7,1432.55,1433.7]),
    (340,[0,4.3,9,13.8,19.1,24.6,29.7,33,35.3,36.5,37.85,38.65,41.5],
         [1417.7,1417.85,1418.33,1419.38,1420.9,1423.1,1425.6,1427.2,1428.25,1428.7,1429.24,1429.58,1430.87])]
    from scipy.spatial import cKDTree
    tree=cKDTree(V)
    # Bring the forward 55 mm of each cheek out, with a round return to the ear.
    for k in np.unique(face):
        x,y,z=V[k]
        if z<1441 or z>=1503 or abs(x)<20 or y>=-22:continue
        if not (tags[(T==k).any(1)]=='Face').all():continue
        dx=spline([1440,1445,1450,1460,1470,1478,1490,1503],[6.7,7.1,8.10,7.8,6.45,4.8,2,0])(z)
        f=spline([-115,-103,-95,-84,-70,-55,-41,-22],[0,.47,.73,.92,1,.78,.42,0])(max(y,-115))
        dx*=1-.4*ease((y+85)/26)*np.exp(-((z-1472)/11)**2)
        Q[k,0]+=np.sign(x)*dx*f*ease((abs(x)-20)/18)
    # Keep the lateral cheek round as it recedes from the 70 mm cut towards the ear.
    for k in np.unique(face):
        x,y,z=V[k]
        if not (1441<z<1496 and -78<y<-12 and (tags[(T==k).any(1)]=='Face').all()):continue
        side=spline([1441,1445,1450,1455,1460,1466,1472,1480,1496],
                    [49.5,52.3,55.6,58.25,61,62,62.15,65,69.5])(z)
        target=side-.0033*(y+36)**2
        weight=ease((y+78)/21)*ease((-y-12)/17)*ease((z-1441)/6)*ease((1496-z)/12)
        Q[k,0]+=np.sign(x)*(target-abs(Q[k,0]))*weight
    for start,xs,zs in loops:
        for i,(x,z) in enumerate(zip(xs,zs)):
            if i==0:continue
            a=start+i
            err,b=tree.query(V[a]*[-1,1,1])
            assert err<.01
            Q[a,[0,2]]=x,z
            Q[b,[0,2]]=-x,z
    # Recess the strip between cheek and throat. Keep the rear edge on the neck column.
    for k,target in [(291,50.4),(292,50.7),(293,50.35),(306,47.9),(307,47.8),
                     (308,47.95),(321,45.55),(322,45.35),(323,46.95),(337,41.36),(352,40.08)]:
        err,j=tree.query(V[k]*[-1,1,1])
        assert err<.01
        Q[k,0],Q[j,0]=target,-target
    return (Q*.001).astype('f').astype(float)*1000

def jawline(Q):
    from scipy.spatial import cKDTree
    # Master traced against the shadow edge at 1:1, on each side including the tangent at the chin.
    anchors=np.array([[433,675],[454,721],[495,761],[539,791],[595,816],[641,824],
                      [686,819],[728,801],[773,770],[804,732],[829,684]])
    ref=spline(anchors[:,0],anchors[:,1])
    x=np.arange(433,829,.1)
    target=np.c_[x,ref(x)]
    rows=np.r_[np.arange(700,820,.20),np.arange(820,824.23,.01)]
    # First return into the throat, stopping at the face boundary if there is no undercut.
    line=[]
    for r in rows:
        seg=sections(Q[face],1649.7-(r-43)/3.35)
        q=seg.reshape(-1,3)
        if not len(q): continue
        p=projected(q)
        for side in (-1,1):
            order=np.argsort(q[:,1])
            ids=order[(side*q[order,0]>0)]
            cand=ids[side*(p[ids,0]-641)>np.max(side*(p[:,0]-641))-24]
            if not len(cand):continue
            u=p[cand,0]*side
            turns=np.flatnonzero(np.diff(u)<-.01)
            j=turns[0] if len(turns) else np.argmax(u)
            line.append(p[cand[j]])
    line=np.array(line)
    def worst(a,b):
        near=a[a[:,1]>=720]
        dist=cKDTree(b).query(near)[0]
        print(near[np.argmax(dist)],max(dist))
        return float(max(dist))
    return max(worst(line,target),worst(target,line))
def outline(Q):
    rows=np.arange(530,825,.5)
    shifts=np.array([(edges(Q[tissue],r)-edges(V[tissue],r))/3.35 for r in rows])
    print("06 largest moves",shifts.min(0),shifts.max(0),rows[np.abs(shifts).argmax(0)])
    return abs(shifts).max()
def unit(p):
    return p/np.maximum(np.linalg.norm(p,axis=-1,keepdims=True),1.e-12)
def normals(q):
    from scipy.spatial.distance import cdist
    a,b,c=q[T].transpose(1,0,2)
    fac=unit(np.cross(b-a,c-a))
    n=np.zeros_like(V)
    for i in range(3):
        at,j,k=np.roll(T,i,axis=1).T
        angle=np.arccos(((unit(q[j]-q[at])*unit(q[k]-q[at])).sum(1)).clip(-1,1))
        np.add.at(n,at,fac*angle[:,None])
    n=unit(n)
    skin=np.unique(tissue)
    x,y,z=V.T
    mask=(z>=1398)&(z<1517)&(y<7)&np.isin(np.arange(len(V)),skin)
    x=abs(x)
    w=ease((1515-z)/20)*ease((-y+5)/23)*ease((z-1405)/12)
    w*=np.maximum(ease((x-19)/15),ease((1449-z)/15))
    w[~mask]=0
    w[np.unique(T[~np.isin(tags,['Face','Neck'])])]=0
    ids=np.where(w>0)[0]
    # Even falloff in millimetres across changing cheek loop density.
    radius=np.interp(q[ids,2],[1416,1436,1456,1496],[6,9,13,12])
    smooth=unit(np.exp(-.5*(cdist(q[ids],q[mask])/radius[:,None])**2)@n[mask])
    n[ids]=unit(.09*n[ids]+.91*smooth)
    orig=data['normals'].copy()
    blend=w[T,None]
    return np.where(blend>0,unit(orig*(1-blend)+n[T]*blend),orig)
def save(q):
    moved=np.any(V!=q,1)
    assert set(tags[moved[T].any(1)])<=set(['Face','Neck'])
    print('Shifted',moved.sum(),'vertices',np.linalg.norm(q-V,axis=1).max())
    new=normals(q)
    np.savez(w/'bound.npz',**dict(data,v=(q*.001).astype('f').astype(float),normals=new))
    atlas=dict(np.load(src/'head_uv.npz'))
    np.savez(w/'head_uv.npz',**dict(atlas,positions=q[T[atlas['which']]]*.001))
    np.savez(w/'surface.npz',**dict(dict(np.load(src/'surface.npz')),v=(q*.001).astype('f'),normals=new))
if __name__=='__main__':
    Q=sculpt()
    table=np.array([widths(Q[face],1490-i)[1:4] for i in dz])
    lo=np.array([[52,59,59],[50,56,56],[48,52,52],[46,50,50],[44,47,47],[42,44,44],[38,40,40]])
    assert np.all(table>=lo-2) and np.all(table<=lo+[2,4,4]),table
    shift,curve=outline(Q),jawline(Q)
    assert shift<=2 and curve<=10
    assert np.array_equal(Q[:,1],V[:,1]) and Q[325,2]==V[325,2]
    stats=dict(dz=dz,widths=table.tolist(),old=[widths(V[face],1490-i)[1:4].tolist() for i in dz],
               outline_mm=shift,jaw_px=curve)
    (out/'jaw.json').write_text(json.dumps(stats,indent=2))
    print(table)
    save(Q)
