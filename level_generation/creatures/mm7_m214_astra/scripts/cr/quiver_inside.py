import sys; P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra'; sys.path[:0]=[P+'/scripts/cr']
import numpy as np
from view import *
from pathlib import Path
P=str(P)
import geom as G
from scipy.spatial import cKDTree
def wn(q,T):
    o=np.zeros(len(q))
    for i in range(len(q)):
        a,b,c=(T[:,k]-q[i] for k in range(3)); la,lb,lc=(np.linalg.norm(x,axis=1) for x in (a,b,c)); o[i]=(2*np.arctan2(np.einsum('ij,ij->i',a,np.cross(b,c)),la*lb*lc+(a*b).sum(1)*lc+(b*c).sum(1)*la+(c*a).sum(1)*lb)).sum()/(4*np.pi)
    return o
for nm,rig,cl in (('B2',P+'/work/stop_b2/rig.npz',P+'/work/stop_b2/clips.npz'),('now',P+'/work/rig.npz',P+'/work/cr/clips.npz')):
    M=Model(Path(rig),face=False); c=np.load(cl); g=np.load(rig,allow_pickle=True); pn=np.array([str(x) for x in g['parts']])[g['part']][M.f[:,0]]
    for k,f in (('Death',26),('Death',31),('Death',32),('Dead',0)):
        v,_=M.pose(c[k+'|R'][f],c[k+'|p'][f],1.); qv=np.unique(M.f[pn=='Quiver']); body=M.f[np.isin(pn,['Chest','Neck','Arm.L','Arm.R','Head','Leg.L','Leg.R'])&np.isin(M.m,['Skin','Vest','Trousers'])]; w=wn(v[qv],v[body]); i=np.flatnonzero(np.abs(w)>.5)
        T=v[body]; ct=cKDTree(T.mean(1)); dd,m=ct.query(v[qv[i]],20) if len(i) else (np.zeros((0,20)),np.zeros((0,20),int)); D=[min(np.linalg.norm(v[qv[a]]-G.closest(np.repeat(v[qv[a]][None],20,0),*(T[m[j]][:,z] for z in range(3)))[0],axis=1).min() for _ in (0,)) for j,a in enumerate(i)]
        print(nm,k,f,'quiver points inside',len(i),'deepest mm',round(1000*max(D,default=0),1))
