"""Cross-check energy's vertex gaps against the faces on both sides."""
from actor import *
t,W=g.world('Attack')
head=ids('B_Head')
def gap(v,a,b):
    return float(np.abs(fast.nearest(v[a],v,F[b[F].all(1)],.12)[0]).min())
with open(O/'checks/clearance.txt','w') as log:
    print('Nearest vertex to triangle, both directions, mm (capped at 120)',file=log)
    for s in 'LR':
        arm=ids('B_'+s+'_Forearm')|ids('B_'+s+'_Hand')|ids('B_'+s+'_Finger')
        distances=[]
        for i in range(len(t)):
            v=vertices(W,i)
            d=min(gap(v,arm,head),gap(v,head,arm))
            distances.append(d)
            print(s,i,round(1000*d,2),file=log)
        print(s,'min clearance mm',round(min(distances)*1000,2),'at',np.argmin(distances))
        assert min(distances)>=.08
