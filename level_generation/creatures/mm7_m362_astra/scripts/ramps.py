"""One linear-light lookup per dye. Use ACT 363–371 anchors with independent darkened brows."""
from regions import *
from tier_textures import LUMA,srgb_to_linear
import gutter_fill as gf
import os
studio=os.environ.get('M362_STUDIO')=='1'
maps=tex/'graded'
maps.mkdir(exist_ok=True)
looks=['m362_'+a+b for a in 'abc' for b in 'abc']
palette=np.array([np.frombuffer((P.parents[2]/f'assets_dev/worlds/mm7/textures/pal{j}.act').read_bytes()[:768],
                                'u1').reshape(256,3) for j in range(363,372)])
# Median sRGB values. The native palette's black hair gets a lifted sheen,
# with a warm low end on the two blond heads and silver brows on ba.
values=np.array([[64,108,54,55,39,112,137,60,109],
                 [206,83,68,233,219,132,80,116,114],
                 [94,57,31,101,93,76,48,69,76]])

if studio:
    values[0]=[61,110,60,54,42,117,112,64,116]
    values[1]=[166,77,39,201,164,132,65,112,131]

def ramp(j,i):
    limits=[.018,.53]
    t=(np.linspace(*limits,16)/srgb_to_linear(130/255))**.45
    hue=palette[j,206 if not i else 106].astype(float)
    if i and j in [0,4]:
        hue=np.array([186,141,94] if i==2 else [244,206,132],float)
    elif i and j==3:
        hue=np.array([210,207,202],float)
    elif not i and j==8:
        hue=palette[j,188].astype(float)
    hue=hue/(hue@LUMA)
    # The violet and grey ramps overemphasize the wool weave in the game.
    slope=1.04 if studio else [.81,1.04,1.04,.81,1.04,1.04,.66,1.04,1.04][j]
    shade=values[i,j]*(1+(t-1)*[slope,1.19,.82][i])
    if not studio and i==1 and j==2:shade+=24*np.minimum(t-1,0)
    if i==1 and j in (1,2,6):shade+=130*np.maximum(0,t-1)**2
    glow=np.maximum(0,t-1)*(.35 if i!=2 else .12)
    colour=1+(hue-1)*(1-glow[:,None])
    swatch=np.maximum(5,shade[:,None]*colour)
    swatch*=np.minimum(1,254/swatch.max(1))[:,None]
    return dict(range=limits,colors=srgb_to_linear(swatch/255).round(7).tolist())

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
    for part,name in zip(('body','head'),('Townsman','TownsmanHead')):
        mask=f'{part}_mask.png'
        materials.append(dict(base=name,prefix=name,mask=mask,
            ramps={look:[ramp(j,i) for i in range(3)] for j,look in enumerate(looks)}))
    (maps/'ramps.json').write_text(json.dumps(dict(variants=looks,materials=materials),indent=2))
if __name__=='__main__':config()
