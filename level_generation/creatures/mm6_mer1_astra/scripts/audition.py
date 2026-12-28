from motion import *
import rast
from PIL import Image,ImageDraw
def view(m):
    h=m.copy()
    h[:,:3,3]-=np.einsum('bij,bj->bi',h[:,:3,:3],np.array(list(pos.values())))
    v=skin(h)*.001
    return [rast.view(v,F,col,az=a,at=(0,-.08,.88),res=136,size=2.1,ss=1) for a in [0,-90]]
col=np.array([palette[c] for c in cl])
import sys
for role in sys.argv[1:] or takes:
    rows=[]
    for i in [0,1]:
        t,q=source(role,i)
        frameset=clip(role,i,True)
        rows+=list(zip(*(view(m) for m in frameset[np.linspace(0,len(frameset)-1,8).astype(int)])))
    img=Image.fromarray((np.vstack([np.hstack(r) for r in rows])*255).astype('uint8'))
    d=ImageDraw.Draw(img)
    for i in range(2):d.text((5,i*272+3),role+'  '+str(i+1))
    img.save(P/f'work/{role}.jpg',quality=90)
    print(role,flush=True)
