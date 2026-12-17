"""Corrupted Elf B and C: put body_head_paint.py's head paint into the tier's own LOD0 maps of the body GLB.

body_head_paint.py paints over the viewer's texture, which has the tier's region ramps baked in (viewer_rob.py), so its
output is the final look. Every UV island of the body (LOD0 triangles sharing vertex indices: glTF splits vertices at UV seams) that
holds painted texels,
grown 6 texels into its gutter but not into other islands, takes that final look as its base colour, and the region
mask is 0 there (a 1024 mask texel is cleared when any of its base colour texels is in the zone, and all of that mask
texel's base colour texels take the final look too, so the ramp changes nothing there and the painted hair and lining
keep their colour). The tier's other maps are unchanged. Far LOD maps: fix_variant_maps.py afterwards.

Usage: tier_head_bake.py <in glb> <out glb> <tier>=<viewer glb>:<painted png> [...]"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import proj_views as pv  # noqa: E402

SRC, OUT = sys.argv[1:3]
g = Glb(SRC)
doc = g.doc
mats = {m['name']: m for m in doc['materials']}
body = doc['meshes'][0]['primitives'][0]
P = g.accessor(body['attributes']['POSITION']).astype(float)
N = g.accessor(body['attributes']['NORMAL']).astype(float)
UV = g.accessor(body['attributes']['TEXCOORD_0']).astype(float)
T = g.accessor(body['indices']).reshape(-1, 3)
cover = {}


def png_bytes(arr):
    b = io.BytesIO()
    Image.fromarray(arr).save(b, format='PNG')
    return b.getvalue()


for spec in sys.argv[3:]:
    tier, rest = spec.split('=', 1)
    vglb, painted_png = rest.split(':', 1)
    mat = mats[f'M154_{tier.upper()}']
    bsrc = doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
    msrc = doc['textures'][mat['extras']['openyamm_region_mask']['index']]['source']
    users = [m['name'] for m in doc['materials'] if m.get('pbrMetallicRoughness', {}).get('baseColorTexture')
             and doc['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source'] == bsrc]
    assert users == [mat['name']], f'base colour image shared: {users}'
    base = np.asarray(g.image(bsrc).convert('RGB')).copy()
    mimg = g.image(msrc)
    mask = np.asarray(mimg).copy()
    S, MS = base.shape[0], mask.shape[0]
    f = S // MS
    final = np.asarray(Image.open(painted_png).convert('RGB'))
    painted = np.asarray(Image.open(painted_png[:-4] + '_mask.png')) > 0
    assert final.shape == base.shape and painted.shape == base.shape[:2]
    if S not in cover:
        comp = pv.loose_parts(T)
        vcomp = np.zeros(len(P))
        vcomp[T.reshape(-1)] = np.repeat(comp, 3)
        h, _, _, ctex = pv.texels(S, P, T, UV, N, values=vcomp[:, None])
        lab = np.full((S, S), -1)
        lab[h] = np.rint(ctex[:, 0]).astype(int)
        cover[S] = (h, lab)
    have, lab = cover[S]
    sel = np.isin(lab, np.unique(lab[painted & have])) & have
    zone = ndimage.binary_dilation(sel, iterations=6) & ~(have & ~sel)
    mzero = zone.reshape(MS, f, MS, f).any(axis=(1, 3))
    zm = np.repeat(np.repeat(mzero, f, 0), f, 1)
    base[zm] = final[zm]
    mask[mzero] = 0
    g.set_image(bsrc, png_bytes(base))
    g.set_image(msrc, png_bytes(mask))
    print(f'tier {tier}: islands {len(np.unique(lab[sel]))}, zone texels {int(zm.sum())}, mask texels cleared '
          f'{int(mzero.sum())} of {MS * MS}')
g.save(OUT)
print('WROTE', OUT)
