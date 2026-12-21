"""s85_2 laid exactly over frame 01 (Qwen paints it a little shifted): scale and shift by edges, then master.png."""
import numpy as np
from PIL import Image
from scipy import ndimage, optimize
W='work/girld_face/'
a=np.asarray(Image.open(W+'in_face.png').convert('L')).astype(float)
q=Image.open(W+'master_raw.png').convert('RGB').resize((708,948),Image.LANCZOS)
b=np.asarray(q.convert('L')).astype(float)
g=lambda v: ndimage.gaussian_filter(ndimage.gaussian_gradient_magnitude(v,4),3)
ga,gb=g(a)[::3,::3],g(b)[::3,::3]
win=(slice(70,285),slice(35,205))
def warp(img,p,o=1):
    s1,s2,tx,ty=p; return ndimage.affine_transform(img,[s1,s2],[ty,tx],order=o,mode='nearest')
def cost(p): return -np.corrcoef(warp(gb,(p[0],p[1],p[2]/3,p[3]/3))[win].ravel(),ga[win].ravel())[0,1]
def search(dx,dy):
    start=[1,1,dx,dy]
    simplex=[start,[1.03,1,dx,dy],[1,1.03,dx,dy],[1,1,dx+10,dy],[1,1,dx,dy+10]]
    return optimize.minimize(cost,start,method='Nelder-Mead',options=dict(initial_simplex=simplex,xatol=1e-4))
best=min((search(dx,dy) for dx in(-10,0,10) for dy in(-10,0,10)),key=lambda r:r.fun)
print('before',cost([1,1,0,0]),'after',best.fun,best.x)
arr=np.asarray(q).astype(float); out=np.dstack([warp(arr[...,c],best.x) for c in range(3)])
Image.fromarray(out.clip(0,255).astype(np.uint8)).save(W+'master.png')
