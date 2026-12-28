"""hairdepth.py [clip ...]: how many hair corners lie inside the robe's cloth, and how deep (mm), per frame. Before this test the hair-in-cloth fault showed only in a film."""
import sys
from posed import *
from bvh import Tree
p=Pose(0);W=p.f[np.isin(p.m,['Wrap'])];from drape import is_band;W=W[~is_band(p.v,W)];H=np.unique(p.f[p.m=='Hair']);H=H[Tree(p.v,W).signed(p.v[H],.12)>0]
for c in sys.argv[1:] or 'Standing Walking Jog Sprint Running Attack Hit Fidget Death Dead'.split():
    t,g=p.clip(c);r=[]
    for i in range(0,len(t),1 if c in('Attack','Hit','Death') else 3):
        x=g(i);d,_,q,_,n=Tree(x,W).near(x[H],.12);sd=np.where(((x[H]-q)*n).sum(1)<-.6*d,-d,d);k=(sd<-.002)&(d<.119);r.append((i,int(k.sum()),round(-1000*float(sd[k].min()),1) if k.any() else 0))
    w=max(r,key=lambda a:a[2]);print(c,'corners',len(H),'worst',w,'frames over 3 mm',[a for a in r if a[2]>3][:60])
