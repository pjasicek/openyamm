"""Second review: the hair of the corpse was a slab with a strip that curled to the floor. Finds one turn and one move for each of the seven hair bones in the last pose of Death,
so that the outer side of the mane lies on the floor, the falls are flat and spread to both sides and no edge is stretched. Writes work/claude/dead_hair.json, read by motion.py."""
import json,os
from motion import *
from scipy.optimize import least_squares
out=W/'dead_hair.json'
if out.exists(): out.unlink()
R,pos,_=make('Death'); R,pos=R[-1],pos[-1]; L=A(labels); m=np.flatnonzero(L=='Mane')[:23*20]; v=verts[m]; w=skin[m]; B=[k for k in names if k.startswith('Hair')]; bi=[names.index(k) for k in B]
base=np.einsum('jab,vjb->vja',R,v[:,None]-rest[None])+pos; row,col=np.divmod(np.arange(len(m)),20); rest_w=w.copy(); rest_w[:,bi]=0
T=tri[np.isin(L[tri],['Mane']).all(1)]; e=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); e=np.unique(e,axis=0)-m[0]; e=e[(e<len(m)).all(1)]; e=e[(col[e]!=19).all(1)]; l0=norm(v[e[:,0]]-v[e[:,1]],axis=1); side=np.sign(v[:,0])
hR=R[names.index(H)]; p0={k:pos[names.index(H)]+hR@(rest[k]-rest[names.index(H)]) for k in bi};       # third review: starts from the hair as it hangs from the head, not from the drawn offsets
rigid=(v-rest[names.index(H)])@hR.T+pos[names.index(H)]; piv={k:(w[:,k:k+1]*rigid).sum(0)/w[:,k].sum() for k in bi}
fixed=np.einsum('vj,vja->va',rest_w,base); scale=np.tile([40.]*3,1)
def place(x):
    x=x.reshape(-1,6); y=fixed.copy()
    for n,k in enumerate(bi): r=Rotation.from_rotvec(x[n,:3]).as_matrix(); y+=w[:,k:k+1]*((rigid-piv[k])@r.T+piv[k]+x[n,3:]*100)
    return y
floor=0.
allx=np.einsum('vj,vja->va',skin,np.einsum('jab,vjb->vja',R,verts[:,None]-rest[None])+pos); floor=allx[np.setdiff1d(np.arange(len(verts)),m[w[:,bi].sum(1)>.02]),1].min(); print('floor',floor,'hair from',place(np.zeros(6*len(B)))[:,1].min())
fall=(row>=16); outer=(col>=5)&(col<=13)&(row>=11); edge=((col<=2)|(col>=16))&(col!=19)&(row>=17)
# Third review: the ends lie sideways on the floor in the gap between the head and the shoulders, nothing stands up beside the neck, nothing goes through the body.
import importlib.util
spec=importlib.util.spec_from_file_location('raster',W/'fast.py'); fast=importlib.util.module_from_spec(spec); spec.loader.exec_module(fast)
T0=A(tri); sf=T0[np.isin(L[T0],['Chest','Suit','Neck','Skull','RArm','LArm']).all(1)]; c_=allx[sf].mean(1); sf=sf[norm(c_-allx[m].mean(0),axis=1)<330]; use_,inv_=np.unique(sf,return_inverse=True); bf=inv_.reshape(-1,3); body=allx[use_]*.001
late=np.flatnonzero(row>=13); front=((col<=3)|(col>=15))&(col!=19)&(row>=14); mid=allx[np.flatnonzero(L=='Chest')]; shoulder=mid[:,2].min()
y0=place(np.zeros(6*len(B))); X0=y0[:,0]
def miss(x):
    y=place(x); h=y[:,1]-floor; l=norm(y[e[:,0]]-y[e[:,1]],axis=1)/l0; d,_=fast.nearest(y[late]*.001,body,bf,.05)
    want=side*(np.interp(row,[16,22],[0,SPREAD])*np.minimum(1,abs(v[:,0])/30))
    return np.r_[np.minimum(0,h-2)*3.,(h[outer]-6)*.08,np.maximum(0,h[fall]-np.interp(row[fall],[16,22],[34,9]))*np.where(((col<=3)|(col>=15))[fall],0,.22),np.maximum(0,h[front]-np.interp(row[front],[14,16,18,20,22],[125,95,55,24,9]))*.16,np.maximum(0,l-1.25)*22,np.minimum(0,l-.6)*7,(y[fall,0]-(X0[fall]+want[fall]))*.05,np.minimum(0,d*1000-1)*.22*np.clip((h[late]-18)/15,0,1),(x.reshape(-1,6)[:,:3]*[TURN*3,TURN*2,TURN*.4]).ravel(),(np.diff(x[:36].reshape(2,3,6)[...,:3],axis=1)*TURN*.7).ravel(),x*.7]        # hair under the shoulders is simply under him
SPREAD=45.; TURN=float(os.environ.get('TURN','9'))
def start(n):
    r=np.random.default_rng(n); return least_squares(miss,r.normal(0,.0 if n==0 else .22,6*len(B)),max_nfev=70)
from multiprocessing import get_context
with get_context('fork').Pool(8) as P_: runs=P_.map(start,range(24),1)
print('cost of the starts',sorted(round(q_.cost) for q_ in runs)); q=min(runs,key=lambda q_:q_.cost); y=place(q.x); l=norm(y[e[:,0]]-y[e[:,1]],axis=1)/l0; h=y[:,1]-floor; d=fast.nearest(y[late]*.001,body,bf,.05)[0]*1000
print('cost',round(q.cost),'lowest',h.min().round(1),'outer side over the floor',h[outer].mean().round(1),h[outer].max().round(1),'falls',h[fall].mean().round(1),h[fall].max().round(1),'front edge',h[front].max().round(1),'in the body',(-d).max().round(1),'stretch',l.max().round(2),'width of the ends',np.ptp(y[row==22,0]).round())
res={}
for n,k in enumerate(bi):
    a_=q.x.reshape(-1,6)[n]; Rt=Rotation.from_rotvec(a_[:3]).as_matrix()@hR; pt=Rotation.from_rotvec(a_[:3]).as_matrix()@(p0[k]-piv[k])+piv[k]+a_[3:]*100; res[names[k]]=(Rotation.from_matrix(hR.T@Rt).as_rotvec().tolist(),(hR.T@(pt-pos[names.index(H)])).tolist()); print(names[k],'turn',np.degrees(a_[:3]).round().tolist(),'move',(a_[3:]*100).round().tolist())
out.write_text(json.dumps(res))
