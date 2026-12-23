from gate import *
e=edg(faces('Scissors'))
for c,fr in (('Fidget3',[8,9,10,104,106,108,110]),('Attack',[9,10,11,28,39]),('Death',[15,16,17])):
    X=skin(d[c+'|R'][fr],d[c+'|p'][fr])
    for f,x in zip(fr,X):
        o=[]
        for n in PARTS:
            if n in('Scissors','Pocket','Apron') or (n=='Hand.R' and c=='Attack'): continue
            T=Tree(x,faces(n)); v=x[e[:,1]]-x[e[:,0]]; l=np.linalg.norm(v,axis=1); t,i,_=T.ray(x[e[:,0]],v/l[:,None]); m=np.isfinite(t)&(t<l)
            if m.any(): o.append((n,int(m.sum())))
        print(c,f,o)
