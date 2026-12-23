"""The orange strands and the plait of head seed 3 (left from the MM6 picture) take the blonde of her hair."""
import numpy as np
from PIL import Image
from scipy import ndimage
p='work/girld_orig/qwen_head.png'
im=Image.open(p).convert('RGB'); a=np.asarray(im).astype(float); H,W=a.shape[:2]; k=H/900
r,g,b=(ndimage.gaussian_filter(a[...,i],1.2) for i in range(3))
yy,xx=np.mgrid[0:H,0:W]/k
orange=(r-b>45)&(r>g*1.12)
# hair at both sides of the face and the plait; coordinates of the 900 px high sheet picture
left=(xx>95)&(xx<150)&(yy>150)&(yy<345)&(xx<128+np.clip(yy-215,0,60)*0.45)
right=(yy>150)&(yy<275)&(xx>248-np.clip(yy-215,0,60)*0.25)&(xx<305)
plait=(yy>=255)&(yy<485)&(xx>190)&(xx<300)
line=xx>(262-(yy-255)*0.33)-12
m=(orange|((r>150)&(g>120)&(r-b>15)))&(left|right|(plait&line&(xx<262-(yy-255)*0.33+60)))
m=ndimage.binary_closing(m,iterations=3)
m=ndimage.gaussian_filter(m.astype(float),2)[...,None]
lum=a@np.array([.3,.59,.11])
n=np.clip((lum-20)/(215-20),0,1)**0.85
ramp=np.array([[38,24,12],[120,88,52],[198,164,112],[246,228,188]],float)
t=np.stack([np.interp(n,[0,.35,.7,1],ramp[:,i]) for i in range(3)],2)
Image.fromarray((a*(1-m)+t*m).round().clip(0,255).astype(np.uint8)).save(p)
