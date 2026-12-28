import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m520_opus/scripts'); sys.argv=['x']
import math,numpy as np; from anim import *; from rast import view; import rt
r=rt.Rig('work/rig_cover.npz'); d=np.load(P/'work/clips.npz'); F=r.g['f']; pa=r.g['parts'][r.g['part'][F[:,0]]].astype(str); tot={}
for c,f in (('Dead',0),('Hit',6),('Hit',8),('Standing',0),('Attack',22),('Attack',33),('Walking',9),('Sprint',5),('Death',20),('Death',34)):
    X=r.skin(d[c+'|R'][f:f+1],d[c+'|p'][f:f+1])[0]; fn=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]); at=(X.min(0)+X.max(0))/2; S=float(np.ptp(X,axis=0).max())*1.05; res={}
    for a in range(0,360,60):
        for e in (-60,-25,0,15,35,60,85):
            _,idx,_,_=view(X,F,(1,1,1),a,e,at,S,900,ss=1,buffers=True); q=np.bincount(idx[idx>=0],minlength=len(F)); a_,e_=math.radians(a),math.radians(e); dv=np.array([math.sin(a_)*math.cos(e_),-math.cos(a_)*math.cos(e_),math.sin(e_)]); b=np.setdiff1d(np.flatnonzero((q>5)&(fn@dv<0)),np.r_[r.g['cover'],np.arange(len(F)-len(r.g['cover']),len(F))])
            for i in b: res[i]=max(res.get(i,(0,))[0:1]+(q[i],)),(a,e)
    o=sorted(((v[0],pa[i],v[1],i) for i,v in res.items()),reverse=True); print(c,f,len(o),[(int(x[0]),x[1],x[2],r.V[F[x[3]]].mean(0).round(2).tolist()) for x in o[:7]])
