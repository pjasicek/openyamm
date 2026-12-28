import sys; sys.argv=sys.argv[:1]; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus/scripts')
import gate as G, numpy as np
# legs seen from outside: ray from each mail triangle sample inwards? simpler: mail samples (also inside triangles) that lie within a leg
q=G.F[G.part[G.F[:,0]]==G.PN.index('Skirt')]
for cl in ('Standing','Walking','Jog','Attack','Hit','Fidget','Death'):
    n=len(G.c[cl+'|R']); o=[]
    for f in range(0,n,1 if n<60 else 6):
        X=G.pose(cl,f); S=np.einsum('kj,fjd->fkd',G.B3,X[q]).reshape(-1,3)
        for s in 'LR':
            for k in ('Leg.thigh','Leg.shin','Shoe'):
                d,p=G.depth(S,G.Set(f'{k}.{s}'),X,.05)
                if d>.002: o.append((round(d*1000,1),f,k[-5:]+'.'+s,round(float(p[2]),2)))
    print(cl,len(o),sorted(o,reverse=True)[:9])
