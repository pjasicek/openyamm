"""Head-fix lane: carry each tier's new 1K head paint (hf_compose_head.py, on hf_uv.py's head layout) back into the
tier's body base colour (the body atlas's head islands), so LOD1 (which shares LOD0's body maps and keeps its head in
the body) shows the same face. LOD0 itself stops using those texels (hf_assemble.py moves the head shell to its own
primitive).

Every body-atlas texel the head shell's triangles cover (body UVs, grown 3 texels into the gutter) takes the head map's
colour at the same surface point (same triangle, same barycentrics). The region mask must be 0 there (the earlier
tier_head_bake.py runs cleared it on A); where it is not (B, C: 1895 cells), it is cleared and the other texels of
those mask cells take the tier's final look from the review viewer GLB (ramps baked), as tier_head_bake.py does.
Usage: hf_carry.py <in glb> <out glb> <head npz (src_tri)> <uv_head npz> <tier>=<head basecolor png>[@<viewer glb>]"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import texlib  # noqa: E402

SRC, OUT, HEAD, UVH = sys.argv[1:5]
g = Glb(SRC)
doc = g.doc
mats = {m['name']: m for m in doc['materials']}
body = doc['meshes'][0]['primitives'][0]
P = g.accessor(body['attributes']['POSITION']).astype(float)
UV = g.accessor(body['attributes']['TEXCOORD_0']).astype(float)
T = g.accessor(body['indices']).reshape(-1, 3).astype(int)
h = np.load(HEAD)
src_tri = h['src_tri']
assert np.allclose(P[T[src_tri]], h['P'][h['T']], atol=1e-6), 'head.npz was not taken from this GLB'
huv = np.load(UVH)['uv'].astype(float)
assert huv.shape == (len(src_tri), 3, 2)
buv = UV[T[src_tri]]


def png_bytes(arr):
    b = io.BytesIO()
    Image.fromarray(arr).save(b, format='PNG')
    return b.getvalue()


done = {}
for spec in sys.argv[5:]:
    tier, rest = spec.split('=', 1)
    png, viewer = (rest.split('@', 1) + [None])[:2]
    mat = mats[f'M154_{tier.upper()}']
    bsrc = doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
    msrc = doc['textures'][mat['extras']['openyamm_region_mask']['index']]['source']
    base = np.asarray(g.image(bsrc).convert('RGB')).copy()
    mask = np.asarray(g.image(msrc)).copy()
    S, MS = base.shape[0], mask.shape[0]
    f = S // MS
    if S not in done:
        tid, bary = texlib.raster(buv, S, grow=3.0)
        done[S] = texlib.corresponding_uv(tid, bary, huv)
    cov, uvh = done[S]
    head = np.asarray(Image.open(png).convert('RGB'), np.float32)
    base[cov] = np.clip(texlib.bilinear(head, uvh) + 0.5, 0, 255).astype(np.uint8)
    mcov = cov.reshape(MS, f, MS, f).any(axis=(1, 3))
    mm = mask.reshape(MS, MS, -1) if mask.ndim == 3 else mask[..., None]
    live = mcov & (mm.max(-1) > 0)
    mask[live] = 0
    kept = 0
    if live.any():
        assert viewer, f'tier {tier}: mask cells to clear, give <png>@<viewer glb>'
        vg = Glb(viewer)
        vm = next(m for m in vg.doc['materials'] if m['name'] == f'M154_{tier.upper()}')
        vb = np.asarray(vg.image(vg.doc['textures'][vm['pbrMetallicRoughness']['baseColorTexture']['index']]['source'])
                        .convert('RGB'))
        assert vb.shape == base.shape
        zm = np.repeat(np.repeat(live, f, 0), f, 1) & ~cov
        base[zm] = vb[zm]
        kept = int(zm.sum())
        g.set_image(msrc, png_bytes(mask))
    g.set_image(bsrc, png_bytes(base))
    print(f'tier {tier}: head texels {int(cov.sum())} of {S * S}, mask cells under the head {int(mcov.sum())}, '
          f'non-zero there (cleared) {int(live.sum())}, their other texels given the final look {kept}')
g.save(OUT)
print('WROTE', OUT)
