"""Apply the approved 4b maps outside the shoulder steel, before packing the master."""
import sys
import numpy as np
from PIL import Image
from texels import P,sample
sys.path.insert(0,str(P.parent/'claude_shared'))
import gutter_fill

baseline=P/'work/s4b'
out=P/'textures'

def faces():
    a=np.load(P/'work/body_uv.npz')
    plate=(a['tags']=='Steel')&(a['positions'][:,:,2].min(1)>1.28)
    assert plate.sum()==144 and (a['positions'][plate,0,0]<0).sum()==72
    return plate

def near(size):
    face,_,inside=sample('body',size)
    mask=Image.open(baseline/'textures/figc_region_mask.png').resize((size,size),Image.Resampling.NEAREST)
    steel=inside&faces()[face]&(np.asarray(mask).max(2)==0)
    covered=gutter_fill.coverage(gutter_fill.uv_triangles(P/'work/body.glb'),size,size)
    return steel&covered,covered

if __name__=='__main__':
    for size,kinds in [(2048,['basecolor']),(1024,['normal','orm'])]:
        selection,covered=near(size)
        for kind in kinds:
            name=f'figc_{kind}.png'
            old=np.array(Image.open(baseline/'textures'/name))
            src=P/'work/body_base_graded.png' if kind=='basecolor' else out/name
            new=np.asarray(Image.open(src))
            assert new.shape==old.shape and (new[selection]!=old[selection]).any()
            old[selection]=new[selection]
            Image.fromarray(gutter_fill.pad(old,covered)).save(out/name)
    gutter_fill.fill_file(gutter_fill.uv_triangles(P/'work/body.glb'),out/'figc_region_mask.png',out/'figc_region_mask.png')
    for name in ('figc_region_mask.png','figc_material_classes.png','figc_ramps.json'):
        assert (out/name).read_bytes()==(baseline/'textures'/name).read_bytes()
