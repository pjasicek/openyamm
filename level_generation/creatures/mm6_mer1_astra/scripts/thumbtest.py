"""thumbtest.py: how deep the outer thumb stands in palm or fingers, both hands, every frame of every clip (skinned game mesh)."""
import sys; sys.argv=sys.argv[:1]
from play import *
from near import Tree
n=len(v)
for role in ('Standing','Walk2','Jog','Fidget','Attack','Hit','Death','Dead'):
    M=matrices(role); s_='';
    for s in 'RL':
        pal=lab==s+'_Palm'; idx=lambda t:[i for i,k in enumerate(ids) if t in k and k.startswith('B_'+s)]
        th=np.zeros(n); th2=np.zeros(n)
        for c in range(joints.shape[1]): th+=weights[:,c]*np.isin(joints[:,c],idx('Thumb')); th2+=weights[:,c]*np.isin(joints[:,c],[i for i in idx('Thumb') if ids[i][-1] in '12'])
        f=F[(pal&(th<.25))[F].all(1)]; q=pal&(th2>.8); d=[]
        for m in M: w=scene(m)[:n]*.001; x=Tree(w,f).signed(w[q])*1000; d.append(x[np.abs(x)<25].min(initial=25))
        s_+=f'  {s} thumb to hand, least mm {min(d):6.1f} in frame {int(np.argmin(d)):3d}, frames under -1: {sum(x<-1 for x in d)}'
    print(f'{role:9s}'+s_)
