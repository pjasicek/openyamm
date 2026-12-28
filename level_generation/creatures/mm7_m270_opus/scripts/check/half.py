import sys; sys.argv=sys.argv[:1]; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus/scripts')
import numpy as np, stretch as S
from scipy.spatial.transform import Rotation as Ro
c=dict(np.load(S.P/'work/clips.npz')); par=np.load(S.P/'work/rig.npz')['parent'].astype(int)
def loc(R,p):
    lr,lp=R.copy(),p.copy()
    for j in range(R.shape[1]):
        if par[j]>=0: k=par[j]; lr[:,j]=np.einsum('fba,fbc->fac',R[:,k],R[:,j]); lp[:,j]=np.einsum('fba,fb->fa',R[:,k],p[:,j]-p[:,k])
    return lr,lp
S.c={}
for cl in ('Jog','Walking','Attack','Death','Hit'):
    lr,lp=loc(c[cl+'|R'],c[cl+'|p']); n=len(lr); a=Ro.from_matrix(lr[:-1].reshape(-1,3,3)); d=(a.inv()*Ro.from_matrix(lr[1:].reshape(-1,3,3))).as_rotvec(); R=(a*Ro.from_rotvec(d/2)).as_matrix().reshape(n-1,-1,3,3); p=(lp[:-1]+lp[1:])/2
    for j in range(R.shape[1]):
        if par[j]>=0: k=par[j]; p[:,j]=p[:,k]+np.einsum('fab,fb->fa',R[:,k],p[:,j]); R[:,j]=np.einsum('fab,fbc->fac',R[:,k],R[:,j])
    S.c[cl+'|R'],S.c[cl+'|p']=R,p; X=np.array([S.st(v) for v in S.skin(cl)])[:,S.MAIL]; a0=S.a0[S.MAIL]; print(cl,'between the frames: over 1.5x %',round(((X>1.5)*a0).sum(1).max()/a0.sum()*100,2),'most',X.max().round(2),'at',int(X.max(1).argmax()))
