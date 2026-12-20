"""Lift only the existing weave and diagonal tension lines. Leave the accepted masters read-only."""
from plates import *
from texels import sample
from grade import band,scale
import shutil
out=tex/'final'
out.mkdir(exist_ok=True)
for path in maps.iterdir():
    if path.name!='body_basecolor.png':shutil.copyfile(path,out/path.name)
base,mask,ramps=images[0]
src=np.array(Image.open(work/'body_graded4k.png'))
f,pos,valid=sample('body',4096)
k=(np.load(work/'body_uv.npz')['tags'][f]=='Trousers')
x,y,z=pos[k].T
u=abs(x)
i,j=np.where(k)
weave=np.sin(i*1.12+.05*np.cos(j*.3))*np.sin(j*1.03+.16*np.sin(i*.17))
# Keep the S3 knee, ankle and hip directions, bringing out their narrow ridges.
fold=band(z,548,85)*np.sin(.159*z+.051*u+.039*y)
fold+=band(z,182,43)*np.sin(.188*z-.086*u+.03*y)
fold+=band(z,844,58)*np.sin(.091*z+.052*u)
fold*=1+.24*np.sin(.046*u+.013*z)
gain=8*weave+3.45*fold+.72*(src[k,0].astype('f')-130).clip(-4,4)
gain-=gain.mean()
src[k]=scale(src[k]+gain[:,None])
from scipy.ndimage import distance_transform_edt
iy,ix=distance_transform_edt(~valid,return_distances=False,return_indices=True)
low=np.array(Image.fromarray(src[iy,ix]).resize((2048,2048),Image.Resampling.LANCZOS))
coverage=gf.coverage(gf.uv_triangles(P/'requests/body.glb'),2048,2048)
new=base.copy()
region=mask[:,:,0]==255
new[region]=low[region]
new=gf.pad(new,coverage)
assert np.array_equal(new[~region],base[~region])
Image.fromarray(new).save(out/'body_basecolor.png')
pixels=(coverage&region)
report={}
def histogram(a):
    rgb,idx=np.unique(a[pixels],axis=0,return_inverse=True)
    return rgb/255.,np.bincount(idx.ravel())
hists=[histogram(a) for a in (base,new)]
for key in looks:
    values=[]
    for rgb,weight in hists:
        y=255*apply(rgb,np.tile([1.,0,0,0],(len(rgb),1)), ramps[key])@LUMA
        mean=np.average(y,weights=weight)
        values.append([float(mean),float(np.sqrt(np.average((y-mean)**2,weights=weight)))])
    drift=100*abs(values[1][0]/values[0][0]-1)
    assert drift<3 and values[1][1]>values[0][1]
    report[key]=dict(mean_sigma=values,delta_pct=drift)
print(report)
(folder/'s4/hose.json').write_text(json.dumps(report,indent=2))
panels=[]
for key in (looks[0],looks[2]):
    for center,span in (([0,0,747],629),([-117,0,567],243)):
        for version,img in [('S3',base),('Final',new)]:
            p=render(mesh,[(img,mask,ramps),images[1]],-9,center,span,435,521,key,distance=1000)
            panels.append((f'{key}   /   {version}   /   {span} mm',p))
grid('S4_hose',4,panels)
