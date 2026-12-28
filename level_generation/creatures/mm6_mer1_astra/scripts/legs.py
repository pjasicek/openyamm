import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra/scripts'); sys.argv=sys.argv[:1]
from boards import *
from near import Tree
n=len(v); rf=F[(lab[F]=='Robe').all(1)]; rob=np.flatnonzero(lab=='Robe')[:540].reshape(15,36); row=np.full(len(lab),-1); row[rob]=np.arange(15)[:,None]; out=rf[row[rf].max(1)<=11]
g=[(a/4,b/4,1-(a+b)/4) for a in range(5) for b in range(5-a)]
for role in ('Standing','Walk2','Jog','Fidget','Attack','Hit','Death','Dead'):
    o=[]
    for i,m in enumerate(matrices(role)[::(20 if role=='Standing' else 1)]):
        w=scene(m)[:n]*.001; p=np.concatenate([a*w[out[:,0]]+b*w[out[:,1]]+c*w[out[:,2]] for a,b,c in g]); d=0; r=''
        for b in ('L_Boot','R_Boot'):
            t=Tree(w,F[(lab[F]==b).all(1)]); s=t.signed(p)*1000; c=np.flatnonzero(s<-1); c=c[t.inside(p[c])] if len(c) else c
            if len(c) and -s[c].min()>d: k=c[s[c].argmin()]; d=-s[k]; r=b[0]+str(row[out[k%len(out)]].min())+' n'+str(len(c))+' z'+str(int(p[k,2]*1000))
        o.append((round(float(d),1),r))
    print(role,'cloth inside a leg, worst mm',max(o)[0],[(i,)+x for i,x in enumerate(o) if x[0]>1])
