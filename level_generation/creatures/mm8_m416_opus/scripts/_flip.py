from geo import *
L=Mesh.load(P/'work/low.npz'); H=Mesh.load(P/'work/head.npz')
print(H.p.keys())
for n,src in (('Head','Skin'),):
    v,f,_=L.p[n]; f=tri(np.asarray(f)); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); c=v[f].mean(1); hv,hf,_=H.p[src]; hf=tri(np.asarray(hf)); T=Tree(hv,hf); d,i,q,_,m=T.near(c); fa=np.linalg.norm(fn,axis=1)+1e-12; s=(fn/fa[:,None]*m).sum(1)
    k=np.nonzero((s<.2)&(c[:,2]<1.52))[0]
    for j in k: print(j,f[j],c[j].round(4),'dot',round(s[j],2),'area mm2',round(fa[j]*5e5,2),'d mm',round(d[j]*1000,2))
    b=[len(x) for x in border(f)]; print(b)
    fn2=np.cross(hv[hf[:,1]]-hv[hf[:,0]],hv[hf[:,2]]-hv[hf[:,0]]); cc=hv[hf].mean(1); k=(abs(abs(cc[:,0])-.045)<.02)&(cc[:,2]>1.40)&(cc[:,2]<1.50); 
    for l in border(hf): print(len(l), hv[l].mean(0).round(3))
