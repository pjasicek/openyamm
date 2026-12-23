from geo import *
L=Mesh.load(P/'work/low.npz'); v,f,_=L.p['Jacket']; f=tri(np.asarray(f)); n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); a=np.linalg.norm(n,axis=1); n/=a[:,None]
c=v[f].mean(1); 
g=np.load(P/'work/garments.npz'); 
G_=Mesh.load(P/'work/garments.npz').p; V=[];F=[];o=0
for k in ('Jacket.trim','Jacket.panel'):
    q=G_[k]; V.append(q[0]); F.append(tri([list(x) for x in q[1]])+o); o+=len(q[0])
T=Tree(np.vstack(V),np.vstack(F)); d,_,_,_,m=T.near(c); s=(n*m).sum(1); print((s<0).sum(), len(f)); b=np.nonzero(s<.3)[0]; print(np.c_[c[b].round(3),s[b].round(2),(a[b]*1e6/2).round(1),d[b].round(4)][:40])
