"""Sample the indexed standing sprite. The initial ramp input ranges refer to native aa."""
from check import palette
from review import *
import sys
sys.path.insert(0,str(P.parent/'claude_shared'))
from region_variants import srgb_to_linear

tex=P/'textures'
tex.mkdir(exist_ok=True)
native=np.asarray(Image.open(out/'inputs/native_tiers.png').convert('RGB'))
src=P.parents[2]
bmp=np.asarray(Image.open(src/'assets_legacy/sprites_mm7_monsters_20261021/assets_dev/engine/sprites/m372sa0.bmp'))
boxes={'Gown':(121,137,139,231),'Veil + lining':(122,79,138,85),'Hair':(123,46,135,53),'Beads':(125,92,133,94)}
names=['aa','ab','ac','ba','bb','bc']
looks=['m372_'+k for k in names]
proof=palette()
assert len({tuple(v['bead_shadows']) for v in proof.values()})==3
assert len({tuple(v['bead_highlights']) for v in proof.values()})==3
board=Image.new('RGB',(1740,930),'#19212c')
ink=ImageDraw.Draw(board)
def line(x,y,s,size=18,color='#e1ecf3'):
    ink.text((x,y),s,font=ImageFont.truetype('DejaVuSans.ttf',size),fill=color)
line(32,18,'M372    /    Six native palettes',30)
line(32,65,'Each strip starts with sampled sprite pixels. The 16 stops run from shadow to highlight. Numbers give the median sRGB.',18,'#afc1d5')
for j,label in enumerate(boxes):line(230+373*j,110,label,21)
ramps={}
ranges=[]
for i,look in enumerate(looks):
    pal=np.frombuffer((src/f'assets_dev/worlds/mm7/textures/pal{373+i}.act').read_bytes()[:768],dtype=np.uint8).reshape(256,3)
    y0=155+126*i
    line(32,y0+3,look,22)
    line(32,y0+40,f'Palette {373+i}',17,'#afc1d5')
    ramps[look]=[]
    for j,(label,(x,y,x1,y1)) in enumerate(boxes.items()):
        pixels=pal[bmp[y:y1,x:x1]]
        assert np.array_equal(pixels,native[30+3*y:30+3*y1:3,768*i+3*x:768*i+3*x1:3])
        # Include the matching cuff highlights in the veil ramp.
        sample=pixels.reshape(-1,3)
        if j==1:sample=np.vstack([sample,pal[bmp[169:188,160:163]].reshape(-1,3)])
        rgb=srgb_to_linear(sample/255.)
        light=rgb@np.array([.2126,.7152,.0722])
        lo,hi=np.percentile(light,[.5,99.5])
        if i==0:ranges.append([lo,hi])
        order=np.argsort(light)
        levels=np.linspace(lo,hi,16)
        colors=np.stack([np.interp(levels,light[order],c[order]) for c in rgb.T],axis=-1)
        assert np.all(np.diff(colors@[.2126,.7152,.0722])>0)
        ramps[look].append(dict(range=ranges[j],colors=colors.round(7).tolist()))
        x0=230+373*j
        crop=Image.fromarray(pixels)
        if j==0:crop=crop.crop((0,35,18,53))
        board.paste(crop.resize((83,68),Image.Resampling.NEAREST),(x0,y0))
        stops=np.where(colors<.0031308,12.92*colors,1.055*colors**(1/2.4)-.055)
        strip=Image.fromarray((255*stops[None]).round().astype(np.uint8))
        board.paste(strip.resize((240,68),Image.Resampling.NEAREST),(x0+93,y0))
        median=np.median(pixels.reshape(-1,3),axis=0).round().astype(int)
        line(x0+94,y0+75,'  '.join(map(str,median)),16)
board.save(out/'s3/ramps.png')
materials=[dict(base=k,prefix='M372_'+k,mask=f'm372_{k}_region_mask.png',ramps=ramps) for k in ('body','head')]
(work/'s3/native_ramps.json').write_text(json.dumps(dict(variants=looks,materials=materials),indent=2)+'\n')
(out/'s3/palette_samples.json').write_text(json.dumps(dict(boxes=boxes,median=proof),indent=2)+'\n')
