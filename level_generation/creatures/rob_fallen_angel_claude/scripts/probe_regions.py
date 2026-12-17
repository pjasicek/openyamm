"""Per-vertex region mask channels and base colour of the base LOD0 (no Blender), for picking the parts the variant
removes (kilt, tabs, greaves). Writes an npz with positions, uv, mask, colour and the dominant joint.
Usage: probe_regions.py <glb> <out npz>"""
import sys
import io
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb

g = Glb(sys.argv[1])
d = g.doc
prim = d['meshes'][0]['primitives'][0]
P = g.accessor(prim['attributes']['POSITION'])
UV = g.accessor(prim['attributes']['TEXCOORD_0'])
J = g.accessor(prim['attributes']['JOINTS_0'])
W = g.accessor(prim['attributes']['WEIGHTS_0'])
IDX = g.accessor(prim['indices']).reshape(-1, 3)
mat = d['materials'][0]


def img(tex):
    src = d['textures'][tex]['source']
    return np.asarray(g.image(src).convert('RGBA')).astype(np.float32) / 255


base = img(mat['pbrMetallicRoughness']['baseColorTexture']['index'])
mask = img(mat['extras']['openyamm_region_mask']['index'])


def sample(im, uv):
    h, w = im.shape[:2]
    x = np.clip((uv[:, 0] % 1) * w, 0, w - 1).astype(int)
    y = np.clip((uv[:, 1] % 1) * h, 0, h - 1).astype(int)
    return im[y, x]


col = sample(base, UV)
msk = sample(mask, UV)
skin = d['skins'][0]
names = [d['nodes'][j]['name'] for j in skin['joints']]
dom = J[np.arange(len(J)), W.argmax(1)]
np.savez(sys.argv[2], P=P, UV=UV, col=col, msk=msk, dom=dom, idx=IDX, names=np.array(names), J=J, W=W)
for c in range(4):
    sel = msk[:, c] > 0.5
    if sel.any():
        print('mask ch', c, sel.sum(), P[sel].min(0).round(3), P[sel].max(0).round(3))
print('ramps', list(mat['extras'].get('openyamm_region_ramps', {}))[:8] if isinstance(mat['extras'].get('openyamm_region_ramps'), dict) else str(mat['extras'].get('openyamm_region_ramps'))[:300])
# legs: dominant thigh/calf/foot, colour clusters per height band
for lo, hi in ((0.0, 0.16), (0.16, 0.3), (0.3, 0.5), (0.5, 0.65), (0.65, 0.8), (0.8, 0.95), (0.95, 1.1), (1.1, 1.25)):
    sel = (P[:, 1] >= lo) & (P[:, 1] < hi) & (np.abs(P[:, 0]) < 0.45)
    c = col[sel, :3]
    print(f'y {lo:.2f}-{hi:.2f} n {sel.sum():4d} x {P[sel,0].min():.3f}..{P[sel,0].max():.3f} '
          f'z {P[sel,2].min():.3f}..{P[sel,2].max():.3f} mask0 {(msk[sel,0]>0.5).mean():.2f} col {np.median(c,0).round(2)}')
