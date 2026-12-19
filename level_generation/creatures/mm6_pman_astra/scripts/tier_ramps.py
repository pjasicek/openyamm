"""Sample the changed pixels in the original frames separately in each of the three native palettes."""
from pathlib import Path
import numpy as np,sys,json
from PIL import Image
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
import region_variants as rv
tex=P/'textures'
native=P.parent/'mm6_pman/native_variants'
names=['pman_a','pman_b','pman_c']
ids=[798,799,800]
samples=[]
for f in sorted(native.glob('*_798.png')):
    rgb=np.stack([np.asarray(Image.open(str(f).replace('_798',f'_{i}')).convert('RGBA')) for i in ids],2)
    changed=(rgb[:,:,0,3]>0)&(rgb[:,:,0,:3]!=rgb[:,:,1,:3]).any(-1)
    samples.append(rgb[changed,:,:3])
pixels=np.concatenate(samples)
from texels import sample
mask=np.asarray(Image.open(tex/'pman_region_mask.png').resize((2048,2048),Image.Resampling.BILINEAR))
core=(mask[:,:,0]>250)&sample('body',2048)[2]
lum=rv.luminance(np.asarray(Image.open(P/'work/before_s4b/textures/pman_basecolor.png'))[core]/255.)
lo,mid,hi=np.percentile(lum,[.4,50,99.6])
assert lo<mid<hi
# Keep the input range and A fixed, scale B and C by the measured in-game deficits.
gain=dict(pman_a=1.10,pman_b=1.20,pman_c=1.43)
ramps={}
stats={}
for label,values in zip(names,pixels.transpose(1,0,2)):
    colours,counts=np.unique(values,axis=0,return_counts=True)
    order=np.argsort(rv.luminance(colours/255.))
    colours,counts=colours[order],counts[order]
    stats[label]={'native':colours.tolist(),'frequency':counts.tolist()}
    # Estimate hue by smoothing nearby shades in that tier's own luma order.
    y=colours@rv.LUMA
    median=np.median(values@rv.LUMA)
    target=median*(np.linspace(lo,hi,16)/mid)**.49
    w=np.exp(-.5*((target[:,None]-y)/11)**2)*counts
    stops=w@colours/w.sum(1,keepdims=True)
    stops*=target[:,None]/(stops@rv.LUMA)[:,None]
    # Pull the dyes toward the installed chest hue without losing native luma or shade order.
    tint=np.array(json.loads((P/'review/s3/tunic.json').read_text())['before'][label[-1].upper()]['rgb'])
    factor={'pman_a':.39,'pman_b':.84,'pman_c':.45}[label]
    stops=(1-factor)*stops+factor*target[:,None]*tint/(tint@rv.LUMA)
    stops*=gain[label]
    linear=rv.srgb_to_linear(np.minimum(1,stops/255.))
    assert np.all(np.diff(linear@rv.LUMA)>0)
    ramps[label]=[{'range':[lo,hi],'colors':linear.round(7).tolist()}]
    print(label,len(samples),len(values),median,lo,mid,hi,stops[[0,8,15]].round())
result={'variants':names,'materials':[dict(base='pman_a',prefix='pman',mask='pman_region_mask.png',ramps=ramps)],
        'palette_ids':ids,'source_frames':len(samples),'pixels':len(pixels),'albedo_multiplier':gain}
(tex/'pman_ramps.json').write_text(json.dumps(result,indent=2))
(P/'review/s3/palettes.json').write_text(json.dumps(stats))
