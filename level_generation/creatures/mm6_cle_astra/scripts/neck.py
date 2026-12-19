"""Join the two skin sets after grading. Preserve detail while lifting the eye sockets."""
from PIL import Image
import numpy as np,sys
from texels import P,sample,neck_distance,regions
from portrait import sat,skin,grit
part=sys.argv[1]
im=np.array(Image.open(P/f'work/{part}_base_graded.png'),float)
face,xyz,inside=sample(part,len(im))
tags=regions(np.load(P/f'work/{part}_uv.npz'))
if part=='head':
    m=np.isin(tags,['Face','Brow','Ear','Lash','Eye','Pupil','Iris'])[face]
    x,y,z=xyz[m].T*1750/1578
    eyes=np.exp(-((abs(x)-29)/23)**4-((z-1633)/12)**2)*sat((-y-55)/22)
    bridge=np.exp(-((abs(x)-10)/7)**2-((z-1636)/9)**2)*sat((-y-63)/22)
    im[m]+=eyes[:,None]*[2,1,0]+bridge[:,None]*[9,8,7]
    hollow=np.exp(-((abs(x)-16)/9)**2-((z-1620)/12)**2)*sat((-y-74)/23)
    im[m]+=hollow[:,None]*[23,17,13]
    coverage=np.asarray(Image.open(P/'work/hair_coverage.png'))/255.
    im*=1-coverage[...,None]*np.array([.177,.17,.182])
    iris=(tags=='Iris')[face]
    im[iris]=.69*im[iris]+.31*im[iris].mean(1,keepdims=True)
else:
    m=np.isin(tags,['Hand','Nail','Arm'])[face]
    im[m]-=[5,6,6]
mask=(tags=='Neck')[face]
p=xyz[mask]
distance=neck_distance(p)
x,y,z=p.T
# The two atlases sample the same pores at different densities. Taper their contrast across the join.
noise=grit(x,y,z,1.3)*2+grit(x,y,z,.13)*2
falloff=sat((distance-4)/5)
join=skin-3+(noise*falloff+noise.clip(-1,1)*(1-falloff))[:,None]
weight=sat((13-distance)/10)[:,None] if part=='head' else 1
im[mask]=join*weight+im[mask]*(1-weight)
# Soft shadow below the jaw. Same physical falloff on both sides of the atlas split.
im[mask]*=1-.145*sat((1386-z)/15)[:,None]
Image.fromarray(np.rint(im).clip(0,255).astype('uint8')).save(sys.argv[2])
