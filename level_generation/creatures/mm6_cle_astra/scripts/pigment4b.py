"""Game-light corrections relative to the archived S4 maps, always applied once."""
import sys,json
import numpy as np
from PIL import Image
from texels import P,regions,sample
sys.path.insert(0,str(P.parent/'claude_shared'))
import gutter_fill
from tier_textures import srgb_to_linear,linear_to_srgb

w=P/'work/s4b'
original=w/'original/textures'
tex=P/'textures'
skin=np.array([1.043,.902,.824])
hair=np.array([1.136,1.043,.849])
leather=np.array([1.03,.96,.78])
# Centre of the soft band is on the outside of each round section.
def metal(old,high,shade):
    luma=old@[.2126,.7152,.0722]
    strength=luma/169.
    return strength[:,None]*shade+high[:,None]*[24,21,14]

def paint(part):
    file={'staff':'cle_staff','head':'cle_head','body':'cle'}[part]+'_basecolor.png'
    im=np.array(Image.open(w/'expression.png' if part=='head' else original/file),dtype='f')
    size=len(im)
    atlas=np.load(P/f'work/{part}_uv.npz')
    labels=regions(atlas)
    f,xyz,inside=sample(part,size)
    def pick(*tags):
        return np.isin(labels,tags)[f]
    if part=='body':
        im[pick('Arm','Hand','Nail','Neck')]*=skin
        im[pick('Belt','Tongue')]*=leather
        for tag in ('Cuff','Brass'):
            m=pick(tag)
            x,y,z=xyz[m].T
            if tag=='Cuff':
                band=np.exp(-((abs(x)-288+.19*(z-873))/10)**2)
                im[m]=metal(im[m],band,[201,151,53])
            else:
                band=np.exp(-((z-958)/4)**2)+np.exp(-((x+49)/4)**2)
                im[m]=metal(im[m],band,[223,170,60])
    if part=='head':
        m=pick('Face','Brow','Ear','Lip','Lash','Neck','Hair')
        h=np.asarray(Image.open(P/'work/hair_coverage.png'))[m]/255.
        z=xyz[m,2]
        crown=np.clip((z-1541)/32,0,1)
        im[m]*=skin+(hair*(1+.228*crown[:,None])-skin)*h[:,None]
    if part=='staff':
        im[pick('Wood')]*=[1.11,1.025,.91]
        for upper in (False,True):
            m=pick('Gold')&((xyz[:,:,2]>286)==upper)
            x,y,z=xyz[m].T
            if upper:
                band=np.exp(-((z-503)/10)**2)+.55*np.exp(-((z-370)/5)**2)
                im[m]=metal(im[m],band,[186,138,50])
            else:
                band=2.12*np.exp(-((x+.7*np.sin(z*.04))/8.1)**2)
                im[m]=metal(im[m],band,[178,131,43])
    uv=gutter_fill.uv_triangles(P/f'work/{part}.glb')
    ok=gutter_fill.coverage(uv,size,size)
    out=gutter_fill.pad(np.rint(im).clip(0,255).astype('uint8'),ok)
    assert np.array_equal(out,gutter_fill.pad(out,ok))
    Image.fromarray(out).save(tex/file)
    print(file,flush=True)

for part in ('staff','head','body'):
    paint(part)
ramps=json.loads((original/'cle_ramps.json').read_text())
legs=ramps['materials'][0]['ramps']['cle_c'][3]
rgb=linear_to_srgb(np.array(legs['colors']))*[.997,.874,.877]
legs['colors']=srgb_to_linear(rgb).round(7).tolist()
assert all(np.diff(rgb.mean(1))>0)
(tex/'cle_ramps.json').write_text(json.dumps(ramps,indent=2))
