"""Compare the final 1K head with the saved 4K draw under the same reconstruction filter."""
from texels import P,sample
from pigment import LUMA
from PIL import Image
from scipy.ndimage import gaussian_filter
import numpy as np,json,sys
report=P/'review/s3b'
tex=P/'textures'
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import apply
source=np.asarray(Image.open(P/'meshy/head/texture_urls_0_base_color.png').convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS),'f')
dst=np.asarray(Image.open(tex/'fmp_head_basecolor.png').convert('RGB'),'f')
repairs=np.array(Image.open(P/'work/head_repairs.png'))>0
face,xyz,inside=sample('head',1024)
labels=np.load(P/'work/head_uv.npz')['tags']
samples={}
scale=json.loads((report/'head_before.json').read_text())['materials'][0]['median_px_m']/1000
for name,tags in dict(face=['Face','Brow','Lip','Lash'],ears=['Ear'],neck=['Neck'],hair=['Hair','Ponytail','Tail end'],cap=['Crown','Band']).items():
    region=inside&np.isin(labels,tags)[face]
    ok=region&~repairs
    # Normalise both ends of the band on identical mask support. No colour leakage from adjacent features.
    def filt(x,s):
        return gaussian_filter(x*ok,s*scale)[ok]
    den=[filt(np.ones_like(ok,'f'),s) for s in (1,12)]
    def detail(x):
        return filt(x,1)/den[0]-filt(x,12)/den[1]
    ref=detail(source@LUMA)
    def score(luma):
        test=detail(luma)
        return dict(n=int(ok.sum()),percent=round(100*ok.sum()/region.sum(),2),correlation=float(np.corrcoef(ref,test)[0,1]),
                    ratio=float(test.std()/ref.std()),draw_sd=float(ref.std()),final_sd=float(test.std()))
    samples[name]=score(dst@LUMA)
    if name=='cap':
        for k,ramp in json.loads((tex/'fmp_ramps.json').read_text())['materials'][1]['ramps'].items():
            dyed=dst@LUMA
            dyed[ok]=255*apply(dst[ok,None]/255,np.ones((ok.sum(),1,1)),ramp)[:,0]@LUMA
            samples['cap_'+k]=score(dyed)
(report/'detail.json').write_text(json.dumps(samples,indent=2))
for k,v in samples.items():print(k,*[round(x,4) for x in v.values()])
assert all(v['correlation']>=.85 and .75<=v['ratio']<=1.1 for v in samples.values())
