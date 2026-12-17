"""Head-fix lane: colour at the head shell's border (where it meets the body) on both sides: the new head map against
the body as the game shows it (the review viewer GLB of the tier: region ramps baked into M154_<T>'s base colour).
Each border corner is sampled a little inside its triangle (25 % toward the centroid) on both sides; pairs are matched
by position. Reports median Lab head / body for skin-like body samples (the collar's leather excluded by the body's
own hue/saturation) and, with --apply <out png>, shifts the head map's skin texels (hue <= 50 or >= 345, saturation
>= 0.12, value 0.25-0.98) by the Lab difference (clipped to +-12 L, +-8 a/b), feathered by skin likeness.
Usage: hf_seam.py <viewer glb> <tier> <head npz> <uv_head npz> <head png> [--apply <out png>]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import texlib  # noqa: E402
import labcolor as LC  # noqa: E402

vglb, tier, headf, uvf, png = sys.argv[1:6]
apply_out = sys.argv[sys.argv.index('--apply') + 1] if '--apply' in sys.argv else None
g = Glb(vglb)
d = g.doc
body = d['meshes'][0]['primitives'][0]
P = g.accessor(body['attributes']['POSITION']).astype(float)
UV = g.accessor(body['attributes']['TEXCOORD_0']).astype(float)
T = g.accessor(body['indices']).reshape(-1, 3).astype(int)
mat = next(m for m in d['materials'] if m['name'] == f'M154_{tier.upper()}')
btex = np.asarray(g.image(d['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source'])
                  .convert('RGB'), np.float32)
h = np.load(headf)
src = h['src_tri']
assert np.allclose(P[T[src]], h['P'][h['T']], atol=1e-6)
huv = np.load(uvf)['uv'].astype(float)
head = np.asarray(Image.open(png).convert('RGB'), np.float32)
key = lambda x: [tuple(r) for r in np.round(x / 1e-5).astype(np.int64)]  # noqa: E731
# border corners of the head
HT = h['T']
kp = key(h['P'])
edges = {}
for t in HT:
    for e in range(3):
        a, b = sorted((kp[t[e]], kp[t[(e + 1) % 3]]))
        edges[(a, b)] = edges.get((a, b), 0) + 1
border = {k for e, c in edges.items() if c == 1 for k in e}
hs, bs = {}, {}
cen = huv.mean(1)
for ti, t in enumerate(HT):
    for c in range(3):
        k = kp[t[c]]
        if k in border:
            hs.setdefault(k, []).append(texlib.bilinear(head, (0.75 * huv[ti, c] + 0.25 * cen[ti])[None])[0])
inhead = np.zeros(len(T), bool)
inhead[src] = True
# the shell is a loose part over the body: each border vertex pairs with the body triangles whose centroid lies within
# 12 mm of it (sampled at their UV centroids)
from scipy.spatial import cKDTree  # noqa: E402
bt = np.flatnonzero(~inhead)
bc3 = P[T[bt]].mean(1)
tree = cKDTree(bc3)
bcol = texlib.bilinear(btex, UV[T[bt]].mean(1))
kpos = {kp[i]: h["P"][i] for i in range(len(kp))}
for k in border:
    near = tree.query_ball_point(kpos[k], 0.012)
    if near:
        bs[k] = list(bcol[near])
pairs = [(np.mean(hs[k], 0), np.mean(bs[k], 0)) for k in border if k in hs and k in bs]
H = np.array([p[0] for p in pairs])
B = np.array([p[1] for p in pairs])


def hsv(rgb):
    r, g_, b = (rgb[..., i] / 255 for i in range(3))
    mx, mn = np.maximum(np.maximum(r, g_), b), np.minimum(np.minimum(r, g_), b)
    dlt = mx - mn + 1e-9
    hue = np.where(mx == r, (g_ - b) / dlt % 6, np.where(mx == g_, (b - r) / dlt + 2, (r - g_) / dlt + 4)) * 60
    return hue, (mx - mn) / (mx + 1e-9), mx


bh, bsat, bv = hsv(B)
hh, hsat, hv = hsv(H)
skin = ((bh <= 50) | (bh >= 345)) & (bsat >= 0.12) & (bv >= 0.3) & ((hh <= 50) | (hh >= 345)) & (hsat >= 0.12)
print(f'tier {tier}: border vertices {len(border)}, paired {len(pairs)}, skin pairs {int(skin.sum())}')
if skin.sum() < 20:
    print('too few skin pairs: no shift')
    sys.exit(0)
hl = np.median(LC.rgb2lab(H[skin] / 255), 0)
bl = np.median(LC.rgb2lab(B[skin] / 255), 0)
shift = np.clip(bl - hl, [-12, -8, -8], [12, 8, 8])
print(f'  head Lab {np.round(hl, 1)}  body Lab {np.round(bl, 1)}  shift {np.round(shift, 1)}')
if apply_out:
    ih, isat, iv = hsv(head)
    w = (((ih <= 50) | (ih >= 345)) & (isat >= 0.12) & (iv >= 0.25) & (iv <= 0.98)).astype(np.float32)
    from scipy import ndimage
    w = ndimage.gaussian_filter(w, 2.0)
    lab = LC.rgb2lab(head / 255) + shift * w[..., None]
    out = np.clip(LC.lab2rgb(lab) * 255 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(out).save(apply_out)
    print('WROTE', apply_out)
