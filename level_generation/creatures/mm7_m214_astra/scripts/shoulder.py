"""Spread the roll over the armpit, jaw, hip and open finger folds that stretch at full reach."""
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
g=dict(np.load(P/'work/rig.npz'))
c=np.load(P/'work/clips.npz')
V,T,W=g['v'],g['f'],g['w']
keys=('Attack','Death','Hit','Fidget')
R=np.vstack([c[k+'|R'] for k in keys])@g['R'].transpose(0,2,1)
p=np.vstack([c[k+'|p'] for k in keys])-np.einsum('tijk,ik->tij',R,g['pos'])
change=np.concatenate([R,p[:,:,:,None]],3).transpose(1,0,2,3).reshape(len(g['names']),-1)
area=np.isin(g['mats'][g['mat']],['Skin','Vest','Edge','Arm','Neck','Face'])
area&=(V[T,2].min(1)>1.18)&(V[T,2].max(1)<1.56)
area|=(g['mats'][g['mat']]=='Trousers')&(V[T,2].min(1)>.72)
area|=(g['parts'][g['part']][T]=='Hand.R').all(1)
a,b=np.unique(np.sort(T[area][:,[0,1,1,2,2,0]].reshape(-1,2),1),axis=0).T
l=np.linalg.norm(V[a]-V[b],axis=1)
keep=l>.002
a,b,l=a[keep],b[keep],l[keep]
points=np.c_[V,np.ones(len(V))]
mat=g['mats'][g['mat']]
binding=np.unique(T[mat=='Edge'])
binding=binding[(V[binding,2]>1.20)&(abs(V[binding,0])>.090)&(abs(V[binding,0])<.163)]
seam=np.intersect1d(T[mat=='Vest'],T[mat=='Arm'])
# Smooth the lower arc in weight space so a raised elbow leaves no
# sudden step between successive stitches.
for side in [-1,1]:
    chain=seam[(V[seam,0]*side>.075)&(V[seam,2]>1.21)]
    centre=V[chain].mean(0)
    rel=V[chain]-centre
    chain=chain[np.argsort(np.arctan2(rel[:,1],rel[:,2]))]
    for _ in range(2):
        w=W[chain]
        w=.50*w+.25*(np.roll(w,1,0)+np.roll(w,-1,0))
        w[np.arange(len(w))[:,None],np.argsort(-w,1)[:,4:]]=0
        W[chain]=w/w.sum(1,keepdims=True)
for i in range(40):
    sel=np.unique(np.r_[a,b])
    posed=(W[sel]@change).reshape(len(sel),-1,3,4)
    q=np.einsum('vtij,vj->vti',posed,points[sel])
    stretch=np.linalg.norm(q[np.searchsorted(sel,a)]-q[np.searchsorted(sel,b)],axis=-1).max(1)/l
    if i%5==0: print('step',i,'max',stretch.max(),'over 2.5',sum(stretch>2.5))
    ids=np.flatnonzero(stretch>2.34)
    if not len(ids): break
    for j in ids[np.argsort(stretch[ids])]:
        pair=[a[j],b[j]]
        delta=.45*(1-2.31/stretch[j])*(W[b[j]]-W[a[j]])
        w=W[pair]+[delta,-delta]
        w[np.arange(2)[:,None],np.argsort(-w,1)[:,4:]]=0
        W[pair]=w/w.sum(1,keepdims=True)
print('final max',stretch.max(),'over 2.5',sum(stretch>2.5))
assert stretch.max()<2.5 and np.allclose(W.sum(1),1)
# The roll sits right on the armhole seam. All five points in a cross
# section must travel with the same seam vertex, including at full draw.
from scipy.spatial import cKDTree
dist,idx=cKDTree(V[seam]).query(V[binding])
W[binding[dist<.014]]=W[seam[idx[dist<.014]]]
print('fitted binding points',sum(dist<.014))
np.savez(P/'work/rig.npz',**g)
