import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra/scripts'); sys.argv=sys.argv[:1]
from boards import *
n=len(v); clab=np.r_[lab[:n],np.repeat('Club',len(scene(matrices('Standing')[0]))-n)]
for role in ('Standing','Walk2','Jog','Fidget','Attack','Hit','Death','Dead'):
    M=matrices(role); lo={}
    for i,m in enumerate(M):
        w=scene(m)
        for k in np.unique(clab):
            z=w[clab==k,2].min()
            if z<lo.get(k,(1e9,0))[0]: lo[k]=(round(float(z),1),i)
    print(role,{k:x for k,x in lo.items() if x[0]<-.6})
