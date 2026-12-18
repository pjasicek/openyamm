"""Sample the changed pixels in the original frames separately in each of the three native palettes."""
from pathlib import Path
import numpy as np,sys,json
from PIL import Image
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
import region_variants as rv
tex=P/'textures'
native=P.parent/'mm6_fmp/native_variants'
names=['fmp_a','fmp_b','fmp_c']
ids=[789,790,791]
samples=[]
for f in sorted(native.glob('*_789.png')):
    rgb=np.stack([np.asarray(Image.open(str(f).replace('_789',f'_{i}')).convert('RGBA')) for i in ids],2)
    changed=(rgb[:,:,0,3]>0)&(rgb[:,:,0,:3]!=rgb[:,:,1,:3]).any(-1)
    # Other indices shift by a few levels during palette quantisation.
    r,g,b=rgb[:,:,1,:3].astype(int).transpose(2,0,1)
    c=rgb[:,:,2,:3].astype(int)
    changed&=(b-r>32)&(c[:,:,0]-c[:,:,2]>45)
    samples.append(rgb[changed,:,:3])
pixels=np.concatenate(samples)
# Use the native dye near its middle value, retaining a soft range on folded cloth.
levels=np.array([152.6,146.8,123.4])
stops=np.linspace(0.12,.69,16)
scale=(stops/rv.srgb_to_linear(np.array([166/255]))[0])**.53
ramps={}
stats={}
for label,values,level in zip(names,pixels.transpose(1,0,2),levels):
    colours,counts=np.unique(values,axis=0,return_counts=True)
    stats[label]={'native':colours.tolist(),'frequency':counts.tolist()}
    y=colours@rv.LUMA
    target=np.percentile(values@rv.LUMA,55)*scale
    w=counts[None,:]*np.exp(-.5*((target[:,None]-y[None,:])/31)**2)
    if label=='fmp_c':
        # Yellow threads in sunlit native cloth. Keep orange in the shadows.
        select=colours[:,1].astype(float)/colours[:,0]
        w*=np.exp(-.5*((select[None,:]-(.67+.16*np.tanh((scale[:,None]-1)*5)))/.052)**2)
    dye=w@colours/w.sum(1,keepdims=True)
    dye*=level*scale[:,None]/(dye@rv.LUMA)[:,None]
    # Lift lavender toward white in the light. Keep the two darker dyes distinct.
    if label=='fmp_a':
        dye=.8*dye+.2*level*scale[:,None]
    linear=rv.srgb_to_linear(np.clip(dye/255,0,1))
    assert np.all(np.diff(linear@rv.LUMA)>0)
    ramps[label]=[{'range':stops[[0,-1]].tolist(),'colors':linear.round(7).tolist()}]
    print(label,dye[[0,7,15]].round())
materials=[dict(base=stem+'_a',prefix=stem,mask=stem+'_region_mask.png',ramps=ramps) for stem in ('fmp','fmp_head')]
result={'variants':names,'materials':materials,'palette_ids':ids,'source_frames':len(samples),'pixels':len(pixels)}
(tex/'fmp_ramps.json').write_text(json.dumps(result,indent=2))
(P/'review/s3b/palettes.json').write_text(json.dumps(stats))
