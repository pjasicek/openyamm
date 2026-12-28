import sys; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('cuffwhere.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
fa,fb=fs('Breeches.R'),fs('Boot.shaft'); ia=np.unique(fa)
for c in ('Death','Hit'):
    d=np.load(P/f'work/fin_{c}.npz'); R,p,s=d['R'],d['p'],d['s']; v=skin(R,p,s); a,b,e=(p[:,IX[k]] for k in ('B_R_Thigh','B_R_Calf','B_R_Foot')); kn=180-np.degrees(np.arccos((unit(a-b)*unit(e-b)).sum(1))); print(c,'knee bend',kn.round().astype(int).tolist())
    for f in range(len(v)):
        y=v[f]; t=y[fb]; fn=unit(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])); ta=y[fa]; na=np.cross(ta[:,1]-ta[:,0],ta[:,2]-ta[:,0]); nv=np.zeros((len(V),3)); np.add.at(nv,fa.ravel(),np.repeat(na,3,0)); o=np.r_[y[ia],ta.mean(1)]; no=unit(np.r_[nv[ia],na]); r0=np.r_[V[ia],V[fa].mean(1)]; h,i=rays(o,-no,t,.05); C0=[-.085,0,0]; ok=np.isfinite(h)&(h>.001)&((fn[i]*no).sum(1)>.3)&((unit((r0-C0)[:,:2])*unit((V[fb[i]].mean(1)-C0)[:,:2])).sum(1)>.3)
        if ok.any() and h[ok].max()>.005: print(f,[(int(h[k]*1000),(r0[k]*1000).round().astype(int).tolist(),(V[fb[i[k]]].mean(0)*1000).round().astype(int).tolist(),round(float((fn[i[k]]*no[k]).sum()),1)) for k in np.nonzero(ok)[0] if h[k]>.005][:9])
