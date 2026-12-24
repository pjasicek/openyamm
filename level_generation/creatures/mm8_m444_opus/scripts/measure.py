"""Numbers the report needs: edge stretch per clip and part, wrist sideways over 25 degrees, the cutting edge against the tip's path, reach, blade against head and beard. Run with gltf_venv."""
import numpy as np, math
from pathlib import Path
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1]; g=np.load(P/'work/rig.npz'); c=np.load(P/'work/clips.npz'); N=[str(x) for x in g['names']]; ix={n:i for i,n in enumerate(N)}; PT=np.array([str(x) for x in g['parts']])[g['part']]; V,W,F,BR=g['v'],g['w'],g['f'],g['R']
E=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0); E=E[PT[E[:,0]]==PT[E[:,1]]]; L0=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1); big=L0>.008; HB=np.isin(PT,('Skin','Beard','Eye.L','Eye.R'))|np.char.startswith(PT,'Lock')|np.char.startswith(PT,'Moust'); BO=np.isin(PT,('Jumper','Trousers','Collar','Bandolier','Belt'))&(W[:,[i for i,n in enumerate(N) if n.startswith('B_R_') and any(k in n for k in('Arm','Hand','Finger'))]].sum(1)<.3)
Y=np.linspace(.09,.68,40)
for k in sorted({x.split('|')[0] for x in c.files}):
    R,p=c[k+'|R'],c[k+'|p']; best={}; near=[9,0]; nb=[9,0]
    for f in range(len(R)):
        A=R[f]@BR.transpose(0,2,1); t=p[f]-np.einsum('jab,jb->ja',A,g['pos']); X=np.einsum('vj,jab,vb->va',W,A,V,optimize=True)+W@t; r=np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1)/L0
        for n in ('Jumper','Trousers','Skin','Collar','Bandolier','Shirt'):
            m=big&(PT[E[:,0]]==n); i=np.flatnonzero(m)[r[m].argmax()]; v=(round(float(r[i]),2),f,V[E[i,0]].round(2).tolist(),float(np.percentile(r[m],99).round(2)))
            if n not in best or v[0]>best[n][0]: best[n]=v
        s=ix['Sword']; B=p[f,s]+Y[:,None]*R[f,s][:,1]; d=cKDTree(X[HB]).query(B)[0].min(); near=min(near,[float(d),f]); d=cKDTree(X[BO]).query(B)[0].min(); nb=min(nb,[float(d),f])
    fo,h=R[:,ix['B_R_Forearm']],R[:,ix['B_R_Hand']]; rel=np.einsum('ji,fjk->fik',BR[ix['B_R_Forearm']].T@BR[ix['B_R_Hand']],fo.transpose(0,2,1)@h); bx=np.degrees(np.arctan2(rel[:,1,0],rel[:,0,0]))
    print(k,'blade to head/beard mm',round(near[0]*1000),'f',near[1],'to body',round(nb[0]*1000),'f',nb[1],'| wrist >25 at frames',np.flatnonzero(abs(bx)>25).tolist(),'| stretch',{a:b for a,b in best.items() if b[0]>1.8})
R,p=c['Attack|R'],c['Attack|p']; s=ix['Sword']; tip=p[:,s]+.6*R[:,s][:,:,1]; v=np.gradient(tip,axis=0)*30; pel=p[:,ix['B_Pelvis']]
for f in range(8,28): u=v[f]/np.linalg.norm(v[f]); e=R[f,s][:,0]; n=R[f,s][:,2]; print(f,round(f/30,2),'tip',tip[f].round(2),'m/s',round(float(np.linalg.norm(v[f])),1),'flat off path deg',round(math.degrees(math.asin(abs(u@n)))),'hand fwd of pelvis',round(float(pel[f,1]-p[f,s,1]),2))
