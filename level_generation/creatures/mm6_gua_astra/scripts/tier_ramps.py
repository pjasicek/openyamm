"""Calibrate the approved 748/749/750 ramps on the shared, graded paint."""
from texels import P,sample
from PIL import Image
import numpy as np,sys,json
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import srgb_to_linear,LUMA
from scipy.ndimage import binary_erosion
tex=P/'textures'
source=P.parent/'mm6_gua_rebuild_claude/textures/gua_ramps.json'
config=json.loads(source.read_text())
assert len(config['materials'])==2
ranges=[]
for i,entry in enumerate(config['materials']):
    stem='gua_head' if i else 'gua'
    mask=np.array(Image.open(tex/f'{stem}_region_mask.png'))
    entry['mask']=stem+'_region_mask.png'
    base=np.array(Image.open(tex/f'{stem}_basecolor.png').resize((1024,1024),Image.Resampling.BOX))
    y=srgb_to_linear(base/255.)@LUMA
    inside=sample(('body','head')[i],1024)[2]
    for j,key in enumerate(entry['regions']):
        m=binary_erosion((mask[:,:,j]>250)&inside,iterations=2)
        if not m.any():assert i and j<2
        else:
            low,mid,high=np.percentile(y[m],[1,50,99])
            print(stem,key,low,mid,high)
            if not i:
                # The last cloth stops are the sprite's few near-white glints.
                bounds=[max(0,low*.84),high*1.35] if j!=2 else [low,high*.95]
                if j==1:
                    bounds=[low*.46,high*1.25]
                ranges.append([round(x,6) for x in bounds])
        for tier,stops in entry['ramps'].items():
            assert entry['palettes'][tier]==748+'abc'.index(tier[-1])
            if j<2:
                stops[j]['range']=ranges[j]
                continue
            # Keep copper in the shadowed course even in the New Sorpigal morning light.
            shade,wire,glint={
                'gua_a':([56,32,14],[163,93,35],[250,207,137]),
                'gua_b':([49,25,26],[147,77,73],[251,193,179]),
                'gua_c':([55,22,14],[143,58,40],[249,166,135])
            }[tier]
            stops[j]['range']=[.013,.355]
            colors=np.array([shade,wire,glint],float)
            curve=[np.interp(np.arange(16),[0,8,15],col) for col in colors.T]
            stops[j]['colors']=np.round(srgb_to_linear(np.array(curve).T/255.),7).tolist()
assert config['materials'][0]['ramps']==config['materials'][1]['ramps']
print(ranges)
(tex/'gua_ramps.json').write_text(json.dumps(config,indent=1)+'\n')
