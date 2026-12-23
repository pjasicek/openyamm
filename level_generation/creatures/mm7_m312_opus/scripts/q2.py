from gate import *
def low(c,fr):
    X=skin(d[c+'|R'][fr],d[c+'|p'][fr])
    for i,n in enumerate(PARTS):
        z=X[:,part==i,2].min(1)*1000
        if (z<-1).any(): print('  ',c,n,z.round())
low('Death',[6,12,18,24,28,32,41])
for c in ('Hit','Running'):
    X=skin(d[c+'|R'],d[c+'|p'])
    for s in 'LR':
        k=sel('Shoe.'+s); print(c,s,'low z mm',(X[:,k,2].min(1)*1000).round().astype(int).tolist()); print('   y cm',(X[:,k,1].mean(1)*100).round().astype(int).tolist(),'x',(X[:,k,0].mean(1)*100).round().astype(int).tolist())
X=skin(d['Standing|R'][:1],d['Standing|p'][:1])[0]; e=edg(faces('Scissors'))
for n in PARTS:
    if n=='Scissors': continue
    T=Tree(X,faces(n)); v=X[e[:,1]]-X[e[:,0]]; l=np.linalg.norm(v,axis=1); t,i,_=T.ray(X[e[:,0]],v/l[:,None]); m=np.isfinite(t)&(t<l)
    if m.any(): q=(X[e[:,0]]+v*(t/l)[:,None])[m]; print(n,m.sum(),q.min(0).round(3),q.max(0).round(3))
print({n:(V[part==i].min(0).round(3).tolist(),V[part==i].max(0).round(3).tolist()) for i,n in enumerate(PARTS) if n in('Pocket','Band','Ringlets','Scissors')})
