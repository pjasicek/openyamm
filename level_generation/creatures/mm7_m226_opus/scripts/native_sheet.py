"""Native m226 sprites on grey: all views and front / three-quarter / side / back strips of every action, 4x."""
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parents[1]; N=P/'work/native'
names=sorted(p.stem for p in N.glob('m226*.png'))
def cell(n,box,k):
    im=Image.open(N/f'{n}.png'); bg=Image.new('RGBA',im.size,(70,74,80,255)); bg.alpha_composite(im); im=bg.convert('RGB').crop(box)
    return im.resize((im.width*k,im.height*k),Image.LANCZOS)
def sheet(tag,cells,cols,box,k):
    c=[cell(n,box,k) for n in cells]; w,h=c[0].size; o=Image.new('RGB',(cols*w,((len(c)+cols-1)//cols)*h))
    for i,x in enumerate(c): o.paste(x,((i%cols)*w,(i//cols)*h))
    o.save(P/f'review/inputs/native_{tag}.png'); print(tag,o.size)
b=(68,58,188,256)
for v in '01234': sheet(f'stand_{v}',[f'm226sa{v}'],1,b,7)
sheet('views',[f'm226sa{v}' for v in '01234'],5,b,3)
f=(20,30,236,256)
for a in 'anwdf':
    for v in ('02' if a in 'anw' else '0'):
        n=[x for x in names if x[4]==a and x[6]==v]; sheet(f'{a}_{v}',n+(['m226xa0'] if a=='d' else []),min(5,len(n)+(a=='d')),f,2)
