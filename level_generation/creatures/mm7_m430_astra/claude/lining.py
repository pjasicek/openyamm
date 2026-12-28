"""How many view rays from straight above meet the lining before the robe in Death and Dead (0 = none shows; frames 20 to 24 look into the open hem)."""
import sys;P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra';sys.path.insert(0,P+'/claude')
from posed import *;from bvh import Tree;import numpy as np
p=Pose(0)
for c,fr in (('Death',range(20,45,2)),('Dead',[0])):
    t,g=p.clip(c);o=[]
    for i in fr:
        v=g(i);n=np.isin(p.m,['Under']);f=p.f[~n];m=p.m[~n];T=Tree(v,f);X,Y=np.meshgrid(np.arange(-.45,.45,.006),np.arange(-1.3,.3,.006));q=np.c_[X.ravel(),Y.ravel(),np.full(X.size,2.)];h=np.asarray(T.ray(q,np.tile([0,0,-1.],(len(q),1)),9.)[1]);b=(h>=0)&(m[np.maximum(h,0)]=='Lining');o.append((i,int(b.sum())))
    print(c,o)
