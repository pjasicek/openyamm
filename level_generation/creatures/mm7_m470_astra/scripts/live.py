"""Compare the installed look range with the proposal on the same living poses."""
from check import *

with (OUT/'live.tsv').open('w') as log:
    print('clip frame yaw pitch pair depth_mm part obstacle',file=log)
    total=0
    hits=0
    for role in roles:
        if role in ('Death','Dead'): continue
        t,w=g.world(role)
        for i in range(len(t)):
            for a,b in options(45,25)[1:]:
                v=skin(w,i,a,b)
                total+=1
                for label in ('mane','look'):
                    hit=collision(v,*pairs[label])
                    if hit:
                        print(role,i,a,b,label,*hit,file=log)
                        hits+=1
    assert total>0
    print('installed range',total,'poses',hits,'pair contacts')
