"""Refit the existing paired columns and release the two pinches at the lip commissures."""
from frozen import *
from scipy.optimize import minimize
out=out/'s4b'
job=w/'s4b'
for path in (job,out):path.mkdir(exist_ok=True)
grid=np.array(section['Cloak'])
outer,inner=grid
mm=1000*V
v=mm.copy()
n=N.copy()
atlas=np.load(w/'body_uv.npz')
cape=np.isin(T,grid).all(1)&np.isin(G,['Cloak','Lining','Rim'])
uv=np.zeros((*T.shape,2))
uv[atlas['which']]=atlas['uv']
def stretch(q,mask):
    p=q[T[mask]]
    edges=p[:,1:]-p[:,:1]
    a=uv[mask]
    sv=np.linalg.svd(np.linalg.inv(a[:,1:]-a[:,:1])@edges,compute_uv=False)
    r=sv[:,0]/sv[:,1]
    area=norm(np.cross(edges[:,0],edges[:,1]),axis=1)
    k=r.argsort()
    return float(r[k[np.searchsorted(np.cumsum(area[k]),area.sum()*.9)]])

# Cross sections facing the viewer. The first and last 35 mm double back inside the two outer rolls.
# Shoulders keep their original seating. The edge follows the hip before it fans out at the knee.
half=np.array([
[[190,76],[202,83],[193,98],[178,98],[161,111],[147,115],[122,118],[99,137],[69,133],[39,136],[5,153]],
[[218,72],[236,81],[231,102],[207,106],[196,132],[170,145],[138,140],[115,164],[78,164],[38,171],[1,189]],
[[225,56],[253,69],[241,101],[211,109],[200,144],[171,166],[146,157],[125,195],[83,189],[43,199],[0,235]],
[[310,47],[347,60],[336,103],[296,110],[282,181],[238,191],[174,178],[147,246],[104,229],[58,236],[0,287]]],float)
target=np.concatenate([half*[-1,1],half[:,-2::-1]],1)
target[:,11:]+=np.array([.22,.55,.8,1])[:,None,None]*np.array([[2,-2],[3,4],[2,4],[0,-3],[4,-1],[2,0],[0,4],[0,-3],[2,1],[4,0]])
active=outer[6:].ravel()
v[active,:2]=target.reshape(-1,2)
v[outer[-1],2]=[175,155,161,176,145,145,165,146,150,144,139,149,164,154,170,143,142,171,164,154,174]
v[outer[8],2]+=.22*(v[outer[9],2]-152)
target=v[active].copy()
# Fair both sides together. Penalise anisotropy of the map from the fixed UVs to the drape.
# For F with singular values a,b, tr(F F')/|a b| = a/b + b/a.
work=cape & np.isin(T,active).any(1)&(G=='Cloak')
t=T[work]
u=uv[work]*2048
inv=np.linalg.inv(u[:,1:]-u[:,:1])
def fit(x):
    delta=x.reshape(-1,3)-target
    v[active]=x.reshape(-1,3)
    p=v[t]
    f=inv@(p[:,1:]-p[:,:1])
    g=f@f.transpose(0,2,1)
    det=np.sqrt(np.linalg.det(g))
    ratio=np.trace(g,axis1=1,axis2=2)/det
    excess=np.maximum(0,ratio-1.17-1/1.17)
    jac=2*f/det[:,None,None]-ratio[:,None,None]*(np.linalg.inv(g)@f)
    grad=inv.transpose(0,2,1)@((160000*excess)[:,None,None]*jac)
    full=np.zeros_like(v)
    np.add.at(full,t[:,1:],grad)
    np.add.at(full,t[:,0],-grad.sum(1))
    return np.sum(delta**2)+80000*excess@excess,(2*delta+full[active]).ravel()
bounds=np.stack((target-14,target+14),-1)
for col,x in [(3,-295),(6,-176),(9,-58),(11,59),(14,177),(17,295)]:
    bounds[-21+col,0]=[x-.6,x+.6]
result=minimize(fit,target.ravel(),method='L-BFGS-B',jac=True,bounds=bounds.reshape(-1,2))
assert result.success
v[active]=result.x.reshape(-1,3)
for row,lining in zip(outer[6:],inner[6:]):
    # Use the bisector of the two fold tangents to keep the lining inside the turn.
    tangents=unit(np.diff(v[row,:2],axis=0))
    x,y=unit(np.vstack([tangents[0],tangents])+np.vstack([tangents,tangents[-1]])).T
    v[lining,:2]=v[row,:2]+6*np.c_[y,-x]
    v[lining,2]=v[row,2]+mm[lining,2]-mm[row,2]
# The tighter inner arcs have a separate, lower-density island.
active=inner[6:].ravel()
target=v[active].copy()
work=cape & np.isin(T,active).any(1)&(G=='Lining')
t=T[work]
u=uv[work]*1024
inv=np.linalg.inv(u[:,1:]-u[:,:1])
result=minimize(fit,target.ravel(),method='L-BFGS-B',jac=True,bounds=[(x-1.9,x+1.9) for x in target.ravel()])
assert result.success
v[active]=result.x.reshape(-1,3)
# Tuck the collar under the back of the hair through Cast and the prone turn.
v[grid[:,0],2]-=31
v[grid[:,0],1]+=8
tuck=np.clip((np.minimum(np.arange(21),np.arange(20,-1,-1))-4)/3,0,1)
v[grid[:,1],2]-=11*tuck
v[grid[:,1],1]+=2*tuck
for label in ['Cloak','Lining','Rim']:
    ids=np.isin(T,grid)
    sel=(G==label)[:,None]&ids
    n[sel]=normals(v,T,G)[sel]

