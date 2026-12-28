import sys,numpy as np
from PIL import Image
G='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra/review/claude/stopE/game/'
im=lambda r: np.asarray(Image.open(G+r+'/01-close.png').convert('RGB'),float)[380:900,150:1450]
D=dict(day=dict(B=dict(chest=(620,165,690,215),skirt=(630,320,700,400),face=(642,70,672,110),hemT=(610,420,690,435),boot=(605,450,625,480),foot=(600,490,625,505),belt=(605,264,630,274),cap=(640,55,675,66),hand=(750,285,765,305)),A=dict(chest=(1080,165,1140,215),skirt=(1080,320,1130,400)),C=dict(chest=(160,165,220,215),skirt=(160,330,220,400))))
M=dict(B=dict(chest=(610,160,690,240),skirt=(620,350,700,430),face=(635,70,665,105),hemT=(600,443,700,455),boot=(605,470,625,500),belt=(530+150,284,700,292),cap=(632,44,668,56),hand=(748,300,765,320)),A=dict(chest=(1080,160,1160,240),skirt=(1080,350,1160,430)),C=dict(chest=(140,160,230,240),skirt=(150,330,230,420)))
a=im('orig'+'day'); b=im(sys.argv[1] if len(sys.argv)>1 else 'day')
for t in 'ABC':
    for k in M[t]:
        f=lambda i,x: np.median(i[x[1]:x[3],x[0]:x[2]].reshape(-1,3),0); p,q=f(a,D['day'][t][k]),f(b,M[t][k]); L=np.array([.2126,.7152,.0722]); print(t,k,'sprite',p.astype(int),'ours',q.astype(int),'luma ratio',round((q@L)/max(p@L,1),2))
