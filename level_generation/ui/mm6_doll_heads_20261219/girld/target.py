"""Target layers for girld: girlb's approved arms and body outline (same masks), girld's own outline
from the neck up."""
import sys; sys.path.insert(0,'.')
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import conform, poses
w=Path('work/girld_orig'); t=w/'target'; t.mkdir(exist_ok=True)
poses.BODY_POINT=(60,47)
src,dst=poses.assets(41),poses.assets(45)
load=lambda a: Image.open(poses.ICONS/f'{a}.png').convert('RGBA')
for k in src:
    if k!='bod': load(src[k]).save(t/f'{dst[k]}.png')
own=np.asarray(conform.original(dst['bod'])).astype(float)
other=np.asarray(load(src['bod'])).astype(float); print(other.shape)
solid=own[...,3]>127
# smooth, only inward: blur the stairs and cut a little inside
s=ndimage.gaussian_filter(solid.astype(float),2.2)
own_a=np.clip((s-0.56)*4+0.5,0,1)*255*(own[...,3]>0)
rows=np.arange(own.shape[0])[:,None]
yy,xx=np.mgrid[0:own.shape[0],0:own.shape[1]]
mix=np.where(xx>=104,np.clip((rows-168)/6,0,1),np.clip((rows-196)/5,0,1))
a=own_a*(1-mix)+other[...,3]*mix
own[...,3]=a
Image.fromarray(own.clip(0,255).astype(np.uint8),'RGBA').save(t/'grldbod.png')
pts=poses.geometry(45)
for P,keys in poses.POSES.items():
    c=Image.new('RGBA',(350,756))
    for k in ('bod',)+keys: c.alpha_composite(poses.placed(Image.open(t/f'{dst[k]}.png'),pts[k],(350,756)))
    ref=Image.open(w/f'poses/in_pose{P}.png').size
    x0={'A':50}.get(P,86); m=c.getchannel('A').crop((x0,94,x0+ref[0]//3+1,94+ref[1]//3+1))
    m.resize((m.width*3,m.height*3),Image.BICUBIC).crop((0,0)+ref).save(w/f'poses/mask_{P}.png')
