"""Fit the MM7 palette ramps to the actual dyed texels. Linear input and output."""
from texels import P,sample
from PIL import Image
import numpy as np,sys,json
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import srgb_to_linear,linear_to_srgb,LUMA
from scipy.ndimage import binary_erosion,gaussian_filter1d
tex=P/'textures'
source=P.parent/'mm7_m406_claude/textures/m406_ramps.json'
config=json.loads(source.read_text())
assert len(config['materials'])==2
mask=np.array(Image.open(tex/'m406_region_mask.png'))
base=np.array(Image.open(tex/'m406_basecolor.png').resize((1024,1024),Image.Resampling.BOX))
y=srgb_to_linear(base/255.)@LUMA
face,xyz,inside=sample('body',1024)
m=binary_erosion((mask[:,:,0]>250)&inside&(xyz[:,:,1]<0),iterations=2)
low,mid,high=np.percentile(y[m],[1,50,99])
print('linear cloth',low,mid,high)
assert .065<mid<.14
bounds=np.array([.34,1.66])*mid
intensity=np.linspace(*bounds,16)/mid
for i,entry in enumerate(config['materials']):
    stem='m406_head' if i else 'm406'
    entry['mask']=stem+'_region_mask.png'
    for tier,stops in entry['ramps'].items():
        palette=entry['palettes'][tier]
        assert palette==[70,74,409]['abc'.index(tier[-1])]
        luma,sat={70:(105,.50),74:(106,.70),409:(119,.63)}[palette]
        # Smooth repeated palette stops and fit a continuous brightness curve for the fabric.
        native=gaussian_filter1d(linear_to_srgb(np.array(stops[0]['colors'])),1.6,axis=0)
        chroma=(native-native.min(1,keepdims=True))/np.ptp(native,axis=1,keepdims=True)
        tint=1-(1-chroma)*(sat-(intensity[:,None]-1)*.095)
        tone=luma*intensity**.48
        ramp=tint*(tone/(tint@LUMA))[:,None]
        # Roll off saturated highlights instead of clipping the brightest channel.
        over=np.maximum(0,(ramp.max(1)-251)/(ramp.max(1)-tone))
        ramp+=(tone[:,None]-ramp)*over[:,None]
        stops[0]['range']=bounds.round(7).tolist()
        stops[0]['colors']=np.round(srgb_to_linear(ramp/255),7).tolist()
        assert np.all(np.diff(ramp@LUMA)>0)
assert config['materials'][0]['ramps']==config['materials'][1]['ramps']
(tex/'m406_ramps.json').write_text(json.dumps(config,indent=1)+'\n')
