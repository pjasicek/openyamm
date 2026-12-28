import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra/scripts'); sys.argv=sys.argv[:1]
from boards import *
from near import Tree
from motion import names
n=len(v); ang=np.degrees(np.arctan2(v[:n,0],-(v[:n,1]+27))); b=np.flatnonzero(lab=='Belt').reshape(4,28); tf=F[(lab[F]=='Doublet').all(1)]; bk=abs(ang[b[3]])>95; i0=np.r_[names.index('R_Hand')]
for role in ('Standing','Walk2','Jog','Fidget','Attack','Hit','Death','Dead'):
    A=[]
    for m in matrices(role)[::(4 if role=='Standing' else 1)]:
        w=scene(m)[:n]*.001; t=Tree(w,tf); g=np.abs(t.signed(w[b[3][bk]]))*1000; A.append((g.max(),int(ang[b[3][bk]][g.argmax()].round())))
    k=max(range(len(A)),key=lambda i:A[i][0]); print(role,'belt to tunic at sides and back: worst mm',round(A[k][0],1),'at',A[k][1],'frame',k,'| median',np.median([a[0] for a in A]).round(1))
M=matrices('Attack'); h=[]
for m in M: w=scene(m)[:n]; h.append(w[lab=='R_Palm'].mean(0))
h=np.array(h); s=np.linalg.norm(np.diff(h,axis=0),axis=1)*30/1000; print('Attack: right hand m/s per frame',s.round(1).tolist(),'peak',s.max().round(1),'frame',s.argmax()+1)
