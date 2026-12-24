import sys
from geo import *
from anim import *
C_,Q_=(sys.argv[5],int(sys.argv[6])) if len(sys.argv)>5 else ('Standing',0); d=np.load(P/'work/clips.npz'); X=r.skin(d[C_+'|R'][Q_:Q_+1],d[C_+'|p'][Q_:Q_+1])[0]; F=F[~XF]
az,el=float(sys.argv[1]),float(sys.argv[2]); at=d[C_+'|p'][Q_,ix[sys.argv[3]]]; s=float(sys.argv[4])
z,e=math.radians(az),math.radians(el); D=np.array([-math.sin(z)*math.cos(e),math.cos(z)*math.cos(e),-math.sin(e)]); u=un(np.cross(D,[0,0,1.])); w=np.cross(u,D)
g=np.stack(np.meshgrid(np.arange(-s/2,s/2,.001),np.arange(-s/2,s/2,.001)),-1).reshape(-1,2); O=at+u*g[:,:1]+w*g[:,1:]-D*2
T=Tree(X,F); t,i,_=T.ray(O,D); fn=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]); k=(i>=0)&np.isfinite(t); k[k]=(fn[i[k]]@D)>0
from collections import Counter
for q,n in Counter(i[k].tolist()).most_common(12): print(n,PT[F[q,0]],F[q],r.V[F[q]].round(4).tolist(),'posed n.D',round(float(un(fn[q])@D),2))
