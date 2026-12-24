"""pit.py: back faces seen first at the armpits, five clips; must print an empty set"""
from anim import *
# armpit seen from outside: rays through a ball round each shoulder, share that meets a back face of any part first; and skin through the vest
d=np.load(P/'work/clips.npz'); pn=np.array(r.g['parts'])[r.g['part']]; g=np.random.default_rng(3); out={}
U=unit(g.normal(size=(70,3)))
for c in ('Attack','Fidget','Death','Hit','Jog2'):
    for f in range(0,len(d[c+'|R']),4 if c!='Fidget' else 12):
        X=r.skin(d[c+'|R'][f:f+1],d[c+'|p'][f:f+1])[0]; T=Tree(X,F)
        for s in 'LR':
            m=(pn=='Arm.'+s)&(np.abs(r.V[:,0])<.2)&(r.V[:,2]>1.25)&(r.V[:,2]<1.40); q=X[m].mean(0); o=np.concatenate([q+a*.7+np.cross(a,unit(g.normal(size=(25,3))))*g.uniform(0,.07,(25,1)) for a in U]); D=np.repeat(-U,25,0)
            for k in range(len(U)):
                t,i,_=T.ray(o[k*25:k*25+25],-U[k]); i=i[~np.isnan(t)]; i=i[pn[F[i,0]]=='Arm.'+s]; b=int(((T.fn[i]@-U[k])>.05).sum()); out[c+s]=out.get(c+s,0)+b
print('back faces',{k:v for k,v in out.items() if v})
