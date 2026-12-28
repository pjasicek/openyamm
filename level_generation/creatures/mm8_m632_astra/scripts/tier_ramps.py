"""Fit one set of stops per dye bath. The source ACT tables include directional shadows."""
from native import *
from pathlib import Path
assert (P/'work/uv/FROZEN').exists()
T=P/'textures'
mask=np.array(Image.open(T/'mm8_m632_region_mask.png'))
base=np.array(Image.open(T/'mm8_m632_basecolor.png'))
classes=np.array(Image.open(T/'mm8_m632_material_classes.png'))
coeff=np.array([.2126,.7152,.0722])
lum=(base/255.)**2.2@coeff
regions={
    'bracer':[94,95,96,97,98,99,100,102,107,109,110,111,112,113,114],
    'apron and pale edges':[24,28,29,30,31,32,34,35,36,37,38,39,43,44,46,48,49,50,52,53,55],
    'sleeve and back':[63,64,67,68,69,71,72,73,75]}
ramps={'m632_'+k:[] for k in 'abc'}
for i,(region,indices) in enumerate(regions.items()):
    m=(mask[:,:,i]>220)&(classes>0)
    lo,hi=np.percentile(lum[m],[2,98])
    # Keep the accepted sleeve transfer function when repainting the shared back panel.
    if i==2:lo,hi=.012446595670833425,.16259557186805448
    print(region,m.sum(),lo,hi)
    assert 0<=lo<hi<=1 and not np.any(mask.sum(axis=2)>256)
    for k,pal in zip(ramps,palettes):
        rgb=pal[indices]/255.
        rgb=rgb[np.argsort(rgb**2.2@coeff)]
        stops=np.linspace(0,len(rgb)-1,16)
        srgb=np.stack([np.interp(stops,np.arange(len(rgb)),channel) for channel in rgb.T],1)
        scale=[.99,1.31,1.32][i]
        if i==1 and k=='m632_a':scale=[1.05,1.,.90]
        colors=np.minimum(1,srgb*scale)**2.2
        ramps[k].append(dict(range=[lo,hi],colors=colors.round(6).tolist()))
        print(k,'middle colour',np.rint(colors[8]**(1/2.2)*255))
meta=dict(palette_ids=[633,634,635],indices=regions,ramps=ramps,materials=[dict(base='Body',prefix='Body',mask='mm8_m632_region_mask.png',ramps=ramps)])
(T/'mm8_m632_ramps.json').write_text(json.dumps(meta,indent=2)+'\n')
