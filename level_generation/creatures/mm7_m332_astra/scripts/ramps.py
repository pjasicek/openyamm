"""Sample the nine ACT pairs from the pixels used in the five native Standing views."""
from swatches import *
import gutter_fill as gf
from tier_textures import LUMA,srgb_to_linear
maps=tex/'graded'
maps.mkdir(exist_ok=True)
looks=['m332_'+a+b for a in 'abc' for b in '123']
from PIL import Image
info=json.loads((P.parent/'mm7_m332/sources.json').read_text())
nums=[333,334,59,60,61,62,339,340,341]
pal=np.array([np.frombuffer((P.parents[2]/info['palette_sources'][str(j)]['path']).read_bytes()[:768],'u1').reshape(256,3) for j in nums])
import hashlib
def sprite(view):
    f=info['sources']['m332sa'+str(view)]
    path=P.parents[2]/'assets_legacy/sprites_mm7_monsters_20261021'/f['path']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==f['sha256']
    return np.asarray(Image.open(path))
index=np.concatenate([sprite(j).ravel() for j in range(5)])

for j in nums:
    ref=info['palette_sources'][str(j)]
    assert hashlib.sha256((P.parents[2]/ref['path']).read_bytes()).hexdigest()==ref['sha256']
changed=np.ptp(pal,axis=0).max(1)>8
def native(look,view):
    idx=sprite(view)
    return Image.fromarray(np.dstack((pal[looks.index(look),idx],(idx!=0).astype('u1')*255))).crop(
        info['sources']['m332sa'+str(view)]['visible_bounds'])
def ramp(j,hair):
    lo,hi=(107,147) if hair else (150,246)
    k=index[(index>=lo)&(index<hi)&changed[index]]
    ordered=k[np.argsort(pal[2,k]@LUMA)]
    assert len(ordered)>2000
    stops=np.array([pal[j,a].mean(0) for a in np.array_split(ordered,16)])
    # Keep the native hue but lift shadows and roll off the two palest heads before clipping.
    limits=[.014,.5]
    t=np.linspace(*limits,16)
    t=(t/srgb_to_linear(130/255))**.45
    centre=([51,115,187,110,128,205,182,142,78] if hair else [68,51,47,45,73,71,35,102,112])[j]
    tones=np.linspace(0,1,16)
    relative=stops/(stops@LUMA)[:,None]
    rel=np.array([np.interp(.54+.54*(t-1),tones,c) for c in relative.T]).T
    rel=1+(.84 if hair else .86)*(rel-1)
    if hair:
        low=1+1.01*(t-1)
        high=1+(t-1)*min(1.09,(247/centre-1)/.40)
        light=centre*np.where(t<=1,low,high)
        light+=np.maximum(0,t-1)**2*(155 if centre<85 else 24)
        light[:3]=[.81,.96,1.08]*np.array(min(102,24+centre*.43))
    else:light=centre*(1+1.14*(t-1))
    swatch=np.maximum(3,rel*light[:,None])
    if hair:
        swatch[:3]*=[1.075,1,.95]
        if j in (2,6):swatch[:5]*=[1.135,.967,.985]
    swatch*=np.minimum(1,251/swatch.max(1))[:,None]
    return dict(range=limits,colors=srgb_to_linear(swatch/255).round(7).tolist())
def config():
    materials=[]
    ramps={look:[ramp(j,hair) for hair in (False,True)] for j,look in enumerate(looks)}
    for part,name in zip(('body','head'),('M332','M332Head')):
        materials.append(dict(base=name,prefix=name,mask=part+'_mask.png',regions=['Hose','Hair and brows'],
                              palettes=dict(zip(looks,nums)),ramps=ramps))
    (maps/'ramps.json').write_text(json.dumps(dict(variants=looks,materials=materials),indent=2)+'\n')
def save(part,m):
    covers={}
    for k,img in m.items():
        size=len(img)
        if size not in covers:covers[size]=gf.coverage(gf.uv_triangles(P/'requests'/f'{part}.glb'),size,size)
        cover=covers[size]
        assert img.dtype==np.uint8 and img.shape[:2]==cover.shape
        Image.fromarray(gf.pad(img,cover)).save(maps/f'{part}_{k}.png')
if __name__=='__main__':config()
