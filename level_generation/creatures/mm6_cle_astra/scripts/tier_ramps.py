"""Sample corresponding palette triples at the five native Standing angles."""
import numpy as np,sys,json
from PIL import Image
from texels import P,channels
sys.path.insert(0,str(P.parent/'claude_shared'))
import region_variants as rv
tex=P/'textures'
native=P.parent/'mm6_cle/native_variants'
names=['cle_a','cle_b','cle_c']
ids=[674,675,676]
samples=[]
for j in range(5):
    rgb=np.stack([np.asarray(Image.open(native/f'clesta{j}_{i}.png').convert('RGBA')) for i in ids],2)
    samples.append(rgb[(rgb[:,:,0,3]>127)&(rgb[:,:,0,:3]!=rgb[:,:,1,:3]).any(-1),:,:3])
pixels=np.concatenate(samples).astype(float)
(r,g,b),(u,v,w),(x,y,z)=pixels.transpose(1,2,0)
# The trim and legs share a family in B/C. A separates cool emerald piping from yellow olive.
cool=(w>v)&(x>y)&(y==z)&(g>r)
masks=[(b<g)&(g>r)&(w>v)&(v>u)&(x>y)&(y>z)&(g>40),
       (r>g)&(u==v)&(v==w)&(x>y*2)&(r>55)&(b<g),
       cool&(b>r)&(g>40),cool&(r>b)&(g>40)]
# The ramp centres are albedo levels in sRGB. Allow headroom above the native shaded midtones.
targets=[[102,83,121],[108,171,59],[110,46,222],[146,55,216]]
ramps={name:[] for name in names}
evidence={}
assert not (np.sum(masks,axis=0)>1).any()
for index,(region,mask,midtones) in enumerate(zip(channels,masks,targets)):
    rows=pixels[mask]
    evidence[region]=dict(pixels=len(rows),native=np.unique(rows,axis=0).astype(int).tolist())
    print(region,len(rows),np.median(rows,axis=0))
    assert len(rows)>200
    # All four regions were painted on one neutral scale. Keep lining and shadows in the ramp.
    lo,hi=.028,.51
    domain=np.linspace(lo,hi,16)
    mid=rv.srgb_to_linear(np.array([.59,.59,.61,.58])[index])
    for name,palette,anchor in zip(names,rows.transpose(1,0,2),midtones):
        c,n=np.unique(palette,axis=0,return_counts=True)
        light=c@rv.LUMA
        target=anchor*(domain/mid)**.49
        weight=np.exp(-.5*((target[:,None]-light)/16)**2)*n
        stops=weight@c/weight.sum(1,keepdims=True)
        stops*=target[:,None]/(stops@rv.LUMA)[:,None]
        if index==2 and name=='cle_c':
            stops=.15*stops+.85*target[:,None]
        if index==3 and name=='cle_c':
            stops=.56*stops+.44*target[:,None]
        if index in (2,3) and name=='cle_b':
            stops=.64*stops+.36*target[:,None]*[.63,.93,1.9]
        if index==0 and name in ('cle_a','cle_c'):
            stops=.8*stops+.2*target[:,None]
        # Roll off white and bright metal-adjacent highlights before they clip.
        stops=np.minimum(stops,223)+32*np.tanh(np.maximum(stops-223,0)/32)
        if index==1 and name!='cle_b':
            # Fix chromaticity at the native midtone and scale all channels together.
            # Allow headroom on red without desaturation.
            tint=np.median(palette,axis=0)
            ratio=np.array([1,.422,.275]) if name=='cle_a' else np.array([1,.048,.048])
            peak=186 if name=='cle_a' else 215
            red=peak*(domain/mid)**.49
            red=np.minimum(red,224)+30*np.tanh(np.maximum(red-224,0)/30)
            stops=red[:,None]*ratio
            assert np.max(abs(tint/tint[0]-ratio))<.15
        linear=rv.srgb_to_linear(np.clip(stops/255,0,1))
        assert np.all(np.diff(linear@rv.LUMA)>0),(name,region,stops)
        ramps[name].append(dict(range=[lo,hi],colors=linear.round(7).tolist()))
result=dict(variants=names,materials=[dict(base='cle_a',prefix='cle',mask='cle_region_mask.png',ramps=ramps)],
            palette_ids=ids,channels=channels,source_frames=5)
(tex/'cle_ramps.json').write_text(json.dumps(result,indent=2))
(P/'review/s4/palettes.json').write_text(json.dumps(evidence,indent=2))
