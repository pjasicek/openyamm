"""Head-fix lane: the new head paint on LOD1-3, keeping the far geometry and the rest of the far maps (after
hf_carry.py, before hf_assemble.py). Not fix_variant_maps.py --all: on this GLB the old hair curtain primitive shares
the body's far materials and its transfer overwrote the far maps. Not a decimated new head either: the UV-preserving
quadric wrecked the face at 458/134/83 triangles (work/headfix/out/lods_hf4.png).

1. Stray side plates: loose parts of the LOD1-3 body primitives (primitive 0) lying wholly in the head region
   (lowest point above y 1.33), centred beside the head (|x - x0| > 0.05) and in front of z -0.05 are the remnants
   of the old ear/sideburn flaps (LOD1: 24 triangles at the figure's right temple and cheek, no LOD0 counterpart; the
   old cap hid them, the new close-lying hair does not): dropped from the index list of the LOD and its shadow mesh.
2. Paint: every texel of a far body triangle in the head region (centroid y > 1.33) is put back on the LOD0 body: its
   bind-pose position takes the nearest LOD0 primitive-0 surface sample facing the same way (normal dot > 0.2); when
   that sample lies on the head shell (head.npz src_tri) the texel takes the tier's new head map there (same
   triangle, barycentrics through the head layout) and its region mask goes to 0. LOD2/3: the tier's own far maps
   (per variant M154_<T>_LOD<n>). LOD1 shares LOD0's body maps: texels covered by LOD0's other triangles on them
   (primitive 0 without the head, the old hair curtain; grown 1) are never written.
--atlas (hf7): <png> is the tier's final-look body atlas (hf_face_clone.py / hf_cap_fix.py) and LOD0 keeps its head in
   the body: head hits sample it at the LOD0 body UVs, LOD1 never writes a texel LOD0 uses (head included), LOD1
   mask cells it touches that carry ramps are cleared (their texels take the final look), no side plates dropped (the
   installed cap hides them).
Usage: hf_far.py <in glb> <out glb> <head npz> <uv_head npz> <tier>=<png> [...] [--atlas]"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import texlib  # noqa: E402

SRC, OUT, HEAD, UVH = sys.argv[1:5]
ATLAS = '--atlas' in sys.argv
tiers = dict(s.split('=', 1) for s in sys.argv[5:] if not s.startswith('--'))
X0 = -0.007
g = Glb(SRC)
doc = g.doc
mats = doc['materials']
variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
ex = doc['meshes'][0]['extras']
LODS = ex['openyamm_lods']
SHADOWS = ex['openyamm_shadow_lods']


def png_bytes(arr):
    b = io.BytesIO()
    Image.fromarray(arr).save(b, format='PNG')
    return b.getvalue()


def prim_arrays(p):
    A = p['attributes']
    return (g.accessor(A['POSITION']).astype(float), g.accessor(A['NORMAL']).astype(float),
            g.accessor(A['TEXCOORD_0']).astype(float), g.accessor(p['indices']).reshape(-1, 3).astype(np.int64))


def strays(P, T):
    """Loose parts wholly in the head region, beside the head, in front of the ears' back."""
    _, inv = np.unique(np.round(P, 5), axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    tt = inv[T]
    _, lab = connected_components(coo_matrix((np.ones(len(tt) * 3), (np.r_[tt[:, 0], tt[:, 1], tt[:, 2]],
                                                                   np.r_[tt[:, 1], tt[:, 2], tt[:, 0]])),
                                             shape=(inv.max() + 1,) * 2), directed=False)
    tl = lab[tt[:, 0]]
    c = P[T].mean(1)
    drop = np.zeros(len(T), bool)
    for k in np.unique(tl):
        mk = tl == k
        cc = c[mk].mean(0)
        if P[T[mk]][..., 1].min() > 1.33 and abs(cc[0] - X0) > 0.05 and cc[2] > -0.05:
            drop |= mk
    return drop


P0, N0, UV0, T0 = prim_arrays(doc['meshes'][0]['primitives'][0])
h = np.load(HEAD)
src = h['src_tri']
assert np.allclose(P0[T0[src]], h['P'][h['T']], atol=1e-6), 'head.npz was not taken from this GLB'
huv = np.load(UVH)['uv'].astype(float)
local = -np.ones(len(T0), np.int64)
local[src] = np.arange(len(src))
fn0 = np.cross(P0[T0[:, 1]] - P0[T0[:, 0]], P0[T0[:, 2]] - P0[T0[:, 0]])
fn0 /= np.maximum(np.linalg.norm(fn0, axis=1, keepdims=True), 1e-15)
bar = np.array([(1 - a - b, a, b) for a in np.linspace(0.02, 0.96, 9) for b in np.linspace(0.02, 0.96, 9)
                if a + b <= 0.98])
SP = np.einsum('kc,tcd->tkd', bar, P0[T0]).reshape(-1, 3)
STRI = np.repeat(np.arange(len(T0)), len(bar))
SBAR = np.tile(bar, (len(T0), 1))
tree = cKDTree(SP)
others = np.ones(len(T0), bool)
others[src] = False
protect = {}
heads = {t: np.asarray(Image.open(p).convert('RGB'), np.float32) for t, p in tiers.items()}


def surface_point(Q, NQ):
    _, k = tree.query(Q, k=12)
    ok = np.einsum('nkd,nd->nk', fn0[STRI[k]], NQ) > 0.2
    first = np.where(ok.any(1), ok.argmax(1), 0)
    pick = k[np.arange(len(Q)), first]
    return STRI[pick], SBAR[pick]


report = []
for li, mesh in enumerate(LODS, start=1):
    p = doc['meshes'][mesh]['primitives'][0]
    P, N, UV, T = prim_arrays(p)
    drop = np.zeros(len(T), bool) if ATLAS else strays(P, T)
    if drop.any():
        g.set_accessor(p['indices'], T[~drop].reshape(-1).astype(g.accessor(p['indices']).dtype))
        sp = doc['meshes'][SHADOWS[li]]['primitives'][0]
        SPp, ST = g.accessor(sp['attributes']['POSITION']).astype(float), g.accessor(sp['indices']).reshape(-1, 3)
        sdrop = strays(SPp, ST.astype(np.int64))
        if sdrop.any():
            g.set_accessor(sp['indices'], ST[~sdrop].reshape(-1).astype(g.accessor(sp['indices']).dtype))
        report.append(f'LOD{li}: stray side plates dropped {int(drop.sum())} triangles (shadow {int(sdrop.sum())}) '
                      f'at {np.round(P[T[drop]].reshape(-1, 3).mean(0), 3).tolist()}')
    c = P[T].mean(1)
    TT = T[~drop & (c[:, 1] > 1.33)]
    fuv = UV[TT]
    vn = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-15)
    maps = p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])
    for vi, vname in enumerate(variants):
        t = vname[-1]
        if t not in heads:
            continue
        mat = mats[next(m['material'] for m in maps if vi in m['variants'])]
        bsrc = doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
        msrc = doc['textures'][mat['extras']['openyamm_region_mask']['index']]['source']
        base = np.asarray(g.image(bsrc).convert('RGB')).copy()
        mask = np.asarray(g.image(msrc)).copy()
        S, MS = base.shape[0], mask.shape[0]
        tid, b = texlib.raster(fuv, S, grow=1.5)
        cov = tid >= 0
        if li == 1:
            if S not in protect:
                # LOD0's other users of the body maps: primitive 0 without the head, and every other LOD0 primitive on
                # the body materials (the old hair curtain, shown on B and C)
                puv = [UV0[T0[np.ones(len(T0), bool) if ATLAS else others]]]
                for q in doc['meshes'][0]['primitives'][1:]:
                    if mats[q['material']]['name'].startswith('M154_'):
                        qu = g.accessor(q['attributes']['TEXCOORD_0']).astype(float)
                        puv.append(qu[g.accessor(q['indices']).reshape(-1, 3).astype(np.int64)])
                pt, _ = texlib.raster(np.concatenate(puv), S)
                protect[S] = ndimage.binary_dilation(pt >= 0, iterations=1)
            cov &= ~protect[S]
        ys, xs = np.nonzero(cov)
        tt = TT[tid[ys, xs]]
        bb = b[ys, xs][:, :, None]
        Q = (P[tt] * bb).sum(1)
        NQ = (vn[tt] * bb).sum(1)
        NQ /= np.maximum(np.linalg.norm(NQ, axis=1, keepdims=True), 1e-15)
        tri0, bar0 = surface_point(Q, NQ)
        onhead = local[tri0] >= 0
        if ATLAS:            # the tier's final-look LOD0 atlas at the LOD0 surface point
            hu = (UV0[T0[tri0[onhead]]] * bar0[onhead][:, :, None]).sum(1)
        else:
            hu = (huv[local[tri0[onhead]]] * bar0[onhead][:, :, None]).sum(1)
        base[ys[onhead], xs[onhead]] = np.clip(texlib.bilinear(heads[t], hu) + 0.5, 0, 255).astype(np.uint8)
        cleared = 0
        if ATLAS and S != MS:     # LOD1 writes into LOD0's maps: mask cells it touched that carry ramps are cleared and
            f = S // MS           # their texels all take the final look (the atlas), LOD0's included
            mm = np.zeros((S, S), bool)
            mm[ys[onhead], xs[onhead]] = True
            live = mm.reshape(MS, f, MS, f).any(axis=(1, 3)) & ((mask.max(-1) if mask.ndim == 3 else mask) > 0)
            if live.any():
                mask[live] = 0
                zm = np.repeat(np.repeat(live, f, 0), f, 1)
                base[zm] = np.clip(heads[t][zm] + 0.5, 0, 255).astype(np.uint8)
                g.set_image(msrc, png_bytes(mask))
                cleared = int(live.sum())
        if S == MS:          # far maps (LOD1's mask is LOD0's, cleared by hf_carry.py)
            mm = np.zeros((MS, MS), bool)
            mm[ys[onhead], xs[onhead]] = True
            live = mm & ((mask.max(-1) if mask.ndim == 3 else mask) > 0)
            mask[live] = 0
            cleared = int(live.sum())
            if cleared:
                g.set_image(msrc, png_bytes(mask))
        g.set_image(bsrc, png_bytes(base))
        report.append(f'LOD{li} {mat["name"]}: head texels repainted {int(onhead.sum())} of {len(ys)} candidates, '
                      f'mask texels cleared {cleared}')
g.save(OUT)
for r in report:
    print('FAR', r)
print('WROTE', OUT)
