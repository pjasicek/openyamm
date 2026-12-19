"""Estimate the 50×25 shoulder patch at the lead's camera using both earlier captures."""
import json
from shoulder import faces,sample
from scipy.spatial.distance import pdist
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
w=Path(__file__).resolve().parents[1]/"work"
def lum(path):
    return np.asarray(Image.open(path))[:,:,:3]@[.2126,.7152,.0722]
g=lum(w.parent/'review/ingame/after_4b/01-close.png')
old=lum(w.parent/'review/ingame/after/01-close.png')
a=np.load(w/'body_uv.npz')
bd=np.load(w/'bound.npz')
s=np.load(w/'Standing_actual.npy',mmap_mode='r')
mask=faces()&(a['positions'][:,:,0].mean(1)<0)
tri=bd['tri'][a['which'][mask]]
uv=a['uv'][mask].copy()
uv[:,:,1]=1-uv[:,:,1]
yaw=3.358990865218207
angle=yaw-np.pi-np.deg2rad(12)
def proj():
    x,y,z=s[0,tri].T*.126027899
    x,y,z=x.T,y.T,z.T
    dx=-319*np.sin(yaw)-104*np.cos(yaw)+x*np.cos(angle)+y*np.sin(angle)
    dz=-319*np.cos(yaw)+104*np.sin(yaw)+y*np.cos(angle)-x*np.sin(angle)
    z-=173.
    dep=dz*np.cos(.02)-z*np.sin(.02)
    return np.stack((800+779.42*dx/dep,450-779.42*(z*np.cos(.02)+dz*np.sin(.02))/dep,dep),-1)
def field(offset,box=(1165,400,1215,425)):
    x,y,l,h=box
    py,px=np.mgrid[y:h,x:l]+.5
    xy=np.stack((px,py),-1)-offset
    out=np.zeros(xy.shape)
    depth=np.full(px.shape,np.inf)
    for p,t in zip(proj(),uv):
        ab=(xy-p[0,:2])@np.linalg.inv(p[1:,:2]-p[0,:2])
        bary=np.concatenate((1-ab.sum(-1,keepdims=True),ab),-1)/p[:,2]
        ok=(bary.min(-1)>=0)&(bary.sum(-1)>1/depth)
        depth[ok]=1/bary[ok].sum(-1)
        out[ok]=bary[ok]@t*depth[ok,None]
    return out,depth<np.inf
def paint(path,uv,sigma):
    im=lum(path)
    return nd.map_coordinates(nd.gaussian_filter(im,sigma),[uv[:,:,1]*2048-.5,uv[:,:,0]*2048-.5],order=1)
def widths():
    # Ignore the shaded edge and suppress isolated scratches before measuring dark patches.
    face,xyz,inside=sample('body',2048)
    steel=inside&faces()[face]
    result={}
    for label,path in [('4b',before),('4c',w.parent/'textures/figc_basecolor.png')]:
        y=lum(path)
        result[label]={}
        for side,sign in [('right',-1),('left',1)]:
            region=steel&(sign*xyz[:,:,0]>0)
            bounds,=nd.find_objects(region.astype(int))
            field=region[bounds]
            core=nd.binary_erosion(field,iterations=14)
            weights=nd.gaussian_filter(field.astype(float),4)
            low=nd.gaussian_filter(field*y[bounds],4)/np.maximum(weights,1e-6)
            dark=core&(low<np.median(low[core])-15)
            groups,count=nd.label(dark,np.ones((3,3)))
            length=0.
            for j,box in enumerate(nd.find_objects(groups),1):
                points=xyz[bounds][box][groups[box]==j]
                length=max(length,float(pdist(points).max(initial=0)))
            result[label][side]=dict(patches=count,max_mm=length,interior=stats(y[bounds][core]))
    return result

def stats(a):
    return dict(mean=float(a.mean()),spread=float(a.std()))
patch=np.s_[400:425,1165:1215]
before=w/'s4b/textures/figc_basecolor.png'
prior=w/'s4/textures/figc_basecolor.png'

# Fit only the change in material under identical lighting. Keep the measured shading of Stage 4.
if __name__=='__main__':
    delta=g[patch]-old[patch]
    coords,inside=field((0,1.4))
    assert inside.all()
    records=[]
    for sigma in [1.35,1,2]:
        neutral=paint(prior,coords,sigma)
        original=paint(before,coords,sigma)-neutral
        candidate=paint(w.parent/'textures/figc_basecolor.png',coords,sigma)-neutral
        train=np.indices(delta.shape)[1]<25
        gain=float(np.sum(original[train]*delta[train])/np.sum(original[train]**2))
        test=float(np.corrcoef(original[~train],delta[~train])[0,1])
        assert test>.85
        pred=old[patch]+gain*candidate
        row=dict(sigma=sigma,gain=gain,test_correlation=test,stage4=stats(old[patch]),
                 stage4b=stats(g[patch]),reconstructed4b=stats(old[patch]+gain*original),predicted4c=stats(pred))
        assert 100<=row['predicted4c']['mean']<=108 and 9<=row['predicted4c']['spread']<=13
        print(row)
        records.append(row)
    sizes=widths()
    print(sizes)
    assert all(v['max_mm']<=30 for v in sizes['4c'].values())
    (w.parent/'review/s4c/widths.json').write_text(json.dumps(sizes,indent=2)+'\n')
    (w.parent/'review/s4c/predictions.json').write_text(json.dumps(records,indent=2)+'\n')
