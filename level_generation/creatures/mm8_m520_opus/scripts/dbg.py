import sys; sys.argv=['x']
src=open('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m520_opus/scripts/sim.py').read().split("if __name__ == '__main__':")[0]
exec(src)
R=d['Standing|R'][:1].copy(); p=d['Standing|p'][:1].copy(); Y=r.skin(R,p)[0]; T0={id(f):Tree(r.V,f) for f in (LEGF,TORF)}; T1={id(f):Tree(Y,f) for f in (LEGF,TORF)}
for c in C_:
    if c.n not in ('B_LoinFL','B_HairA','B_LoinFR'): continue
    M=R[:,c.par]@BR[c.par].T; o=(M@c.out)[0]; o0=c.out
    t0,i0,_=T0[id(c.f)].ray(r.V[c.v]+o0*c.far,-o0,.18); t1,i1,_=T1[id(c.f)].ray(Y[c.v]+o*c.far,-o,.18); cl0=np.where(i0>=0,t0-c.far,9); cl1=np.where(i1>=0,t1-c.far,9); k=np.argsort(cl1)[:14]; print(c.n,'out',o0.round(2)); print('  v z, clear rest, clear standing, jac, lev'); [print('  ',r.V[c.v[q]].round(3),PT[c.v[q]],round(1e3*float(cl0[q])),round(1e3*float(cl1[q])),c.jac[q].round(3),c.lev[q].round(1), 'hit',PT[c.f[i1[q]][0]], Y[c.f[i1[q]]].mean(0).round(2)) for q in k]
