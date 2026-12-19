"""Paint the turned bronze, raised ribs and cooler cut stone on the local UV set."""
from texels import *
from PIL import Image
d=np.load(P/'work/wand_uv.npz')
face,xyz,inside=sample('wand',2048)
x,y,z=xyz.transpose(2,0,1)
a=np.arctan2(y,x)
tag=d['tags'][face]
out=P/'textures'
out.mkdir(exist_ok=True)
def save(channel,b):
    Image.fromarray(np.uint8(np.clip(b+.5,0,255))).resize((256,512),Image.Resampling.NEAREST if channel=='material_classes' else Image.Resampling.BOX).save(out/f'm426_wand_{channel}.png')
def band(q,w):return np.exp(-np.square(q/w))
spec=np.ones_like(x)
rough=np.full_like(x,.39)
color=np.zeros_like(xyz)
for k,c in dict(Bronze=(135,68,41),Knob=(214,157,60),Ring=(175,101,49),
                Cup=(185,120,56),Crystal=(133,220,207),Wing=(111,61,39)).items():
    m=tag==k
    color[m]=c
v=.84+.24*band(np.sin(a+.83),.54)+.08*np.cos(a*3+1.5)
for t in [-98,-79,-68,-63,80,86,239,247,296,305,318,339]:
    v+=.31*band(z-t,1.8)-.25*band(z-t-2.4,1.5)
v+=.19*band(z+94,5)
m=tag=='Wing'
span=[325,348,362,376,391,407,428]
center=np.interp(z,span,[25,34,42,39,44,43,52])
w=np.interp(z,span,[5,7,13,7,12,6,2.5])
b=np.interp(z,span,[16,24,29,24,25,15,2.65])
u=(abs(x)-center)/w
rib=band(u-.94,.18)+.58*band(abs(y)/b-.47,.09)+.53*band(u+.81,.15)
color[m]+=rib[m,None]*[111,90,54]
v[m]=(.91+.14*np.sin(z/5.8)-.21*band(u-.42,.21))[m]
color*=v[...,None]
m=tag=='Crystal'
# Light the whole octagonal facet together, including both triangles.
sector=np.floor(a*4/np.pi)
glint=band(np.sin(4*a),.27)+band(z-393,1.3)+band(z-371,1.3)
facet=.96+.14*np.cos(2.2*sector)+.10*(z>393)-.14*(z<371)
core=band(z-383,21)*band(x,14)
color[m]=color[m]*facet[m,None]+core[m,None]*[114,53,64]+glint[m,None]*[51,31,42]
root=(tag=='Wing')&(z<350)
color[root]=[183,118,52]+band(z[root,None]-347,1.4)*[42,29,25]
rough[m]=.19
color+=np.random.default_rng(426).normal(0,2.4,x.shape)[...,None]
assert np.min(color)>0 and set(d['tags'])==set(np.unique(tag[inside]))
iy,ix=nd.distance_transform_edt(~inside,return_indices=True,return_distances=False)
save('basecolor',color[iy,ix])
save('orm',255*np.stack((spec,rough,np.zeros_like(x)),2)[iy,ix])
save('material_classes',np.where(inside,np.where(m,6,9),0))
print(inside.mean(),np.percentile(color[inside],[1,50,99],axis=0))
