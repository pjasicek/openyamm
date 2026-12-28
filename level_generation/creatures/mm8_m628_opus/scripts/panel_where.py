"""panel_where.py <Clip> <outer> <inner,inner>: which parts and vertices of the inner layer come out, worst frame each, with bones"""
import sys; A=sys.argv[1:]; sys.argv=sys.argv[:1]+['none']
import numpy as np, builtins
src=open(__file__.replace('panel_where','panel')).read().rsplit('main()',1)[0]; exec(compile(src,'panel','exec'))
d=np.load(P/f'work/fin_{A[0]}.npz'); v=skin(d['R'],d['p'],d['s']); ts=v[:,F]; fn=unit(np.cross(ts[:,:,1]-ts[:,:,0],ts[:,:,2]-ts[:,:,0])); mo=np.array([q.startswith(A[1]) for q in PN]); W_={}
for f in range(len(v)):
    for pn in dict.fromkeys(q for q in PN if q.startswith(tuple(A[2].split(',')))):
        mi=PN==pn; vi=np.unique(F[mi]); nv=np.zeros((len(V),3)); np.add.at(nv,F[mi].ravel(),np.repeat(fn[f][mi],3,0)); nv=unit(nv[vi]); h,i=rays(v[f,vi],-nv,ts[f][mo],.035); ok=np.isfinite(h)&(h>.001)&((fn[f][mo][i]*nv).sum(1)>.3)
        for a in np.nonzero(ok)[0]: e=W_.setdefault((pn,vi[a]),[0,0,0]); e[1]+=1; e[0],e[2]=max((e[0],e[2]),(round(h[a]*1000),f))
for (pn,i),(h,c,f) in sorted(W_.items(),key=lambda x:-x[1][0])[:30]: print(pn,i,f'{h} mm frame {f}, {c} frames, rest',V[i].round(3).tolist(),{NM[j]:round(float(W[i,j]),2) for j in np.nonzero(W[i]>.02)[0]})
