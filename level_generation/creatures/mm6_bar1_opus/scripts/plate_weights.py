"""plate_weights.py: weights accepted on 2026-12-25; reads the weights before them (work/scripts_user1/rig.npz) and writes work/rig_try.npz, which became work/rig.npz: hidden skin under the breastplate follows the arm less (80 %), the plate edge follows its skin by 40 %, smoothed; skin near glove and arm ring is left alone; glove rim, its cord and the skin under it move as one."""
import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus/scripts')
import numpy as np, rt
from scipy.spatial import cKDTree
r=rt.Rig('work/scripts_user1/rig.npz'); g=r.g; d=np.load(rt.P/'work/clips.npz'); dO=np.load(rt.P/'work/scripts_stopB/clips.npz'); V,F=g['v'],g['f']; pn=np.array([str(x) for x in g['parts']]); pt=pn[g['part']]; W0=g['w'].astype(float).copy(); NM=r.NM; ix=r.ix
arm=np.array([any(q in n for q in ('_UpperArm','Clavicle','_Forearm','_Elbow','_Hand','_Finger')) for n in NM])
ci=np.unique(F[np.isin(pt[F[:,0]],('Cuirass',))]); cl=np.unique(F[np.isin(pt[F[:,0]],('Cuirass.lining',))]); bi=np.unique(F[pt[F[:,0]]=='Body'])
print('cuirass',len(ci),'lining',len(cl),'arm weight in cuirass',W0[ci][:,arm].sum(1).max().round(2)); tb=cKDTree(V[bi]); dd,i=tb.query(V[ci]); print('arm weight of the skin under the plate: max',W0[bi[i]][:,arm].sum(1).max().round(2))
bf=F[pt[F[:,0]]=='Body']; bf=bf[(V[bf][:,:,2].min(1)>1.05)&(V[bf][:,:,2].max(1)<1.45)]
# fine points on the plate faces, to see skin outside anywhere, not only at its corners
cf=F[pt[F[:,0]]=='Cuirass']; bc=np.array([[a,b,6-a-b] for a in range(7) for b in range(7-a)])/6.
def pts(X): return np.einsum('kb,fbc->fkc',bc,X[cf]).reshape(-1,3)
def depth(X):
    T=X[bf]; c=T.mean(1); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]; Q=pts(X); dd,i=cKDTree(c).query(Q,k=4); s=((Q[:,None]-c[i])*n[i]).sum(2); w=1/(dd+1e-4)**2; return -(s*w).sum(1)/w.sum(1)*1000
E=np.unique(np.sort(np.concatenate([bf[:,[0,1]],bf[:,[1,2]],bf[:,[2,0]]]),1),axis=0); CE=np.unique(np.sort(np.concatenate([cf[:,[0,1]],cf[:,[1,2]],cf[:,[2,0]]]),1),axis=0)
def meas(W,lab):
    r.W=W/W.sum(1,keepdims=True); [delattr(r,q) for q in ('I4','W4','H4') if hasattr(r,q)]
    r0=np.maximum(depth(V),-2); o=[]
    for z,c,fs in ((d,'Attack',(8,12,13,14,16)),(d,'Cast',(9,12,13,14,16)),(d,'Standing',(0,)),(d,'Hit',(4,)),(d,'Death',(16,28)),(dO,'Attack',(14,16))):
        X=r.skin(z[c+'|R'][list(fs)],z[c+'|p'][list(fs)]); o.append(c+(' old ' if z is dO else ' ')+' '.join(f'{(depth(x)>1).sum()}/{max(0,depth(x).max()):.0f}' for x in X))
        if c in('Attack','Cast') and z is d: L=lambda e:np.linalg.norm(X[:,e[:,0]]-X[:,e[:,1]],axis=2).max(0)/np.maximum(np.linalg.norm(V[e[:,0]]-V[e[:,1]],axis=1),.006); o[-1]+=f' stretch skin {L(E).max():.2f} plate {L(CE).max():.2f}'
    print(lab,' | '.join(o),flush=True)

