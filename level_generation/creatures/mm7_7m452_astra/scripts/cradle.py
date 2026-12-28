"""Show both contact points in the folded hold on the exported asset."""
from actor import *
def subset(mask):return F[mask[F].all(1)]
palm=subset(tagsV=='PalmR')
arm=subset(ids('B_L_UpperArm')|ids('B_L_Forearm')|ids('B_L_Hand')|ids('B_L_Finger'))
weapon=pf+len(body.V)
_,W=g.world('Fidget')
belt=F[np.isin(tagsV,['Belt','Buckle'])[F].all(1)]
out=[]
for k in range(34,81):
    v,f,c=scene(W,k)
    def distance(a,b):
        x,y=v[np.unique(a)],v[np.unique(b)]
        return 1000*min(np.min(abs(fast.nearest(x,v,b,.1)[0])),np.min(abs(fast.nearest(y,v,a,.1)[0])))
    out.append([k,distance(palm,arm),distance(weapon,belt)])
np.savetxt(O/'checks/cradle.txt',out,fmt='%i %.3f %.3f',header='frame / R palm to L arm / butt to belt (mm)')
print('contact ranges',np.min(out,axis=0),np.max(out,axis=0))
if 'picture' in __import__('sys').argv:fast.save([[drawing(W,59,a,b,[0,-.153,1.18],.844,580,2) for a,b in [(0,0),(-48,0),(90,0),(70,-32)]]],O/'cradle.png')
assert np.max(np.array(out)[:,1:])<10
