"""Matched front-quarter views of the complete posed donor meshes, the MM6 surface, and the native sprites."""
from common import *
from PIL import Image,ImageDraw,ImageFont
import numpy as np
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)
view=unit(np.array([.50,.24,1.]));right=unit(np.cross([0,1,0],view));up=np.cross(view,right)
def shape(m,c,t):
    v=[];tr=[];at=0
    for pos,faces in m.skinned_positions(m.world(m.sample(c,t))):
        tr.append(faces+at);v.append(pos);at+=len(pos)
    return np.vstack(v),np.vstack(tr)
def tile(v,f,ctr,scale):
    v=v-ctr;color=np.array([183,170,152])
    # Each row keeps its own fixed scale, floor and camera for every phase.
    im=Image.new('RGB',(310,186),'#33383b');draw=ImageDraw.Draw(im)
    xy=np.c_[v@right,-v@up]*scale+[155,93]
    verts=v[f];n=unit(np.cross(verts[:,1]-verts[:,0],verts[:,2]-verts[:,0]));light=.32+.68*abs(n@unit(np.array([-.45,.85,.67])))
    for j in np.argsort((verts@view).mean(1)):draw.polygon([tuple(p) for p in xy[f[j]]],fill=tuple((color*light[j]).astype(int)))
    return im.resize((155,93),Image.Resampling.LANCZOS)
out=Image.new('RGB',(1070,1030),'#25292b');d=ImageDraw.Draw(out)
models=[Model(Glb(next((P/f'work/donors/{n}').glob('*.glb')))) for n in ('SPIDER','SPIDER2')]+[Model(Glb(OLD)),Model(Glb(OUT))]
for group,(title,times) in enumerate([('Bite',[0,.18,.272,.375,.442,.65]),('Travel',[0,.16,.33,.50,.66,.83])]):
    y=group*511;d.text((6,y+3),title,font=font,fill='white')
    for j,t in enumerate(times):
        x=136+155*j;d.text((x+3,y+3),f'{t:.3f} '+('s' if not group else 'cycle'),font=font,fill='#dbcdaa')
        c='at' if group==0 else 'wa';fr=min(5,round(t/(.75 if not group else 1)*5))
        n=P.parent/'mm6_spi1/native_variants'/('spi1'+c+'abcdef'[fr]+('0' if not group else '1')+'_822.png')
        im=Image.open(n).convert('RGBA');im.thumbnail((150,90));out.paste(im,(x+(155-im.width)//2,y+26),im)
        for i,m in enumerate(models):
            n='Hattack1' if i<2 else 'Attack'
            if group:n=['Walk','walk','Walk2','Walk2'][i]
            end=m.clip_times(n)[-1]
            st=(t*end if group else np.interp(t,[0,.442,.75],[0,[.64,.409][i],end]) if i<2 else t)
            v,f=shape(m,n,st);v0,_=shape(m,n,0)
            ctr=(v0.max(0)+v0.min(0))/2;sc=243/max(np.ptp(v0@right),np.ptp(v0@up)*1.6)
            out.paste(tile(v,f,ctr,sc),(x,y+112+i*98))
    for j,label in enumerate(['MM6 sprite','LoMM SPIDER','LoMM SPIDER2','Approved MM6','Fitted MM6']):d.text((5,y+55+j*98),label,font=font,fill='white')
out.save(P/'review/donors.jpg',quality=92)
