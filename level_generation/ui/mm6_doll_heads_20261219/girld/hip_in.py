"""The hip without most of the painted hand (hip_in.png), the input of prompts/hip_girld.txt."""
import sys; sys.path.insert(0,'.')
import numpy as np, doll
from PIL import Image
from scipy import ndimage
p=np.asarray(doll.pose_picture(45,'work/girld_orig/asm',(60,47),'B',(52,48,44)).crop((160,290,288,450))).astype(float)
# rough cover of the painted hand: skin -> trouser brown, so the repaint has no hand to follow
r,g,b=(p[...,i] for i in range(3)); yy,xx=np.mgrid[0:p.shape[0],0:p.shape[1]]
box=(xx>52)&(xx<94)&(yy>45)&(yy<112)
skin=box&(r>95)&(b>52)&(r-b>25)
skin=ndimage.binary_dilation(ndimage.binary_closing(skin,iterations=4),iterations=3)
skin=skin&box&(np.abs(p-[52,48,44]).max(2)>12)
n=ndimage.gaussian_filter(skin.astype(float),1)[...,None]
cloth=(g>r+4)&~skin
near=ndimage.distance_transform_edt(~cloth,return_distances=False,return_indices=True)
f=ndimage.gaussian_filter(p[near[0],near[1]],(5,3,0)); q=p*(1-n)+f*n
Image.fromarray(q.clip(0,255).astype(np.uint8)).resize((1024,1280),Image.LANCZOS).save('work/girld_orig/hip_in.png')
