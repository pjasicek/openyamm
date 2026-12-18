"""Remove the difference between the two independent AO/grade passes at the jaw."""
import sys
import numpy as np
from PIL import Image
from texels import P,sample
part=sys.argv[1]
head=part=='head'
n=1024 if head else 2048
face,pos,_=sample(part,n)
tags=np.load(P/f'work/{part}_uv.npz')['tags']
file=P/'textures'/('pfem_head_basecolor.png' if head else 'pfem_basecolor.png')
pixels=np.array(Image.open(file))
x,y,z=pos.transpose(2,0,1)
region=(tags==('Face' if head else 'Neck'))[face]&(y<43)&(z<1460)&(z>1395)
fade=np.clip((1459-z)/16 if head else (z-1396)/22,0,1)*np.clip((43-y)/15,0,1)
tone=np.array([215,158,124])
pixels[region]=np.rint(pixels[region]+(tone-pixels[region])*fade[region,None])
assert np.all(pixels[region&(fade==1)]==tone)
Image.fromarray(pixels).save(file)