def release_corner(side):
    # Local tangent chart along the smile. The pinched end fans out towards the cheek.
    axes=np.array([[.8*side,.6,0],[-.6*side,.8,0],[0,0,1.]])
    origin=np.array([22.*side,-93.,1486.])
    q=(mm-origin)@axes.T
    # Each ring used to terminate on essentially the same point. Open the fan in the
    # tangent plane and bring all four tips up to the continuous skin surface.
    tips={610:[-1.10,-.53,0],611:[.60,-.04,.02],620:[-.62,-.69,.58],
          621:[1.65,-.08,.04],630:[-.60,-.44,-.62],639:[-.39,-.91,1.32],
          640:[2.64,-.10,.05],649:[-.26,-.38,-1.25],658:[.12,-1.25,2.03],
          659:[3.74,-.08,.07],668:[.43,-.25,-2.05]}
    from scipy.spatial import cKDTree
    patch=cKDTree(mm).query(mm[list(tips)]*[side,1,1])[1]
    assert np.max(abs(mm[patch]-mm[list(tips)]*[side,1,1]))<.4
    v[patch]=np.array(list(tips.values()))@axes+origin
    # Ease the split normals back towards the cheek around the end of the lips.
    adj=np.unique(T[np.isin(T,patch).any(1)])
    blend=np.clip((side*v[adj,0]-15)/5,0,1)*np.clip((31-side*v[adj,0])/5,0,1)*np.clip((7-abs(v[adj,2]-1486))/3,0,1)
    amount=np.zeros(len(v))
    amount[adj]=blend
    nn=unit(np.array([.57*side,-.81,-.14]))
    m=np.isin(T,adj)
    n[m]=unit(n[m]+amount[T[m],None]*(nn-n[m]))
    area_faces=T[np.isin(T,patch).any(1)]
    a,b,c=v[area_faces].transpose(1,0,2)
    print('corner',side,len(patch),'mm',norm(v[patch]-mm[patch],axis=1).max(),'min dot',(unit(np.cross(b-a,c-a))@nn).min())
    assert np.min(unit(np.cross(b-a,c-a))@nn)>0
    return patch
corners=np.r_[release_corner(-1),release_corner(1)]
changed=np.r_[grid.ravel(),corners]
assert np.max(norm(v[corners]-mm[corners],axis=1))<=2
valleys=np.array([0,3,6,9,11,14,17,20])
crests=np.array([1,4,7,10,13,16,19])
def profile(row):
    x=v[row,:2]
    base=np.diff(x[valleys],axis=0)
    width=abs(base).max(1)
    depth=((x[crests]-x[valleys[:-1]])*unit(base)[:,::-1]*[-1,1]).sum(1)
    return width,depth
width,depth=profile(outer[-1])
waist=profile(outer[7])[1]
turn=np.abs(v[outer[-1,[1,19]],0]-v[outer[-1,[0,20]],0])
height=np.ptp(v[outer[-1],2])
summary=dict(hem_width=width.tolist(),hem_depth=depth.tolist(),waist_depth=waist.tolist(),turn=turn.tolist(),
             height=float(height),stretch_p90=stretch(v,cape),max_lip_mm=float(norm(v[corners]-mm[corners],axis=1).max()))
print(summary,flush=True)
(out/'shape.json').write_text(json.dumps(summary,indent=2))
assert width.min()>=60 and width.max()<=120 and depth.min()>=35 and depth.max()<=50
assert waist.min()>=15 and waist.max()<=20 and turn.min()>=30 and turn.max()<=40 and 20<=height<=40
assert stretch(v,cape)<1.25
assert np.array_equal(v[np.setdiff1d(np.arange(len(v)),changed)],mm[np.setdiff1d(np.arange(len(v)),changed)])
np.savez(job/'surface.npz',v=v/1000,normals=n,tag=G,tri=T,changed=changed,corners=corners)

# Re-evaluate only the edited bind points. Every joint retains the accepted transform track.
records={}
for key in roles:
    ref=np.load(w/(key+'_skin.npy'),mmap_mode='r')
    pts=ref.copy()
    delta=(v[changed]-mm[changed])/1000
    rot=(W[changed]@d[key+'R'].reshape(len(ref),len(H),9)).reshape(len(ref),len(changed),3,3)
    pts[:,changed]+=np.einsum('kvij,vj->kvi',rot,delta)
    hem=inner[-1]
    old=ref[:,hem,1].mean(1)
    new=pts[:,hem,1].mean(1)
    lo=float(pts[:,grid,2].min()*1000)
    print(key,'floor',round(lo,2),'hem',np.round([np.ptp(old)*1000,np.ptp(new)*1000],2))
    assert lo>=0
    assert abs(np.ptp(old)-np.ptp(new))<.1*np.ptp(old)+1e-6
    assert np.abs(np.diff(new)).sum()<=1.1*np.abs(np.diff(old)).sum()+1.e-5
    records[key]=dict(samples=len(ref),floor_mm=lo,hem_mm=float(np.ptp(new)*1000),before_mm=float(np.ptp(old)*1000))
    np.save(job/f'{key}_skin.npy',pts)
(out/'drape.json').write_text(json.dumps(records,indent=2))
