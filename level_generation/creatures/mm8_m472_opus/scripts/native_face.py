"""The face alone, very large, in the frames that show it best."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from native_zoom import *
def face(n,S=22,t=473,h=.155,w=30):
    im,m=spt(n,t); ys,xs=np.nonzero(m); y0=ys.min(); H=int(h*192); top=m[y0:y0+H]; cx=int(np.nonzero(top.any(0))[0].mean())
    c=im.crop((cx-w//2-2,y0+2,cx+w//2+6,y0+H+6)); return c.resize((c.width*S,c.height*S),Image.BICUBIC)
def out(ns,o):
    ims=[face(n) for n in ns]; q=Image.new('RGB',(sum(i.width+8 for i in ims),max(i.height for i in ims)),BG); x=0
    for i in ims: q.paste(i,(x,0)); x+=i.width+8
    q.save(P/f'review/inputs/{o}.png'); print(o,q.size)
out(['m472Sa0','m472Sa1','m472Sa2'],'face_1'); out(['m472Ah0','m472Na1','m472Wc1'],'face_2')