nb=cKDTree(V[bi]); q,j=nb.query(V[np.r_[ci,cl]],k=3); wn=1/(q+1e-3); wn/=wn.sum(1,keepdims=True); follow=np.einsum('nk,nkj->nj',wn,W0[bi[j]]); allc=np.r_[ci,cl]
ct=cKDTree(pts(V)); dn=ct.query(V[bi])[0]
def noarm(W): w=W*~arm; s=w.sum(1,keepdims=True); base=np.zeros(len(NM)); base[ix['B_Spine1']]=1; return np.where(s>.05,w/np.maximum(s,1e-9),base)
a,b,rr,it_=.4,.8,.03,2
# what the plate takes over from the skin is smoothed along the plate: one vertex with three times the arm share of its neighbours tore a hole into its back edge on the corpse
uc,inv=np.unique(V[allc].round(4),axis=0,return_inverse=True); inv=inv.ravel(); pos={v:q for q,v in enumerate(allc)}; f_=np.vstack([F[np.isin(pt[F[:,0]],('Cuirass','Cuirass.lining'))]]); e_=np.concatenate([f_[:,[0,1]],f_[:,[1,2]],f_[:,[2,0]]]); e_=np.array([[inv[pos[a]],inv[pos[b]]] for a,b in e_]); e_=e_[e_[:,0]!=e_[:,1]]; n_=len(uc)
lk=cKDTree(uc).query_pairs(.006,output_type='ndarray'); e_=np.unique(np.sort(np.vstack([e_,lk]),1),axis=0)      # outer and inner side move together
def smooth(X,it):
    Y=np.zeros((n_,X.shape[1])); c=np.zeros(n_); np.add.at(Y,inv,X); np.add.at(c,inv,1); Y/=c[:,None]; dgk=np.bincount(e_.ravel(),minlength=n_)[:,None]
    for _ in range(it): Z=np.zeros_like(Y); np.add.at(Z,e_[:,0],Y[e_[:,1]]); np.add.at(Z,e_[:,1],Y[e_[:,0]]); Y=.5*Y+.5*Z/np.maximum(dgk,1)
    return Y[inv]
W=W0.copy(); k=b*np.clip(1-(dn-.012)/rr,0,1)[:,None]; gl=np.unique(F[np.isin(pt[F[:,0]],('Glove.L','ArmRing'))]); dg=cKDTree(V[gl]).query(V[bi])[0]; print('nearest glove or ring to tied skin mm',round(1e3*dg[k[:,0]>.05].min(),1)); k*=np.clip((dg-.015)/.045,0,1)[:,None]; W[bi]=W0[bi]*(1-k)+noarm(W0[bi])*k; W[allc]=W0[allc]*(1-a)+smooth(np.einsum('nk,nkj->nj',wn,W[bi[j]]),it_)*a; W/=W.sum(1,keepdims=True)
# the glove's open rim: the end of the skin, rim, lining and cord share one smooth field of weights (Gaussian mean of skin and glove round about), so that they move as one; it fades out up the skin and down the glove
sL,eL=g['pos'][ix['B_L_UpperArm']],g['pos'][ix['B_L_Forearm']]; ax=(eL-sL)/np.linalg.norm(eL-sL); s_=(V-sL)@ax; rd=np.linalg.norm(np.cross(V-sL,ax),axis=1); SG=float(sys.argv[1]) if len(sys.argv)>1 else .03; ss_=lambda a_,b_,x:(lambda t:t*t*(3-2*t))(np.clip((x-a_)/(b_-a_),0,1))
src=np.nonzero(((pt=='Glove.L')|(pt=='Body')&(s_>.078)&(rd<.058))&(s_<.150)&(s_>.05)&(rd<.066))[0]; dst=np.nonzero((np.isin(pt,('Glove.L','Glove.lining.L','Cord'))&(s_>.05)&(s_<.18)&(rd<.09))|((pt=='Body')&(s_>.074)&(s_<.12)&(rd<.058)))[0]
G_=np.exp(-((V[dst][:,None]-V[src][None])**2).sum(2)/(2*SG*SG)); FW=G_@W[src]/G_.sum(1)[:,None]; f_=np.where(pt[dst]=='Body',ss_(.074,.081,s_[dst]),1-ss_(.115,.175,s_[dst]))[:,None]; W[dst]=W[dst]*(1-f_)+FW*f_; print('rim field',{str(x):int((pt[dst]==x).sum()) for x in np.unique(pt[dst])})
z={q:g[q] for q in g.files}; z['w']=W.astype(g['w'].dtype); np.savez(rt.P/'work/rig_try.npz',**z)
ch=np.nonzero(np.abs(W-W0).max(1)>1e-3)[0]; print('changed',len(ch),{str(q):int((pt[ch]==q).sum()) for q in np.unique(pt[ch])})

meas(W0.copy(),'now'); meas(W,'trial')
for lab,w in (('now',W0),('trial',W)):
    r.W=w; [delattr(r,q) for q in ('I4','W4','H4') if hasattr(r,q)]; rim=gl[V[gl][:,2]>1.2]; q0=cKDTree(V[bi]).query(V[rim]); X=r.skin(d['Cast|R'],d['Cast|p']); G=np.stack([np.linalg.norm(x[rim]-x[bi[q0[1]]],axis=1)-q0[0] for x in X]); print(lab,'glove rim leaves its skin mm at most',round(1e3*G.max(),1),'frame',int(G.max(1).argmax()))
