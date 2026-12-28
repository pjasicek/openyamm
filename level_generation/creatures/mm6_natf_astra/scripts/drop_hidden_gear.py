"""Blade and shield: triangles that nobody can see from outside (shell backs that lie against each other) leave the game mesh. drop_hidden_gear.py: work/{blade,shield}.npz -> the same files, whole ones kept as work/{blade,shield}_full.npz.
From five points of every triangle rays go out over the front half of the sphere against the prop alone; a triangle stays when one of them gets away."""
import shutil
from geo import *
n=96; k=np.arange(n)+.5; ph=np.pi*(1+5**.5)*k; z=1-2*k/n; D=np.c_[np.cos(ph)*np.sqrt(1-z*z),np.sin(ph)*np.sqrt(1-z*z),z]; B=np.array([[1,1,1],[4,1,1],[1,4,1],[1,1,4],[8,8,1],[8,1,8],[1,8,8],[20,1,1],[1,20,1],[1,1,20]],float); B/=B.sum(1)[:,None]
for w in ('blade','shield'):
    full=P/f'work/{w}_full.npz'
    if not full.exists(): shutil.copyfile(P/f'work/{w}.npz',full)
    m=Mesh.load(full); V_,F_,N_=[],[],[]; o=0
    for name,(v,f,c) in m.p.items(): f=tri(f); V_.append(v); F_.append(f+o); N_+=[name]*len(f); o+=len(v)
    V,F,N=np.concatenate(V_),np.concatenate(F_),np.array(N_); t=Tree(V,F); q=V[F]; nn=un(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])); see=np.zeros(len(F),bool)
    for b in B:
        x=np.einsum('i,kij->kj',b,q)+nn*.0004
        for d in D:
            i=np.flatnonzero(~see&(nn@d>.03))
            if len(i): see[i]=~np.isfinite(t.ray(x[i],np.tile(d,(len(i),1)),5.)[0])
    out=Mesh()
    for name,(v,f,c) in m.p.items():
        f=tri(f); s=see[N==name]; u,j=np.unique(f[s],return_inverse=True); print(w,name,'triangles',len(f),'->',int(s.sum())); c=np.asarray(c)
        if s.any(): out.p[name]=(v[u],j.reshape(-1,3),c if c.ndim==1 else c[u])
    out.save(P/f'work/{w}.npz')
