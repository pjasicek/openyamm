import re,numpy as np
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/'; W=P+'work/claude/'
s=open(P+'scripts/shape.py').read(); A=np.array
i=s.index('def ss(a,b,t)'); j=s.index('def ears(p)'); ns={'np':np,'A':A}; exec(s[i:j],ns)
z=np.load(W+'high.npz'); v=z['v'].astype(float); q=ns['head_warp'](v); d=q-v
for lo,hi in ((0,130),(130,700),(700,1000),(1000,1200),(1200,1300),(1300,1360),(1360,1400),(1400,1420)):
    k=(v[:,1]>=lo)&(v[:,1]<hi); m=abs(d[k]); print(lo,hi,k.sum(),'moved >.5 mm',(m.max(1)>.5).sum(),'max xyz',m.max(0).round(1))
