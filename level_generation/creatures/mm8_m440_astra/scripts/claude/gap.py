"""gap.py [npz] : how far the drawn skirt stands off the skin and reaches sideways, per clip (worst frame), from the drawn sheet in cloth.npz"""
import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra/scripts/claude'); sys.argv=['x']+sys.argv[1:]
from geo import *; import cloth, fit
from posed import clip, REST
z=np.load(P/'work/c/cloth.npz'); body=(S['arm']<.2)&(SV[:,1]>200)&(SV[:,1]<960); bv,bj,bw=SV[body],SJ[body],SW[body]
t=np.tile(np.linspace(0,1,cloth.NC['B']),cloth.NR['B']); dg=np.degrees(np.arccos(np.cos(cloth.ang('B',t)))); f=np.repeat(np.linspace(0,1,cloth.NR['B']),cloth.NC['B'])
for role in ('Standing','Walking','Jog','Sprint','Attack','Hit','Fidget','Death'):
    D=z[f'{role}|B|x']; p,r=clip(role,False); n=len(D); G=np.zeros((n,len(t))); W=np.zeros((n,2))
    for i in range(n):
        v=fit.skinned(bv/1000,bj,bw,p[i],r[i])*1000; v=(v-p[i,0]*1000)@r[i,0]+REST[0]; G[i]=cKDTree(v).query(D[i])[0]; W[i]=D[i][:,0].min(),D[i][:,0].max()
    side=(dg<110)&(f>.3); back=(dg>=110)&(f>.3); q=G[:,side].max(1); b=G[:,back].max(1); print(f'{role:9s} side gap max {q.max():4.0f} (f{q.argmax()}) median {np.median(q):4.0f}   back gap max {b.max():4.0f} (f{b.argmax()})   reach R {-W[:,0].min():4.0f} L {W[:,1].max():4.0f}   trembling {np.linalg.norm(np.diff(D,3,axis=0),axis=2).max() if n>3 else 0:5.1f}')
