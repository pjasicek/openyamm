from anim import *
d=np.load(P/'work/clips.npz'); X=r.skin(d['Standing|R'][:1],d['Standing|p'][:1])[0]
C=F[np.isin(BASE[F[:, 0]], ('Jacket', 'Top', 'Sash', 'TabLow', 'TabGreen', 'TabBlack', 'Trousers', 'Collar', 'Boot'))& (PT[F[:, 0]] != 'Jacket.lining')]
T=Tree(X,C)
for s in 'LR':
    v=X[HV[s]]; dd,i,q,_,n=T.near(v,.036); so=((v-q)*n).sum(1); m=(i>=0)&(so<0); print(s,m.sum()); 
    for k in np.argsort(-np.where(m,dd,0))[:8]: print(PT[C[i[k],0]], round(1000*float(dd[k]),1), v[k].round(3), q[k].round(3), n[k].round(2), T.fn[i[k]].round(2))
for nm,idx,fc in (('jacket/top',PT=='Jacket',np.isin(BASE[F[:,0]],('Top','Sash'))),('collar',BASE=='Collar',BASE[F[:,0]]=='Head')):
    idx=np.nonzero(idx)[0]; fc=F[fc]; T=Tree(X,fc); v=X[idx]; dd,i,q,_,n=T.near(v,.02); so=((v-q)*n).sum(1); m=(i>=0)&(so<0); print(nm,m.sum())
    for k in np.argsort(-np.where(m,dd,0))[:8]: print(PT[fc[i[k],0]], round(1000*float(dd[k]),1), v[k].round(3), q[k].round(3), n[k].round(2))
