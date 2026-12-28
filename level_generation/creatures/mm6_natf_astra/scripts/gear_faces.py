"""Backs of the shield (and blade) that nobody can see leave the game mesh, UVs stay: rays from five points of every triangle over the front half of the sphere against the prop alone, as drop_hidden_gear.py; the result goes into work/frozen/edit.npz (Gear|keep), read by export.py."""
from geo import *
n=96; k=np.arange(n)+.5; ph=np.pi*(1+5**.5)*k; z=1-2*k/n; DIR=np.c_[np.cos(ph)*np.sqrt(1-z*z),np.sin(ph)*np.sqrt(1-z*z),z]; B=np.array([[1,1,1],[4,1,1],[1,4,1],[1,1,4],[8,8,1],[8,1,8],[1,8,8],[20,1,1],[1,20,1],[1,1,20]],float); B/=B.sum(1)[:,None]
q=np.load(P/'work/frozen/geo_Gear.npz'); lab=q['lab'].astype(str); keep=np.ones(len(lab),bool)
for w in ('blade','shield'):
    m=np.flatnonzero(np.char.startswith(lab,w+'.')); F=q['f'][m]; V=q['v']; t=Tree(V,F); p=V[F]; nn=un(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])); see=np.zeros(len(F),bool)
    for b in B:
        x=np.einsum('i,kij->kj',b,p)+nn*.0004
        for d in DIR:
            i=np.flatnonzero(~see&(nn@d>.03))
            if len(i): see[i]=~np.isfinite(t.ray(x[i],np.tile(d,(len(i),1)),5.)[0])
    keep[m]=see; print(w,len(F),'->',int(see.sum()),{a:(int((lab[m]==a).sum()),int(((lab[m]==a)&see).sum())) for a in np.unique(lab[m])})
E_=dict(np.load(P/'work/frozen/edit.npz')) if (P/'work/frozen/edit.npz').exists() else {}; E_['Gear|keep']=keep; np.savez(P/'work/frozen/edit.npz',**E_)
