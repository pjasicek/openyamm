"""Show the rest skeleton and the independent source proportions, registered at the hips."""
from clay import *
from motion import H,B,keys,bind,src,digits,frames,sides
import json
V=surface['v']
# Direct closed-shell parity. Cast skew rays to avoid the mirrored loops.
def inside(v):
    a,b,c=V[tri].transpose(1,0,2)
    d=np.array([.643,.37,.853])
    e,f=b-a,c-a
    p=np.cross(d,f)
    det=(p*e).sum(1)
    t=v-a
    q=np.cross(t,e)
    den=np.where(abs(det)<1e-14,np.inf,det)
    u=(t*p).sum(1)/den
    w=(q@d)/den
    h=(f*q).sum(1)/den
    return bool(np.sum((u>=0)&(w>=0)&(u+w<=1)&(h>0))%2)

def line(draw,project,a,b,color,width):
    x,y=project([a,b])[:,:2]
    draw.line([tuple(x),tuple(y)],fill=color,width=width)
    for u,v in [x,y]:
        draw.ellipse((u-width,v-width,u+width,v+width),fill=color)
def finger(k): return k.startswith(digits)
miss=[]
tests=0
for k in keys:
    if k.startswith(('Plait','Skirt')): continue
    for f in (.1,.5,.9):
        tests+=1
        if not inside(H[k]*(1-f)+B[k]*f): miss.append([k,f])
print(tests,'outside',miss)
sheet=Image.new('RGB',(1740,1110))
for j,a in enumerate((0,90,153)):
    im,project=render(V,a,580,1110,eye=.83,center=(0,0,.83),distance=6,span=1.98)
    draw=ImageDraw.Draw(im)
    for k,i in src.items():
        h=H['Pelvis']+bind[i,:3,3]
        end=H['Pelvis']+bind[{1:38,58:60,64:66}.get(i,i+1),:3,3]
        line(draw,project,h,end,'#f3a268',2)
    for k in keys:
        line(draw,project,H[k],B[k],'#64a4ca' if k.startswith(('Plait','Skirt')) else '#45e8c2',1 if finger(k) else 3)
    draw.text((10,12),'Astra  /  fit in green, dress and hair in blue, MM9 in orange',fill='#e8ddc6')
    sheet.paste(im,(j*580,0))
sheet.save(folder/'G3_body.png')
sheet=Image.new('RGB',(1520,940))
for j,(side,s) in enumerate(sides):
    ax,n=frames[side].T[:2]
    center=H['Hand'+side]+ax*.08
    im,project=render(V,0,760,940,center=center,span=.231,up=-ax,direction=n*1.6)
    draw=ImageDraw.Draw(im)
    for k in keys:
        if k=='Hand'+side or (finger(k) and k[-2]==side):
            line(draw,project,H[k],B[k],'#22796b',5)
            line(draw,project,H[k],B[k],'#77ffdd',2)
    sheet.paste(im,(j*760,0))
sheet.save(folder/'G3_hands.png')
assert not miss
