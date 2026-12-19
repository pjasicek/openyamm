"""Fit a relaxed, partly flexed bind between the furthest wrist targets.

Each section has rigid weights. Fit relative ring frames to the range of edge
lengths the moving elbow needs, leaving the skin, fingers and keyed poses intact.
"""
from motion import *
from scipy.optimize import least_squares
rest=np.load(work/'surface.npz')['v']
e=T[(T.max(1)>=4770)&~np.isin(tags,['Nail','Hand'])]
a,b=np.unique(np.sort(np.vstack([e[:,p] for p in ([0,1],[0,2],[1,2])]),1),axis=0).T
lengths=[]
for k in roles:
    v=np.load(work/(k+'_skin.npy'),mmap_mode='r')
    lengths.extend(np.linalg.norm(v[:,a]-v[:,b],axis=-1))
lengths=np.array(lengths)
X=heads.copy()
R=np.tile(I,(len(X),1,1))
for side in (0,1):
    group=limbs[side]
    for j,i in enumerate(group):
        R[i]=mats[15*side+j if j<15 else 30+side,:3,:3].T
        X[i]=rest[idx[:,0]==i].mean(0) if j<15 else [459.6*(1-2*side),-31,939]
    for j,i in enumerate(group):
        if j==0 or j>=12:continue
        ids=(idx[b,0]==i)&(idx[a,0]!=i)
        if not ids.any():continue
        aa,bb=a[ids],b[ids]
        lo=lengths[:,ids].max(0)*.636
        axis=unit(rest[idx[:,0]==i].mean(0)-rest[idx[:,0]==group[j-1]].mean(0))
        anchor=mv(R[idx[aa,0]],V[aa]-heads[idx[aa,0]])+X[idx[aa,0]]
        src=(V[bb]-heads[i])@R[i].T
        def error(q):
            span=src@rot(q[3:]).T+X[i]+q[:3]-anchor
            gap=np.linalg.norm(span,axis=1)-lo
            return np.r_[np.minimum(0,gap)*15,
                         np.minimum(0,(span-(rest[bb]-rest[aa]))@axis+2)*3,
                         q[:3],np.cross(q[:3],axis)*1.2,q[3:]*48]
        q=least_squares(error,np.zeros(6),max_nfev=40).x
        X[group[j:]]+=q[:3]
        R[i]=rot(q[3:])@R[i]
    if side:
        # Match the two closed ends on the same axial bearing as the poses.
        i,j=group[8:10]
        d=R[i]@f[side][8,:,2]
        k,bend=arc(R[j]@f[side][9,:,2],d)
        pivot=X[j].copy()
        align=spin(k,bend)
        for k in group[9:]:
            X[k]=X[i]+.25*d+align@(X[k]-pivot)
            R[k]=align@R[k]
    # Let the upper arm hang forward from the lowered contact rail.
    X[group]+=[72*(1-2*side),-36,-105]
    for i in [sockets[side]]+sum(chain[side*5:side*5+5],[]):
        j=parent[i]
        R[i]=R[j]
        X[i]=X[j]+R[j]@(heads[i]-heads[j])
attach(X,R)
v=skin(X,R)
ratios=lengths/np.linalg.norm(v[a]-v[b],axis=1)
print('flex bind p99',np.percentile(ratios,99,axis=1).max(),ratios.max(),X[hands],X[staff])
np.save(work/'Rest_neutral.npy',v[None])
np.save(work/'Rest_stick.npy',stick(X,R)[None])
assert np.percentile(ratios,99,axis=1).max()<=2
out=dict(np.load(work/'motion.npz'))
out.update(v=v/1000,h=X/1000,basis=R@axes)
for k in roles:out[k+'R']=out[k+'R']@trans(R)
np.savez(work/'actions.npz',**out)
