"""Calibrate against the lead's first installation and shade both sides of the actual pleats."""
from paint_detail import *
from colorsys import rgb_to_hsv
from scipy.interpolate import PchipInterpolator
from sheets import Glb
src=out/'s3c'
# Use the shipped images, since the archived S3C proofs include an earlier head pass.
v1=Glb(P/'export/mm6_dru1_astra_v1.glb')
def original(path):
    index=next(i for i,rec in enumerate(v1.json['images']) if rec['name']+'.png'==path)
    return np.array(img(v1,index))
res=out/'s4b'
stats={}
def describe(c):
    h,s,_=rgb_to_hsv(*c)
    return dict(rgb=np.round(c,2).tolist(),Y=round(float(c@Y),2),hue=round(h*360,2),sat=round(s,3))
for camera in ('before','after'):
    image=np.asarray(Image.open(out/f'ingame/{camera}/01-close.png'))[:,:,:3]
    spots={}
    for key,(x,y,r,b) in dict(boot=(1200,785,1225,860),shaft=(1210,790,1225,842),hair=(1240,455,1250,495),
                              bracer=(1197,593,1207,617),belt=(1234,579,1242,588)).items():
        spots[key]=describe(image[y:b,x:r].mean((0,1)))
    stats[camera]=spots
stats['predicted']={}
def forecast(name,after,before,sky):
    observed=np.array(stats['after'][name]['rgb'])
    factor=after.mean(0)/before.mean(0)
    stats['predicted'][name]=describe(sky+(observed-sky)*factor)
    print(name,stats['after'][name],stats['predicted'][name],flush=True)

# The original + first-installation boot samples provide an estimate of the additive blue.
old=json.loads((src/'installed.json').read_text())['boot']['mean'][2]
blue=json.loads((src/'prediction.json').read_text())['boot']['rgb'][2]
k=old/blue
ambient=(stats['before']['boot']['rgb'][2]-k*stats['after']['shaft']['rgb'][2])/(1-k)
stats['blue_offset']=ambient
assert 8<ambient<16
path='dru1_basecolor.png'
f,p,inside=sample('body',2048)
tag=tags[f]
before=original(path)
base=before.astype(float)
for group,spot in [('Boot','shaft'),('Cuff',None),('Bracer','bracer'),('Belt','belt')]:
    m=tag==group
    base[m]*=([.798,.744,.414] if group in ('Bracer','Belt') else [.965,.908,.544])
    if spot:forecast(spot,base[m&inside],before[m&inside],np.array([0.,0.,ambient]))
boot=stats['predicted']['shaft']
for item in stats['predicted'].values():assert 46<=item['Y']<=52 and 14<=item['hue']<=18

# Project the fold centres in material space. Reverse the light and shade on the concave side.
grid=np.array(sections['Cloak'])
field=np.zeros((len(V),2))
field[grid]=np.stack(np.indices(grid.shape[1:]),axis=-1)
ramps=json.loads((src/'dru1_ramps.json').read_text())['materials'][0]['ramps']
knots=[0,1,3,4,6,7,9,10,11,13,14,16,17,19,20]
phase=PchipInterpolator(knots,np.arange(15))
for name,mid,sign in [('Cloak',87.5,1),('Lining',68.,-1)]:
    m=tag==name
    i,j=interp(body,f,p,m,field).T
    # Hold the main value down the whole hanging portion. Fade in from under the collar.
    amp=smooth((i-3.4)/3.2)
    wave=-sign*np.cos(np.pi*phase(j))
    ripple=wave*.276-.064*np.cos(2*np.pi*phase(j))
    grain=before@Y
    texture=np.clip((grain-nd.gaussian_filter(grain,1.15))[m]/mid,-.037,.037)
    value=1+amp*ripple+texture*.72
    value=np.clip(value/value[inside[m]].mean(),.635,1.22)
    base[m]=tone(np.array([20.,125.,36.]),value*mid)
    # The shared ramp maps linear luma to each tier. Measure after the lookup.
    clean=np.rint(base[m&inside]).clip(0,255)
    stats[name]={}
    for tier,stops in ramps.items():
        rgb=ramp(clean[:,None],np.broadcast_to([255,0,0],(len(clean),1,3)),stops)[:,0]
        l=rgb@Y
        stats[name][tier]=dict(Y=float(l.mean()),p01_p99=np.percentile(l/l.mean(),[1,99]).tolist())
    print(name,stats[name],flush=True)
for tier in ramps:
    outside=stats['Cloak'][tier]
    inside_mean=stats['Lining'][tier]['Y']
    assert .75<=inside_mean/outside['Y']<=.80
    for part in ('Cloak','Lining'):
        low,high=stats[part][tier]['p01_p99']
        assert .62<=low<=.70 and 1.15<=high<=1.25
changed=np.isin(tag,['Boot','Cuff','Bracer','Belt','Cloak','Lining'])
def save(image,changed,valid,path):
    fixed=original(path)
    filled=gutter_fill.pad(np.asarray(pixels(image)),valid)
    fixed[changed]=filled[changed]
    assert np.array_equal(fixed[~changed],before[~changed])
    Image.fromarray(fixed).save(tex/path)
save(base,changed,inside,path)
path='dru1_head_basecolor.png'
f,p,inside=sample('head',1024)
head=np.load(w/'head_uv.npz')
tag=head['tags'][f]
before=original(path)
base=before.astype(float)
m=tag=='Hair'
base[m]*=[1.035,1.,.89]
forecast('hair',base[m&inside],before[m&inside],np.array([0.,0.,ambient]))
hair=stats['predicted']['hair']
assert 22<=hair['hue']<=26 and 82<=hair['Y']<=88 and .38<=hair['sat']<=.43
# Feather over 15 mm in 3D so the face and neck islands meet on the same skin tone.
x,y,z=p.transpose(2,0,1)
seam=np.intersect1d(T[G=='Face'],T[np.isin(G,['Neck','Skin'])])
from scipy.spatial import cKDTree
throat=np.isin(tag,['Face','Skin','Neck'])&(z>1432)&(z<1480)&(y<0)
dist=cKDTree(V[seam]*1000).query(p[throat])[0]
base[throat]=blend(np.array([221.,158.,116.]),base[throat],smooth((dist-3)/15))
save(base,m|throat,inside,path)
(res/'colours.json').write_text(json.dumps(stats,indent=2))
