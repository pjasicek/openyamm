"""Close crops of single native frames (head, trunk, hands) and the stand in the three tier palettes."""
from pathlib import Path
import numpy as np
exec(Path(__file__).with_name('native_sheet.py').read_text().split("names=sorted")[0])
PAL=Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m472_claude/source/palettes')
def spt(n,t=None):
    if t is None: return spr(n)
    a=np.array(Image.open(N/f'{n}.bmp')); m=a!=0; p=np.frombuffer((PAL/f'pal{t}.act').read_bytes()[:768],'u1').reshape(256,3); return Image.fromarray(np.where(m[...,None],p[a],BG).astype('u1')),m
def crop(n,box,S,t=None):
    im,m=spt(n,t); ys,xs=np.nonzero(m); x0,y0,x1,y1=xs.min(),ys.min(),xs.max(),ys.max(); H=y1-y0
    c=im.crop((int(x0+box[0]*(x1-x0)),int(y0+box[1]*H),int(x0+box[2]*(x1-x0)),int(y0+box[3]*H))); return c.resize((c.width*S,c.height*S),Image.LANCZOS)
def row(cells,out,S=8):
    ims=[crop(c[0],c[1],S,*c[2:]) for c in cells]; o=Image.new('RGB',(sum(i.width+10 for i in ims),max(i.height for i in ims)),BG); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width+10
    o.save(P/f'review/inputs/{out}.png'); print(out,o.size)
if __name__=='__main__':
    row([('m472Sa0',(.3,0,.7,.26),t) for t in (473,474,475)],'zoom_head_tiers',14)
    row([(f'm472Sa{v}',(.2,0,.8,.28),473) for v in '01234'],'zoom_head_views',9)
    row([('m472Sa0',(0,0,1,1),t) for t in (473,474,475)],'zoom_tiers',5)
    row([('m472Sa0',(0,.1,1,.55),473),('m472Sa1',(0,.1,1,.55),473),('m472Sa2',(0,.1,1,.55),473)],'zoom_trunk',8)
