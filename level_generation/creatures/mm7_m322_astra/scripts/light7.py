"""Reduce the broad directional cast, preserving each side's own detail and feature placement."""
from jaw import rest,original,src,W,P,T
from textured import view,basis,uv,layers
from finish_head import smooth,at,mix
from texels import sample
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

def paint():
    def read(kind):
        return np.array(Image.open(src/f'textures/head_{kind}.png'))
    rgb,mask=read('basecolor'),read('region_mask')
    atlas=np.load(W/'head_uv.npz')
    face,xyz,_=sample('head',1024)
    tags=atlas['tags'][face]
    x,y,z=xyz.transpose(2,0,1)
    # Measure opposite sides in an aligned front projection. Filter only their difference.
    camera=view(rest,T,original,basis(0),[0,-25,1615],2.65,550,654,0,uv[:len(T)],layers[:len(T)],2)
    flat=np.asarray(camera([[rgb],[rgb]],flat=True),float)
    cast=flat[:,::-1]-flat
    field=.68*gaussian_filter(cast,(9,9,0))+.32*gaussian_filter(cast,(4,4,0))
    front=(y<-33)&(abs(x)<54)&(z>1548)&(z<1676)&~np.isin(tags,['Hair','Ear'])
    q=x[front]
    h=z[front]
    amount=smooth((54-abs(q))/12)*smooth((-y[front]-33)/23)*smooth((h-1548)/14)*smooth((1676-h)/15)
    shift=at(field,274.5+q*2.65,326.5-(h-1615)*2.65)
    a=rgb[front].astype(float)
    keep=.25+.75*smooth((a[:,1]-12)/58)
    gain=np.where(q<0,.52,.42)
    rgb[front]=np.rint(a+shift*(amount*gain*keep)[:,None]).clip(0,255)

    # Feather only the existing hair side of the root. A soft contact shadow meets it on the skin.
    edge=rest[[773,786,801,942,943,944]]
    root=cKDTree(np.linspace(edge[:-1],edge[1:],160).reshape(-1,3))
    zone=(abs(x)>30)&(y>22)&(z>1560)&(z<1626)
    points=xyz[zone]
    points[:,0]=abs(points[:,0])
    d=root.query(points)[0]
    q,b,h=points.T
    fall=smooth((h-1560)/16)*smooth((1626-h)/21)*smooth((q-30)/18)
    contact=fall*np.exp(-(d/9)**2)
    hair=tags[zone]=='Hair'
    hue=rgb[zone].astype(float)
    hue*=1-(.24*contact*~hair)[:,None]
    strand=np.sin(1.7*q+.54*h)+.6*np.cos(2.4*b+.63*h)
    taper=fall*smooth((6.4-d+.46*strand)/5.7)
    hue=mix(hue,[137,94,76],taper*np.where(hair,1.,.32))
    rgb[zone]=np.rint(hue).clip(0,255)
    mask[zone,1]=np.rint(mask[zone,1]*(1-taper))
    return rgb,mask

if __name__=='__main__':
    for name,pixels in zip(['basecolor','region_mask'],paint()):
        Image.fromarray(pixels).save(P/f'textures/head_{name}.png')
