"""Smooth outline and a white blouse in the head/ layers -> white/ (only
Qwen's input)."""
import sys; sys.path.insert(0,'.')
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import poses, doll
w=Path('work/girld_orig'); poses.BODY_POINT=(60,47)
names=poses.assets(45); pts=poses.geometry(45)
import json
boxes=json.loads((w/'poses/poses.json').read_text()); print(boxes)
out=w/'white'; out.mkdir(exist_ok=True)
b=np.asarray(Image.open(w/'head/grldbod.png')).astype(float)
r,g,bl=(ndimage.gaussian_filter(b[...,c],0.8) for c in range(3))
rows=np.arange(b.shape[0])[:,None]
green=(g>r-2)&(rows>90)&(rows<206)&(b[...,3]>0)
green&=~((bl>r+18)&(rows<95))
lum=b[...,:3].mean(2)
soft=ndimage.gaussian_filter(lum,1.2)
white=np.clip(120+soft*0.95,0,238)
m=ndimage.gaussian_filter(ndimage.binary_closing(green,iterations=2).astype(float),0.8)[...,None]
b[...,:3]=b[...,:3]*(1-m)+white[...,None]*np.array([1,0.985,0.95])*m
Image.fromarray(b.round().clip(0,255).astype(np.uint8),'RGBA').save(out/'grldbod.png')
for k,a in names.items():
    if k!='bod': Image.open(w/'head'/f'{a}.png').save(out/f'{a}.png')
for P,keys in poses.POSES.items():
    c=Image.new('RGBA',(350,756))
    for k in ('bod',)+keys:
        c.alpha_composite(poses.placed(Image.open(out/f'{names[k]}.png').convert('RGBA'),pts[k],(350,756)))
    a=np.asarray(c).astype(float); solid=a[...,3]>200
    core=ndimage.binary_erosion(solid,iterations=1)
    idx=ndimage.distance_transform_edt(~core,return_distances=False,return_indices=True)
    rgb=a[...,:3][idx[0],idx[1]]
    big=np.stack([ndimage.zoom(rgb[...,i],3,order=1,grid_mode=True,mode='nearest') for i in range(3)],2)
    al=ndimage.zoom(ndimage.gaussian_filter(solid.astype(float),1.6),3,order=1,grid_mode=True,mode='nearest')
    al=np.clip((al-0.5)*4+0.5,0,1)[...,None]
    pic=big*al+128*(1-al)
    Image.fromarray(pic.round().clip(0,255).astype(np.uint8)).save(w/f'full_{P}.png')
    Image.fromarray((al[...,0]*255).astype(np.uint8)).save(w/f'mask_full_{P}.png')
    ref=Image.open(w/f'poses/in_pose{P}.png').size
    x0,y0=boxes[P][:2] if isinstance(boxes[P],list) else (boxes[P]['x'],boxes[P]['y'])
    box=(x0*3,y0*3,x0*3+ref[0],y0*3+ref[1])
    Image.fromarray(pic.round().clip(0,255).astype(np.uint8)).crop(box).save(w/f'poses/smooth_pose{P}.png')

    Image.open(w/f'mask_full_{P}.png').crop((x0*3,y0*3,x0*3+ref[0],y0*3+ref[1])).save(w/f'poses/mask_{P}.png')
