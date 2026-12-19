"""Ramp the two sides independently. Shoulder piping uses the wearer's left colour."""
from texels import P,sample
from PIL import Image
import numpy as np,sys,json
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import srgb_to_linear,LUMA
from scipy.ndimage import binary_erosion
tex=P/'textures'
palettes={'figc_a':212,'figc_b':211,'figc_c':210}
config=dict(variants=list(palettes),materials=[])
# Linear stops from the common neutral paint. Keep the sprite's hue order at daylight values.
tones={
  'figc_a':[[131,79,13],[100,22,24],[58,49,29],[80,79,78]],
  'figc_b':[[102,14,26],[67,13,17],[72,15,20],[80,79,78]],
  'figc_c':[[167,36,5],[82,18,78],[123,91,36],[123,91,36]]}
def ramp(rgb,bounds):
    low,mid,high=bounds
    t=np.linspace(low,high,16)
    # Keep folds visible on the shield side in the old camera's shadow.
    floor,peak={(100,22,24):(.49,2.59),(67,13,17):(.40,1.91),
                (167,36,5):(.66,1.94)}.get(tuple(rgb),(.24,1.56))
    scale=np.interp(t,[low,mid,high],[floor,1,peak])
    col=np.minimum(250,scale[:,None]*rgb)
    if rgb==[100,22,24]:
        col[:,1:] += [3.5,2.]
    if rgb==[167,36,5]:
        col[:,0]=np.minimum(212,col[:,0])
        col[:,1]+=1+14*np.clip(scale-1,0,1)
    return dict(range=[low,high],colors=srgb_to_linear(col/255).round(6).tolist())
for i,part in enumerate(['body','head']):
    name='FighterChainHead' if i else 'FighterChain'
    stem='figc_head' if i else 'figc'
    mask=np.array(Image.open(tex/f'{stem}_region_mask.png'))
    base=np.array(Image.open(tex/f'{stem}_basecolor.png').resize((1024,1024),Image.Resampling.BOX))
    y=srgb_to_linear(base/255.)@LUMA
    inside=sample(part,1024)[2]
    if not i:
        bounds=[]
        for channel in range(4):
            m=binary_erosion((mask[:,:,channel]>250)&inside)
            if channel==0:m&=mask[:,:,1]==0
            low,mid,high=np.percentile(y[m],[1,50,99])
            print(channel,low,mid,high)
            bounds.append([.005,mid,max(mid*1.78,high*1.25)])
        # Give both cloth halves the same light response.
        bounds[0]=bounds[1]=np.mean(bounds[:2],axis=0).tolist()
    config['materials'].append(dict(base=name+'_A',prefix=name,mask=stem+'_region_mask.png',
        regions=['right_cloth','left_cloth_and_piping','trim','serpent'],palettes=palettes,
        ramps={k:[ramp(col,b) for col,b in zip(colors,bounds[:3]+[bounds[2]] if k=='figc_c' else bounds)] for k,colors in tones.items()}))
(tex/'figc_ramps.json').write_text(json.dumps(config,indent=1))
