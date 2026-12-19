"""One linear-light lookup per dye. Use ACT cloth hues and candidate v1 daylight measurements."""
from regions import *
import colorsys
from tier_textures import LUMA,srgb_to_linear
import gutter_fill as gf
out=work/'s4'
out.mkdir(exist_ok=True)
flat='--flat' in sys.argv
maps=out/'flat' if flat else tex/'graded'
maps.mkdir(exist_ok=True)
looks=['m352_'+a+b for a in 'abc' for b in 'abc']
palette=np.array([np.frombuffer((P.parents[2]/f'assets_dev/worlds/mm7/textures/pal{j}.act').read_bytes()[:768],
                                'u1').reshape(256,3) for j in range(353,362)])
# Tune the values to the first in-game samples in review/inputs/luma_candidate.txt.
values=np.array([[96,85,54,99,44,58,186,120,89],[22,16,70,83,210,130,62,76,178],
                 [26,71,41,69,163,78,50,67,157]])

def fibre(j,i,t):
    # Warm brown undertones, with gold highlights only on the two blond heads.
    hues=([25,25,20,24,46,44,23,24,39],[25,23,12,22,40,21,17,20,38])[i-1]
    chroma=([.16,.16,.78,.74,.34,.45,.48,.54,.055],[.14,.47,.59,.39,.36,.43,.54,.36,.045])[i-1][j]
    h=hues[j]
    if j in (4,5) and i==1:
        h=np.interp(t,[.35,.8,.97,1.4],[34,39,h,h+2])
        chroma*=np.interp(t,[.5,1,1.45],[1.16,1,.62])
    tint=np.array(colorsys.hsv_to_rgb(h/360,chroma,1))
    return tint/(tint@LUMA)

def ramp(j,i):
    limits=[.018,.53]
    t=(np.linspace(*limits,16)/srgb_to_linear(130/255))**.45
    if i==0:
        hue=palette[j,162].astype(float)
        centre=values[i,j]*(1+.90*(hue/(hue@LUMA)-1))
        contrast={6:1.16,3:1.07}.get(j,1.)
        high=1+(t-1)*min(contrast,max(.42,(250/max(centre)-1)/.32))
        swatch=centre*np.where(t>1,high,1+contrast*(t-1))[:,None]
        swatch=swatch.clip(4,254)
    else:
        dark=i==1 and j<2 or i==2 and j==0
        light=values[i,j]*(1+(1.15 if i==1 else 1.21)*(t-1))
        light+=np.maximum(0,t-1)**2*(223 if dark else 27)
        if i==1 and j<2:light+=12*(t-1)
        swatch=np.array([fibre(j,i,v) for v in t])*np.maximum(light,6)[:,None]
        if i==2:
            # The first three beard stops are reserved for the finer, darker brows.
            level=[40,69,46,68,88,77,51,66,95][j]
            tint=fibre(j,i,1)
            if j==4:
                tint=np.array(colorsys.hsv_to_rgb(38/360,.40,1))
                tint/=tint@LUMA
            swatch[:3]=level*np.array([.88,.97,1.02])[:,None]*tint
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
        if flat:
            def tile(col):return np.tile(np.array(col,'u1'),(256,256,1))
            save(part,dict(basecolor=tile([130]*3),orm=tile([255,195,0]),normal=tile([128,128,255]),
                mask=np.array(Image.open(tex/f'm352_{part}_region_mask.png'))[::8 if part=='body' else 4,::8 if part=='body' else 4]))
        materials.append(dict(base=name,prefix=name,mask=mask,
            ramps={look:[ramp(j,i) for i in range(3)] for j,look in enumerate(looks)}))
    (maps/'ramps.json').write_text(json.dumps(dict(variants=looks,materials=materials),indent=2))
if __name__=='__main__':config()
