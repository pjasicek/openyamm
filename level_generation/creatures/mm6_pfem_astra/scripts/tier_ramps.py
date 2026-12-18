"""Sample the changed pixels in the original frames separately in each of the three native palettes."""
from pathlib import Path
import numpy as np,sys,json
from PIL import Image
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
import region_variants as rv
tex=P/'textures'
native=P.parent/'mm6_pfem/native_variants'
names=['pfem_a','pfem_b','pfem_c']
ids=[786,787,788]
mask=np.asarray(Image.open(tex/'pfem_region_mask.png').resize((2048,2048),Image.Resampling.BILINEAR))
core=(mask.max(-1)>250)&np.load(P/'work/body_core.npy')
lum=rv.luminance(np.asarray(Image.open(tex/'pfem_basecolor.png'))[core]/255.)
lo,hi=np.percentile(lum,[2,98])
assert hi-lo>.01
hem=rv.luminance(np.asarray(Image.open(tex/'pfem_basecolor.png'))[core&(mask[:,:,1]>250)]/255.)
bands=[]
samples=[]
for f in sorted(native.glob('*_786.png')):
    rgb=np.stack([np.asarray(Image.open(str(f).replace('_786',f'_{i}')).convert('RGBA')) for i in ids],2)
    changed=(rgb[:,:,0,3]>0)&(rgb[:,:,0,:3]!=rgb[:,:,1,:3]).any(-1)
    samples.append(rgb[changed,:,:3])
    if f.name.startswith('pfemsta'):
        lower=changed&(np.arange(len(rgb))[:,None]>.75*len(rgb))
        bands.append(rgb[lower,0,:3])
pixels=np.concatenate(samples)
ramps={}
stats={}
for label,values in zip(names,pixels.transpose(1,0,2)):
    colours,counts=np.unique(values,axis=0,return_counts=True)
    order=np.argsort(rv.luminance(colours/255.))
    colours,counts=colours[order],counts[order]
    # Smooth nearby palette entries to limit false contouring. Rare near-white dithering is not a garment tone.
    q=np.linspace(0,1,len(colours))
    w=np.exp(-.5*((q[None,:]-np.linspace(.09,.40,16)[:,None])/.066)**2)*counts**.5
    stops=w@colours/w.sum(1,keepdims=True)
    # Match the warmer olive in 01 under the same light as the other two native palettes.
    if label=='pfem_a':
        stops=stops*[1.10,1,1.08]
    linear=rv.srgb_to_linear(np.minimum(1,1.40*stops/255.))
    assert np.all(np.diff(linear@rv.LUMA)>0)
    ramps[label]=[{'range':[lo,hi],'colors':linear.round(7).tolist()}]
    # Use a second region for the two stripes. Preserve 787 and 788 on their original scale.
    if label=='pfem_a':
        target=np.median(np.concatenate(bands),0)
        low,mid,high=np.percentile(hem,[2,50,98])
        span=min(high-mid,mid-low)
        stops=target[None,:]*np.linspace(.78,1.22,16)[:,None]
        ramps[label].append(dict(range=[mid-span,mid+span],colors=rv.srgb_to_linear(stops/255.).round(7).tolist()))
        print('786 hem',len(np.concatenate(bands)),target)
    else:
        ramps[label].append(ramps[label][0])
    stats[label]={'native':colours.tolist(),'frequency':counts.tolist()}
    print(label,lo,hi,(1.40*stops[[0,8,15]]).round())
result={'variants':names,'materials':[dict(base='pfem_a',prefix='pfem',mask='pfem_region_mask.png',ramps=ramps)],
        'palette_ids':ids,'source_frames':len(samples),'pixels':len(pixels),'albedo_multiplier':1.40}
(tex/'pfem_ramps.json').write_text(json.dumps(result,indent=2))
(P/'review/palettes.json').write_text(json.dumps(stats))
