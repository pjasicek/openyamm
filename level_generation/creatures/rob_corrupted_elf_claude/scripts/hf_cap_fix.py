"""Head-fix lane, hf7: the installed tier A hair (Meshy cap, material Elf_hair_a: long centre-parted hair, braid band,
pointed ears) kept, its defects fixed locally.

1. Skin flecks: the cap's paint has skin-pink patches inside the hair (the torn edges along the hairline and the flat
   side locks). Texels of the hair parts (the cap and the braid band, LOD0 charts) whose Lab hue is skin (hue < HUE,
   a* > 10; hair sits at hue 65-75, the ears at 41-46) are flagged, grown 2 texels inside the hair charts, and take the
   nearest unflagged hair texel's colour, then a light 3x3 blend inside the filled area.
2. Ears (the two loose ear parts): their skin texels keep their own shading but their mean colour moves to the cheeks'
   (M154_A base colour of this GLB near the cheeks), weighted by how skin-like each texel is.
3. The loose strand (one narrow part hanging in front of the figure's left ear to the shoulder, x 0.063-0.080, y 1.31
   to 1.52: the 'stringy strand' and, seen edge-on, the dark slit at the temple) leaves every LOD and shadow mesh: at
   LOD0 by component, at LOD1-3 every component lying inside its LOD0 box grown 6 mm.
4. The head under the cap (M154_A): head texels with the cap just outward along their normal take the hair's colour,
   shaded (the installed head paint's hair streaks and patches at the temples showed through the side locks' gaps).
   --atlas-out: the final-look atlas hf_face_clone.py wrote for tier A gets the texels changed here (for hf_far.py).
Usage: hf_cap_fix.py <in glb> <out glb> <head npz> [--preview <png>] [--atlas-out <png>]"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import texlib  # noqa: E402
from labcolor import lab2rgb, rgb2lab  # noqa: E402

SRC, OUT, HEAD = sys.argv[1:4]
PREVIEW = sys.argv[sys.argv.index('--preview') + 1] if '--preview' in sys.argv else None
ATLAS_OUT = sys.argv[sys.argv.index('--atlas-out') + 1] if '--atlas-out' in sys.argv else None
X0 = -0.007
HUE = 58.0
g = Glb(SRC)
doc = g.doc
mats = doc['materials']
hair_mat = next(i for i, m in enumerate(mats) if m['name'] == 'Elf_hair_a')


def png_bytes(arr):
    b = io.BytesIO()
    Image.fromarray(arr).save(b, format='PNG')
    return b.getvalue()


def parts(P, T):
    _, inv = np.unique(np.round(P, 5), axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    tt = inv[T]
    _, lab = connected_components(coo_matrix((np.ones(len(tt) * 3), (np.r_[tt[:, 0], tt[:, 1], tt[:, 2]],
                                                                   np.r_[tt[:, 1], tt[:, 2], tt[:, 0]])),
                                             shape=(inv.max() + 1,) * 2), directed=False)
    return lab[tt[:, 0]]


def hair_prims():
    for mi, mesh in enumerate(doc['meshes']):
        for p in mesh['primitives']:
            if p['material'] == hair_mat:
                yield mi, mesh, p


# LOD0 parts: the cap, the braid band, the ears, the strand
p0 = next(p for mi, _, p in hair_prims() if mi == 0)
P = g.accessor(p0['attributes']['POSITION']).astype(float)
UV = g.accessor(p0['attributes']['TEXCOORD_0']).astype(float)
T = g.accessor(p0['indices']).reshape(-1, 3).astype(np.int64)
tl = parts(P, T)
kinds = {}
boxes = {}
for k in np.unique(tl):
    q = P[T[tl == k]].reshape(-1, 3)
    lo, hi = q.min(0), q.max(0)
    ext = hi - lo
    if ext[1] > 0.15 and ext[0] < 0.03 and lo[1] < 1.36:
        kinds[k] = 'strand'
    elif abs((lo[0] + hi[0]) / 2 - X0) > 0.07 and ext[1] < 0.1 and lo[1] > 1.40:
        kinds[k] = 'ear'
    else:
        kinds[k] = 'hair'
    boxes[k] = (lo, hi)
    print(f'LOD0 part {k}: {int((tl == k).sum())} triangles, {kinds[k]}, box {lo.round(3).tolist()} {hi.round(3).tolist()}')
strands = [k for k in kinds if kinds[k] == 'strand']
assert len(strands) == 1, strands

# 1-2. texture
tex = mats[hair_mat]['pbrMetallicRoughness']['baseColorTexture']['index']
isrc = doc['textures'][tex]['source']
img = np.asarray(g.image(isrc).convert('RGB')).copy()
W = img.shape[0]
tid, _ = texlib.raster(UV[T], W)
cov = tid >= 0
part = np.where(cov, tl[np.maximum(tid, 0)], -1)
kind_img = np.full((W, W), '', object)
hairm = np.isin(part, [k for k in kinds if kinds[k] == 'hair'])
earm = np.isin(part, [k for k in kinds if kinds[k] == 'ear'])
lab = rgb2lab(img / 255.0)
hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1]))
flag = hairm & (hue < HUE) & (lab[..., 1] > 10)
flag = ndimage.binary_dilation(flag, iterations=2) & hairm
src_ok = hairm & ~flag
_, (ny, nx) = ndimage.distance_transform_edt(~src_ok, return_indices=True)
out = img.astype(np.float32)
out[flag] = out[ny[flag], nx[flag]]
blur = ndimage.uniform_filter(out, size=(3, 3, 1))
out[flag] = 0.5 * out[flag] + 0.5 * blur[flag]
print(f'hair texels {int(hairm.sum())}, skin flecks refilled {int(flag.sum())} ({100 * flag.mean() / max(hairm.mean(), 1e-9):.1f} %)')

# ear tone: cheek colour from the face (M154_A)
bm = next(m for m in mats if m['name'] == 'M154_A')
body = doc['meshes'][0]['primitives'][0]
BP = g.accessor(body['attributes']['POSITION']).astype(float)
BUV = g.accessor(body['attributes']['TEXCOORD_0']).astype(float)
BT = g.accessor(body['indices']).reshape(-1, 3).astype(np.int64)
c = BP[BT].mean(1)
cheek = (np.abs(np.abs(c[:, 0] - X0) - 0.05) < 0.012) & (c[:, 1] > 1.40) & (c[:, 1] < 1.45) & (c[:, 2] > 0.04)
bimg = np.asarray(g.image(doc['textures'][bm['pbrMetallicRoughness']['baseColorTexture']['index']]['source'])
                  .convert('RGB'))
ctid, _ = texlib.raster(BUV[BT[cheek]], bimg.shape[0])
cheek_lab = np.median(rgb2lab(bimg[ctid >= 0] / 255.0), axis=0)
skin_w = np.clip((62.0 - hue) / 8.0, 0, 1) * earm
olab = rgb2lab(np.clip(out / 255.0, 0, 1))
ear_mean = (olab[earm] * skin_w[earm][:, None]).sum(0) / max(skin_w[earm].sum(), 1e-9)
olab += skin_w[..., None] * (cheek_lab - ear_mean)
out = np.where(earm[..., None], lab2rgb(olab) * 255.0, out)
print(f'ears: {int(earm.sum())} texels, skin mean Lab {ear_mean.round(1).tolist()} -> cheek {cheek_lab.round(1).tolist()}')
res = np.clip(out + 0.5, 0, 255).astype(np.uint8)
g.set_image(isrc, png_bytes(res))
if PREVIEW:
    pv = img.copy()
    pv[flag] = (255, 0, 255)
    Image.fromarray(np.concatenate([pv, res], 1)).save(PREVIEW)

# 4. the head under the cap: the installed head paint has hair streaks and flat patches at the temples and beside the
# ears, and they show through the gaps between the side locks as grey-tan blotches with torn edges. Every head texel
# (M154_A, LOD0 head shell) with the cap outward along its normal (nearest cap sample within CAP_D, direction within
# about 50 degrees of the normal) moves to the hair's median colour, shaded; weights fade out at both limits. The
# face and the front of the forehead are left alone. The side zone in front of the ears goes the same way.
CAP_D, SHADE = 0.015, 0.92
head = np.load(HEAD)
hsrc = head['src_tri']
assert np.allclose(BP[BT[hsrc]], head['P'][head['T']], atol=1e-6), 'head.npz was not taken from this GLB'
bar = np.array([(1 - a_ - b_, a_, b_) for a_ in np.linspace(0.02, 0.96, 9) for b_ in np.linspace(0.02, 0.96, 9)
                if a_ + b_ <= 0.98])
capt = T[np.isin(tl, [k for k in kinds if kinds[k] == 'hair'])]
CS = np.einsum('kc,tcd->tkd', bar, P[capt]).reshape(-1, 3)
CU = np.einsum('kc,tcd->tkd', bar, UV[capt]).reshape(-1, 2)
CC = texlib.bilinear(res.astype(np.float32), CU)
from scipy.spatial import cKDTree  # noqa: E402
ctree = cKDTree(CS)
bsrc = doc['textures'][bm['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
bimg = np.asarray(g.image(bsrc).convert('RGB')).copy()
SB = bimg.shape[0]
htid, hbar = texlib.raster(BUV[BT[hsrc]], SB, grow=2.0)
hy, hx = np.nonzero(htid >= 0)
ht = htid[hy, hx]
HQ = (BP[BT[hsrc[ht]]] * hbar[hy, hx][:, :, None]).sum(1)
hn = np.cross(BP[BT[hsrc, 1]] - BP[BT[hsrc, 0]], BP[BT[hsrc, 2]] - BP[BT[hsrc, 0]])
hn /= np.maximum(np.linalg.norm(hn, axis=1, keepdims=True), 1e-15)
HN = hn[ht]
dist, ci = ctree.query(HQ, distance_upper_bound=CAP_D)
okc = np.isfinite(dist)
ci = np.where(okc, ci, 0)
off = CS[ci] - HQ
cosd = np.einsum('nd,nd->n', off / np.maximum(np.linalg.norm(off, axis=1, keepdims=True), 1e-9), HN)
face = (np.abs(HQ[:, 0] - X0) < 0.055) & (HQ[:, 2] > 0.03)
w = okc * np.clip((cosd - 0.55) / 0.2, 0, 1) * np.clip((CAP_D - np.where(okc, dist, CAP_D)) / 0.004, 0, 1) * ~face
# the side zone: in front of the ears and at the temples the cap does not reach; the head paint there is hair (side
# locks painted on the skin) mixed with torn grey-tan and skin patches. Above the temples it moves to the hair's tone,
# below them (the painted lock in front of the ear) to the cheek's skin; a soft ramp into the face (6.0 +- 0.4 cm off
# the midline) and above the jaw (y 1.40-1.42)
side = np.clip((np.abs(HQ[:, 0] - X0) - 0.056) / 0.008, 0, 1) * np.clip((HQ[:, 1] - 1.40) / 0.02, 0, 1)     * (HQ[:, 2] > -0.03)
wcap = w
w = np.maximum(w, side)
# the hair's median colour, shaded, carrying half of the head paint's own light/dark variation (no blocks: a copy of
# the nearest cap sample's colour drew the cap's triangles as patches)
hair_lab = np.median(rgb2lab(CC / 255.0), axis=0)
cur = rgb2lab(bimg[hy, hx] / 255.0)
loc = cur[:, 0] - ndimage.uniform_filter(rgb2lab(bimg / 255.0)[..., 0], 9)[hy, hx]
tgt = np.repeat(hair_lab[None], len(hy), 0)
tgt[:, 0] = hair_lab[0] + 0.55 * loc
# in the side zone below the temples (the painted lock in front of the ear, down to the jaw) the target is the
# cheek's skin instead: the lock is trimmed. Ramp from skin at y 1.445 to hair at 1.46, only where the cap is not over
skin_t = np.repeat(cheek_lab[None], len(hy), 0)
skin_t[:, 0] = cheek_lab[0] + 0.5 * loc
# A tapered sideburn follows the cap instead of a square patch over the cheek.
hairline = 1.448 + .043 * np.clip((HQ[:, 2] - .015) / .064, 0, 1)
t = np.clip((HQ[:, 1] - hairline) / .018, 0, 1)
t = np.maximum(wcap, t)
tgt = tgt * t[:, None] + skin_t * (1 - t[:, None])
newc = lab2rgb(cur * (1 - w[:, None]) + tgt * w[:, None]) * 255.0
bimg[hy, hx] = np.clip(newc + 0.5, 0, 255).astype(np.uint8)
g.set_image(bsrc, png_bytes(bimg))
if ATLAS_OUT:                     # the final-look atlas (hf_face_clone.py's) with the texels changed here
    fa = np.asarray(Image.open(ATLAS_OUT).convert('RGB')).copy()
    ch = w > 0
    fa[hy[ch], hx[ch]] = bimg[hy[ch], hx[ch]]
    Image.fromarray(fa).save(ATLAS_OUT)
print(f'head under the cap: {int((w > 0.5).sum())} texels painted with the hair above them ({int((w > 0).sum())} touched)')

# 3. the strand out of every LOD and shadow mesh
lo, hi = boxes[strands[0]]
lo, hi = lo - 0.006, hi + 0.006
for mi, mesh, p in hair_prims():
    Pm = g.accessor(p['attributes']['POSITION']).astype(float)
    Tm = g.accessor(p['indices']).reshape(-1, 3).astype(np.int64)
    if mi == 0 or mesh['name'] == doc['meshes'][0]['name'] + '_Shadow':
        tlm = parts(Pm, Tm)
    else:
        tlm = parts(Pm, Tm)
    drop = np.zeros(len(Tm), bool)
    for k in np.unique(tlm):
        mk = tlm == k
        q = Pm[Tm[mk]].reshape(-1, 3)
        if (q >= lo).all() and (q <= hi).all():
            drop |= mk
    g.set_accessor(p['indices'], Tm[~drop].reshape(-1).astype(g.accessor(p['indices']).dtype))
    print(f'{mesh["name"]}: strand {int(drop.sum())} of {len(Tm)} triangles out')
g.save(OUT)
print('WROTE', OUT)
