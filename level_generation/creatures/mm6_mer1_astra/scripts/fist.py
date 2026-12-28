"""fist.py <out.jpg> <clip> [R|L]: the hand with sleeve and club in wrist coordinates on every frame, thumb side and back of the hand."""
import sys; AR=sys.argv[1:]; sys.argv=sys.argv[:1]
from boards import *
M=matrices(AR[1]); s=AR[2] if len(AR)>2 else 'R'; ln=np.r_[lab,np.repeat('Club',len(B))]; ks=np.isin(ln,[s+'_Palm',s+'_Sleeve']+(['Club'] if s=='R' else [])); sel=allfaces[ks[allfaces].all(1)]; rows=[]
sk_=np.r_[weights.max(1),np.ones(len(B))]
for az in (-75,100):
    r=[]
    for i,m in enumerate(M):
        w=scene(m); H=m[ids.index(f'B_{s}_Hand')]; q=(w-H[:3,3])@H[:3,:3]; far=np.linalg.norm(q,axis=1)>330; f=sel[~far[sel].any(1)]
        im=pic(rast.view(q*.001,f,colors[:len(q)],az=az,res=232,ss=1,at=(0,0,-.03),size=.42)); ImageDraw.Draw(im).text((4,3),str(i),font=font(15),fill='wheat'); r.append(im)
    rows.append(r)
n=11; k=(len(M)+n-1)//n; o=Image.new('RGB',(n*232,2*k*232))
for a,r in enumerate(rows):
    for i,im in enumerate(r): o.paste(im,(i%n*232,(a*k+i//n)*232))
o.save(AR[0],quality=92); print(AR[0],o.size)
