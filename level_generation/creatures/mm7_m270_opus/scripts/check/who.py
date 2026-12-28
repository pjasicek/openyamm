import sys; from collections import Counter
import numpy as np
A=sys.argv[1:]; sys.argv=sys.argv[:1]; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus/scripts')
from quick import Scene
for st in A:
    F,B=Scene(st),Scene(st,no='SkirtIn,Leg'); g=F.g; PN=F.PN; L=np.nonzero(g['part']==PN.index('SkirtIn'))[0]; S=np.nonzero(g['part']==PN.index('Skirt'))[0]; print(st[-20:])
    pos={int(v):(i//4,i%4) for i,v in enumerate(L)}; sp={int(v):(i//10,i%10) for i,v in enumerate(S)}
    for fr,v in ((14,'0/80'),(14,'45/20'),(37,'0/80'),(33,'45/20')):
        for s in (F,B): s.shot('Death',fr,v,'~B_Pelvis+0,0,.75',2.4,420,2)
        n=lambda s:np.array([PN[i] for i in s.p]+['Staff']*5000+['none'])
        m=(n(F)[F.ids]=='SkirtIn')&(n(B)[B.ids]=='Skirt')&(B.z-F.z<.07)
        V=F.pose('Death',fr)[0]; out=[]
        for t,c in Counter(F.ids[m].tolist()).most_common(4): out.append((c,[pos.get(int(x)) for x in F.f[t]]))
        o2=[]
        for t,c in Counter(B.ids[m].tolist()).most_common(3): o2.append((c,[sp.get(int(x)) for x in B.f[t]]))
        print(fr,v,int(m.sum()),'depth mm',round(float((B.z-F.z)[m].max()*1000)) if m.any() else 0,'lining (col,row)',out,'mail',o2)
