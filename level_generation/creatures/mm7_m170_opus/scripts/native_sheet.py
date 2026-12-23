"""Native m170 sprites: five views, all front frames by action, side frames."""
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parents[1]; N=P.parent/'mm7_m170/native'
names=sorted(p.stem for p in N.glob('m170*.png')); print(Image.open(N/(names[0]+'.png')).size,Image.open(N/(names[0]+'.png')).mode)
def spr(n):
    im=Image.open(N/f'{n}.png').convert('RGBA'); bg=Image.new('RGBA',im.size,(70,74,80,255)); bg.alpha_composite(im); return bg.convert('RGB')
def sheet(cells,cols,k,out):
    ims=[spr(c) for c in cells]; W=max(i.width for i in ims); H=max(i.height for i in ims)
    o=Image.new('RGB',(cols*W*k,-(-len(ims)//cols)*H*k),(70,74,80))
    for i,m in enumerate(ims):
        m=m.resize((m.width*k,m.height*k),Image.LANCZOS); o.paste(m,((i%cols)*W*k,(i//cols+1)*H*k-m.height))
    o.save(P/f'review/inputs/{out}.png'); print(out,o.size)
sheet([f'm170sa{v}' for v in range(5)],5,2,'native_views')
sheet([n for n in names if n.endswith('0') and n[4] in 'anfdx'],7,1,'native_front')
sheet([n for n in names if n.endswith('2') and n[4] in 'aws'],8,1,'native_side')
