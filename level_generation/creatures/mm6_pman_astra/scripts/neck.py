"""Unify the final colour around the common loop after the separate AO and contrast passes."""
import numpy as np
from PIL import Image
from texels import P,sample,neck_distance,regions
from scipy.ndimage import gaussian_filter
from portrait import grit,sat,skin
import sys
part=sys.argv[1]
im=np.array(Image.open(P/f'work/{part}_base_graded.png'))
a=np.load(P/f'work/{part}_uv.npz')
face,xyz,inside=sample(part,len(im))
mask=(a['tags']=='Neck')[face]&inside
p=xyz[mask]
distance=neck_distance(p)
x,y,z=p.T
shade=grit(x,y,z,1.3)*4+grit(x,y,z,.13)*2
shade-=sat((-y-33)/34)*7
join=skin-2+shade[:,None]
weight=sat((13-distance)/10)[:,None]
im[mask]=np.round(join*weight+im[mask]*(1-weight))
if part=='head':
    # Restore the brown undertone across the crown, strongest on the temple locks.
    # Feather the dye through the painted boundary on both sides of the hairline.
    hair=np.isin(a['tags'],['Hair','Face','Ear','Neck'])[face]&inside
    from texels import boundary
    d=boundary(a,'Hair','Neck Face Ear').query(xyz[hair],distance_upper_bound=8)[0]
    coverage=sat(.5+np.where(a['tags'][face[hair]]=='Hair',1.,-1.)*np.minimum(d,8)/13)
    x,y,z=xyz[hair].T
    side=sat((abs(x)-45)/20)
    nape=sat((y-10)/40)*(1-side)
    dye=[14,3,-6]+side[:,None]*[12,6,5]+nape[:,None]*[4,2,2]
    dye+=(side*(x<0))[:,None]*[1,3,1.65]
    strength=coverage*(sat((z-1610)/48)*.37+.63)
    im[hair]=np.clip(np.rint(im[hair]-strength[:,None]*dye),[24,13,9],255)

# The common skin gain follows the game's cheek samples, including the skin inside the V.
luma=np.array([.2126,.7152,.0722])
if part=='head':
    Y=im@luma
tags=regions(a)
m=np.isin(tags,'Hair Face Brow Ear Neck Lip Arm Hand Nail'.split())[face]&inside
x,y,z=xyz[m].T
forehead=sat((z-1640)/17)*sat((1685-z)/8)*sat((-y-55)/22)*sat((64-abs(x))/18)
im[m]=np.clip(np.rint(im[m]*1.115*(1+.05*forehead[:,None])),0,255)
if part=='head':
    # Filter inside the locks only. Tint even the light strokes, feathering into the hairline.
    alpha=np.asarray(Image.open(P/'work/hair_coverage.png'))/255.
    m=(alpha>0)&inside
    smooth=gaussian_filter(Y*alpha,1.3)[m]/gaussian_filter(alpha,1.3)[m]
    value=.5*(Y[m]+smooth)
    value=np.minimum(value,90)+32*np.tanh(np.maximum(value-90,0)/32)
    x,y,z=xyz[m].T
    saturation=.62+.083*sat((-x-14)/27)+.012*np.tanh((value-64)/30)
    tone=np.column_stack([np.ones_like(x),1-saturation*(1-19.3/60),1-saturation])
    copper=tone*(value/(tone@luma))[:,None]
    blend=alpha[m,None]
    im[m]=np.rint(copper*blend+im[m]*(1-blend))
else:
    m=np.isin(tags,['Tunic','Seam','Return','Collar'])[face]&inside
    x,y,z=xyz[m].T
    Y=im[m]@luma
    centre=np.exp(-(x/1.62)**2)*sat((z-1100)/25)*sat((1390-z)/14)
    v=sat((z-1348)/20)*sat((55-abs(x))/18)
    edge=np.where(tags[face[m]]=='Return',.92,.58)
    lift=centre*42+v*edge*np.maximum(100-Y,0)
    im[m]=np.clip(np.rint(im[m]*(1+sat((-y-50)/30)*lift/Y)[:,None]),0,255)
Image.fromarray(im).save(sys.argv[2])
