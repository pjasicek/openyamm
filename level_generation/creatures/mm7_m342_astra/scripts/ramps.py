"""Look up the two MM7 palette banks in linear light and scale to measured game brightness."""
from regions import *
import colorsys
from tier_textures import LUMA,srgb_to_linear
import gutter_fill as gf
out=work/'s4'
out.mkdir(exist_ok=True)
maps=tex/'graded'
maps.mkdir(exist_ok=True)
looks=['m342_'+a+b for a in 'abc' for b in 'abc']
palette=np.array([np.frombuffer((P.parents[2]/f'assets_dev/worlds/mm7/textures/pal{j}.act').read_bytes()[:768],
                                'u1').reshape(256,3) for j in range(343,352)])
dress=[112,207,75,69,91,93,191,251,42]
hair=[48,91,155,28,193,201,57,90,116]
def ramp(j,i):
    limits=[.013,.55]
    t=(np.linspace(*limits,16)/srgb_to_linear(130/255))**.45
    act=palette[j,216 if i else 104].astype(float)
    tint=act/(act@LUMA)
    if i:
        tint=1+.9*(tint-1)
        lum=hair[j]*(1+1.03*(t-1))
        if j in (0,3,6):lum+=np.maximum(0,t-1)**2*110
        swatch=tint*np.maximum(lum,7)[:,None]
        swatch*=np.minimum(1,253/swatch.max(1))[:,None]
        if i==2:swatch*=.60
    else:
        centre=dress[j]*(1+.88*(tint-1))
        high=1+(t-1)*min(1,max(.29,(254/max(centre)-1)/.23))
        low=1+(t-1)*(1.32 if j==7 else 1.)
        swatch=centre*np.where(t>1,high,low)[:,None]
    return dict(range=limits,colors=srgb_to_linear(swatch.clip(3,254)/255).round(7).tolist())
def save(part,m):
    covers={}
    for k,img in m.items():
        size=len(img)
        if size not in covers:covers[size]=gf.coverage(gf.uv_triangles(P/'requests'/f'{part}.glb'),size,size)
        cover=covers[size]
        assert img.dtype==np.uint8 and img.shape[:2]==cover.shape
        Image.fromarray(gf.pad(img,cover)).save(maps/f'{part}_{k}.png')

def config():
    materials=[]
    for part,name in zip(('body','head'),('VillageWoman','VillageWomanHead')):
        mask=f'{part}_mask.png'
        materials.append(dict(base=name,prefix=name,mask=mask,
            ramps={look:[ramp(j,i) for i in range(3)] for j,look in enumerate(looks)}))
    (maps/'ramps.json').write_text(json.dumps(dict(variants=looks,materials=materials),indent=2))
if __name__=='__main__':config()
