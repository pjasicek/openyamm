"""One neutral dye carrier, three native palettes. Interpolate the 16 stops in linear light."""
from texels import *
import sys,json,colorsys
from PIL import Image
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import srgb_to_linear,linear_to_srgb,LUMA,apply
tex=P/'textures'
pal=np.array([np.fromfile(P.parents[2]/f'assets_dev/worlds/mm7/textures/pal{k}.act','u1')[:768].reshape(-1,3)
              for k in (107,108,109)])
def sprite(i,tier):
    src=np.array(Image.open(P.parent/f'mm7_m426/native/m426sa{i}.png').convert('RGBA'))
    # The archived sprite is RGBA. All identical 107 entries have identical 108/109 partners.
    keys=np.array([1,256,65536])
    lut=pal[0]@keys
    order=lut.argsort()
    m=src[:,:,3]>0
    values=src[m,:3]@keys
    idx=order[np.searchsorted(lut[order],values)]
    assert np.array_equal(lut[idx],values)
    src[m,:3]=pal['abc'.index(tier),idx]
    return Image.fromarray(src)
def build():
    ramps={}
    for tier,colors,target in zip('abc',pal[:,152:243].astype(float),[116,92,119]):
        lo,hi=srgb_to_linear(np.array([28,115])/255)
        v=linear_to_srgb(np.linspace(lo,hi,16))*255
        y=target*v/91
        freq=np.exp(-.5*((colors@LUMA-y[:,None])/12)**2)
        rgb=freq@colors/freq.sum(1,keepdims=True)
        rgb*=y[:,None]/(rgb@LUMA)[:,None]
        # Restrict the weighted native swatches to the hue arc of the sprite folds and lights.
        for i,col in enumerate(rgb):
            h,s,_=colorsys.rgb_to_hsv(*col)
            t=np.clip((v[i]-55)/53,0,1)
            if tier=='a':
                h=(353+9*t)/360
                s=np.clip(s,.733,.87-.126*t)
            if tier=='b':
                h=np.clip(h*360,246+4*t,248+5*t)/360
                s=np.clip(s,.635,.83-.19*t)
            if tier=='c':
                h=h*t+(153/360)*(1-t)
                s=min(1.,s*1.12)
            unit=np.array(colorsys.hsv_to_rgb(h,s,1))
            rgb[i]=unit*min(255,y[i]/(unit@LUMA))
        bodice=rgb[np.minimum(np.arange(16),3)].copy()
        if tier=='a':
            for j,col in enumerate(bodice):
                red=np.array(colorsys.hsv_to_rgb((356+min(3,j))/360,.823,1))
                bodice[j]=red*((col@LUMA)/(red@LUMA))
        # Correct the measured in-game Rec.709 values, then store linear stops.
        ratio=.795 if tier=='b' else .85
        rgb*=ratio*(1+.075*(v[:,None]-91)/60)
        # Lift the last two green lights to hold their hue in the shared gold belt footprint.
        if tier=='c':rgb[-2:]*=[ [1.035], [1.07] ]
        ramps['m426_'+tier]=[dict(range=[lo,hi],colors=srgb_to_linear(c/255).round(7).tolist())
                             for c in (rgb,bodice)]
        print(tier,rgb[[0,3,9,15]].round().astype(int).tolist())
    result=dict(variants=list(ramps),palette_ids=[107,108,109],materials=[dict(base='m426_a',prefix='m426',
                mask='m426_region_mask.png',regions=['gown','bodice'],ramps=ramps)])
    (tex/'m426_ramps.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':build()
