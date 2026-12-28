"""grid.py: raw stand frames enlarged with a pixel grid, to pick landmark rows by eye (work/measure/grid_*.png)."""
from PIL import Image, ImageDraw
import numpy as np, sys
P=__file__.rsplit('/scripts',1)[0]; K=8
for v in (sys.argv[1:] or ['sa0','sa1','sa2','sa3','sa4']):
    im=Image.open(f'{P}/review/lead_native/raw/m286{v}_a.png').convert('RGBA'); a=np.array(im)[...,3]>0
    y=np.where(a.any(1))[0]; x=np.where(a.any(0))[0]; print(v,'rows',y[0],y[-1],'cols',x[0],x[-1],'height',y[-1]-y[0]+1)
    x0,y0=x[0]-2,y[0]-2; c=im.crop((x0,y0,x[-1]+3,y[-1]+3)); bg=Image.new('RGBA',c.size,(105,105,115,255)); bg.alpha_composite(c); b=bg.resize((c.width*K,c.height*K),0); 
    b=Image.fromarray(np.clip(255*(np.array(b)/255.)**.75,0,255).astype('u1')); d=ImageDraw.Draw(b)
    for r in range(y0,y0+c.height):
        if r%5==0: d.line([(0,(r-y0)*K),(b.width,(r-y0)*K)],(255,255,0,255) if r%10==0 else (90,90,40,255)); 
        if r%10==0: d.text((1,(r-y0)*K),str(r),(255,255,255,255))
    for q in range(x0,x0+c.width):
        if q%10==0: d.line([((q-x0)*K,0),((q-x0)*K,b.height)],(0,220,220,255)); d.text(((q-x0)*K+1,1),str(q),(255,255,255,255))
    b.save(f'{P}/work/measure/grid_{v}.png')
