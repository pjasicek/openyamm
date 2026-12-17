"""Include the exposed calves and red skin under the beard in the tier ramps after the F3 remesh."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
c = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(c / 'rob_troll_claude/scripts'))
sys.path.insert(0, str(c / 'rob_ancient_vampire_claude/scripts'))
from texlib import raster
from glb import Glb, png

g = Glb(sys.argv[1])
doc = g.doc
for pr, prefix in zip(doc['meshes'][0]['primitives'], ('ex_', 'ex_head_'), strict=True):
    def index(kind):
        i, = [j for j, im in enumerate(doc['images']) if im.get('name') == prefix + kind]
        return i
    a = pr['attributes']
    v = g.accessor(a['POSITION'])
    uv = g.accessor(a['TEXCOORD_0'])
    tri = g.accessor(pr['indices']).reshape(-1, 3).astype(int)
    idx = index('region_mask')
    mask = np.array(g.image(idx))
    colour = g.image(index('basecolor')).convert('RGB').resize((len(mask),len(mask)), Image.Resampling.LANCZOS)
    r, green, blue = np.array(colour, dtype=float).transpose(2,0,1)
    ids, b = raster(uv[tri], len(mask))
    y, x = np.where(ids >= 0)
    q = np.einsum('ij,ijk->ik', b[y,x], v[tri[ids[y,x]]])
    # Do not touch the red skirt or the orange brow flames.
    calf = (q[:,1] > .13) & (q[:,1] < .60)
    jaw = (q[:,1] > 1.73) & (q[:,1] < 1.97) & (abs(q[:,0]) < .16)
    skin = np.zeros_like(ids, bool)
    skin[y,x] = calf | jaw
    red = (r > 1.24 * green) & (r > 1.13 * blue) & (r > 35)
    weight = skin * np.clip((r - np.maximum(green,blue) - 5) / 16,0,1) * red
    if prefix == 'ex_head_':
        emission = np.asarray(g.image(index('emission_mask_emission')).convert('L'))
        weight[emission > 0] = 0
    dist, (ny,nx) = ndimage.distance_transform_edt(ids < 0, return_indices=True)
    margin = (dist > 0) & (dist < 7)
    weight[margin] = weight[ny[margin],nx[margin]]
    region = mask[:,:,:3]
    changed = (weight > .5) & (region[:,:,2] < 240)
    print(prefix, mask.shape, 'new skin', changed.sum(), 'calves', (changed[y,x] & calf).sum(),
          'jaw', (changed[y,x] & jaw).sum())
    if prefix == 'ex_':
        assert (changed[y,x] & calf).sum() > 1000
    region[:] = np.rint(region * (1 - weight[:,:,None]) + np.array([0,0,255])*weight[:,:,None])
    g.set_image(idx, png(mask))
g.save(sys.argv[2])
