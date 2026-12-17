"""Head-fix lane, hf7: hf6's eyes, nostrils and mouth into the installed face, keeping the installed skin tone, shading
depth and skin detail everywhere else (the orchestrator's direction after hf6: the new full paint read pale and flat).

Works in the body atlas (M154_<T> base colour, where LOD0 and LOD1 keep the head). Per tier:
  I = the installed final look (the review viewer GLB's M154_<T>: region ramps baked),
  F = hf6's head paint (hf_compose_head.py, head layout) carried to the atlas (same triangle, same barycentrics),
  R = I, except inside the feature masks, where R takes F's gradients with I on the mask's border (Poisson clone):
      eyes with the lids and the under-eye skin (the dark rings), nostrils, mouth, and the dark vertical slits the
      installed paint has on the cheek sides in front of the ears. Masks are ellipses on the face
      (x, y about the face's midline x0; front-facing), so the clone is seamless and the ring shading goes with it.
The base colour gets R on the masked texels. Region-mask cells under them that are not 0 (B, C) are cleared and their
other texels take R (= I, the final look there), as hf_carry.py does. The far LODs take <out dir>/face_<t>_atlas.png
(R over the whole head, final look) through hf_far.py --atlas.
Usage: hf_face_clone.py <in glb> <out glb> <head npz> <uv_head npz> <out dir> <tier>=<F png>@<viewer glb> [...]
       [--preview]"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import texlib  # noqa: E402
from labcolor import lab2rgb, rgb2lab  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith('--')]
PREVIEW = '--preview' in sys.argv
SRC, OUT, HEAD, UVH, OD = args[:5]
OD = Path(OD)
OD.mkdir(parents=True, exist_ok=True)
X0 = -0.007
# feature masks, superellipses (power 4) on the face: (cx offset from X0, cy, rx, ry); eyes mirrored. The eyes reach
# from under the eye (the dark rings) over the brows to the forehead skin. hf6 put its eyes about 1 cm lower than the
# installed paint (on the geometry's lid slit) and its brows where the installed eyes were (top at y 1.469): hf6's brow
# texels get no guidance (they fill as skin), and the installed brows (above BROW_Y) go back over the solved skin
EYES = [(-0.034, 1.466, 0.023, 0.0235), (0.034, 1.466, 0.023, 0.0235)]
BROW_Y = 1.4725
LID_Y = 1.4665          # just above the enlarged opening, below the transplanted brows
CHROMA = 0.5             # share of hf6's colour (a*, b*) gradients kept: its lids and eyes carry a warm or cool cast
LAMBDA = 0.08           # the band correction's data weight against smoothness (a membrane, 0 at the mask border)
# the installed paint's dark vertical slits on the cheek sides in front of the ears (the 'temple slit')
SLITS = [(-0.061, 1.415, 0.011, 0.033), (0.057, 1.437, 0.011, 0.030)]
NOSE = [(0.0, 1.430, 0.021, 0.011)]
MOUTH = [(0.0, 1.405, 0.031, 0.017)]
K, RAD = 8, 0.002        # 3D neighbour graph of the head texels: k nearest within RAD (texel spacing about 0.7 mm)

g = Glb(SRC)
doc = g.doc
mats = {m['name']: m for m in doc['materials']}
body = doc['meshes'][0]['primitives'][0]
P = g.accessor(body['attributes']['POSITION']).astype(float)
UV = g.accessor(body['attributes']['TEXCOORD_0']).astype(float)
T = g.accessor(body['indices']).reshape(-1, 3).astype(int)
h = np.load(HEAD)
src = h['src_tri']
assert np.allclose(P[T[src]], h['P'][h['T']], atol=1e-6), 'head.npz was not taken from this GLB'
huv = np.load(UVH)['uv'].astype(float)
buv = UV[T[src]]
fn = np.cross(P[T[src, 1]] - P[T[src, 0]], P[T[src, 2]] - P[T[src, 0]])
fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-15)


def png_bytes(arr):
    b = io.BytesIO()
    Image.fromarray(arr).save(b, format='PNG')
    return b.getvalue()


def ellipses(Q, NZ, spec):
    m = np.zeros(len(Q), bool)
    for cx, cy, rx, ry in spec:
        m |= (((Q[:, 0] - X0 - cx) / rx) ** 4 + ((Q[:, 1] - cy) / ry) ** 4 < 1) & (NZ > 0.0) & (Q[:, 2] > 0.04)
    return m


def iris(img, ys, xs, Q, tag):
    L = img[ys, xs].mean(1)
    for side, sx in (('his right', -1), ('his left', 1)):
        zone = ((Q[:, 0] - X0) * sx > 0.012) & ((Q[:, 0] - X0) * sx < 0.055) & (Q[:, 1] > 1.455) & (Q[:, 1] < 1.49) \
            & (Q[:, 2] > 0.08)
        if zone.sum() == 0:
            continue
        th = np.percentile(L[zone], 4)
        dk = zone & (L <= th)
        c = Q[dk].mean(0)
        print(f'  {tag} iris {side}: x0{c[0] - X0:+.4f} y {c[1]:.4f} z {c[2]:.4f} ({int(dk.sum())} darkest texels)')


def poisson(Ival, Fval, unk, free, nbr):
    """Per head texel (rows of Ival/Fval): R = I off unk; on unk, sum over its 3D neighbours of (R_p - R_q) equals the
    same sum of F (0 where either texel is in free: harmonic fill there). Texture seams do not cut the graph."""
    ui = np.nonzero(unk)[0]
    idx = -np.ones(len(unk), np.int64)
    idx[ui] = np.arange(len(ui))
    nb = nbr[ui]                                   # (n, K), -1 = none
    ok = nb >= 0
    q = np.where(ok, nb, 0)
    g_ = np.where((ok & ~free[ui][:, None] & ~free[q])[..., None], Fval[ui][:, None] - Fval[q], 0).sum(1)
    inner = ok & unk[q]
    bnd = ok & ~unk[q]
    b = g_ + (np.where(bnd[..., None], Ival[q], 0)).sum(1)
    eps = 1e-3          # a weak pull to I keeps texel groups without a border texel defined
    diag = ok.sum(1) + eps
    b += eps * Ival[ui]
    r, c = np.nonzero(inner)
    A = sparse.csc_matrix((np.r_[diag, -np.ones(len(r))], (np.r_[np.arange(len(ui)), r], np.r_[np.arange(len(ui)),
                                                                                         idx[q[r, c]]])),
                          shape=(len(ui),) * 2)
    lu = splu(A)
    out = Ival.copy()
    out[ui] = np.stack([lu.solve(b[:, k]) for k in range(3)], 1)
    return out


def membrane(data, dmask, unk, nbr):
    """Smooth field c on unk: graph smoothness plus LAMBDA * (c - data)^2 on dmask, c = 0 off unk."""
    ui = np.nonzero(unk)[0]
    idx = -np.ones(len(unk), np.int64)
    idx[ui] = np.arange(len(ui))
    nb = nbr[ui]
    ok = nb >= 0
    q = np.where(ok, nb, 0)
    inner = ok & unk[q]
    w = LAMBDA * dmask[ui]
    r, c = np.nonzero(inner)
    A = sparse.csc_matrix((np.r_[ok.sum(1) + w + 1e-6, -np.ones(len(r))],
                           (np.r_[np.arange(len(ui)), r], np.r_[np.arange(len(ui)), idx[q[r, c]]])),
                          shape=(len(ui),) * 2)
    lu = splu(A)
    out = np.zeros_like(data)
    out[ui] = np.stack([lu.solve(w * data[ui, k]) for k in range(data.shape[1])], 1)
    return out


cache = {}
for spec in args[5:]:
    tier, rest = spec.split('=', 1)
    fpng, viewer = rest.split('@', 1)
    mat = mats[f'M154_{tier.upper()}']
    bsrc = doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
    msrc = doc['textures'][mat['extras']['openyamm_region_mask']['index']]['source']
    base = np.asarray(g.image(bsrc).convert('RGB')).copy()
    rmask = np.asarray(g.image(msrc)).copy()
    S, MS = base.shape[0], rmask.shape[0]
    f = S // MS
    vg = Glb(viewer)
    vm = next(m for m in vg.doc['materials'] if m['name'] == f'M154_{tier.upper()}')
    Iimg = np.asarray(vg.image(vg.doc['textures'][vm['pbrMetallicRoughness']['baseColorTexture']['index']]['source'])
                      .convert('RGB')).astype(np.float64)
    assert Iimg.shape == base.shape
    if S not in cache:
        tid0, bary0 = texlib.raster(buv, S)                       # the texels the head's triangles really cover
        cov0, uvh0 = texlib.corresponding_uv(tid0, bary0, huv)
        ys, xs = np.nonzero(cov0)
        tt = tid0[ys, xs]
        Q = (P[T[src[tt]]] * bary0[ys, xs][:, :, None]).sum(1)
        fm = ellipses(Q, fn[tt, 2], EYES + NOSE + MOUTH + SLITS)
        d_, nbr = cKDTree(Q).query(Q, k=K + 1, distance_upper_bound=RAD)
        nbr = np.where(np.isfinite(d_), nbr, -1)[:, 1:]
        tidg, _ = texlib.raster(buv, S, grow=3.0)
        gut = (tidg >= 0) & ~cov0                                  # gutter texels round the head's charts
        _, (ny, nx) = ndimage.distance_transform_edt(~cov0, return_indices=True)
        cache[S] = (cov0, uvh0, ys, xs, Q, fm, nbr, gut, ny, nx, tt)
    cov0, uvh0, ys, xs, Q, fm, nbr, gut, ny, nx, tt_all = cache[S]
    Fh = np.asarray(Image.open(fpng).convert('RGB'), np.float32)
    Fval = texlib.bilinear(Fh, uvh0[ys, xs] if uvh0.ndim == 3 else uvh0).astype(np.float64)
    # Match the lid opening on this face. The donor eye sits low and narrows
    # to one texel at the first switch. Sample in frontal projection across UV seams.
    eye = ellipses(Q, fn[tt_all, 2], EYES)
    donor = (Q[:, 2] > .07) & (fn[tt_all, 2] > .05) & (abs(Q[:, 1] - 1.455) < .024)
    dst = Q[eye, :2].copy()
    dst[:, 1] = 1.454 + (dst[:, 1] - 1.457) / 1.48
    dist, near = cKDTree(Q[donor, :2]).query(dst, k=4)
    w = 1 / np.maximum(dist, .00005)**2
    blend = np.clip((.016 - abs(Q[eye, 1] - 1.457)) / .005, 0, 1)
    blend *= np.clip((.023 - abs(abs(Q[eye, 0] - X0) - .034)) / .004, 0, 1)
    sampled = np.einsum('ij,ijk->ik', w / w.sum(1, keepdims=True), Fval[donor][near])
    assert (dist[blend > .9, 0] < .002).mean() > .95
    Fval[eye] += blend[:, None] * (sampled - Fval[eye])
    Ival = Iimg[ys, xs]
    # above hf6's upper lid (its lash line tops out at y 1.464) hf6 has its brows and their shadow: no guidance there
    browF = ellipses(Q, fn[tt_all, 2], EYES) & (Q[:, 1] > LID_Y)
    free = np.zeros(len(Q), bool)
    free[browF] = True
    print(f'tier {tier}:')
    Fimg = np.zeros_like(Iimg)
    Fimg[ys, xs] = Fval
    iris(Fimg, ys, xs, Q, 'hf6 paint')
    iris(Iimg, ys, xs, Q, 'installed')
    Ilab, Flab = rgb2lab(np.clip(Ival / 255.0, 0, 1)), rgb2lab(np.clip(Fval / 255.0, 0, 1))
    Flab[:, 1:] *= CHROMA
    Rlab = poisson(Ilab, Flab, fm, free, nbr)
    # the band between hf6's lids and the brows to skin colour: chroma to the cheeks' median, L no darker than the
    # cheeks less 6 (shade under the brow), the correction spread smoothly over the graph and 0 at the mask's border
    ref = (np.abs(np.abs(Q[:, 0] - X0) - 0.037) < 0.012) & (Q[:, 1] > 1.405) & (Q[:, 1] < 1.44) & (Q[:, 2] > 0.06)
    tgt = np.median(Ilab[ref], axis=0)
    corr = np.zeros_like(Rlab)
    corr[free, 1:] = tgt[1:] - Rlab[free, 1:]
    corr[free, 0] = np.maximum(0, tgt[0] - 6.0 - Rlab[free, 0])
    corr = membrane(corr, free, fm, nbr)
    Rlab = Rlab + corr
    print(f'  band to skin: target Lab {tgt.round(1).tolist()}, mean correction {corr[free].mean(0).round(1).tolist()}')
    # the installed brows back over the solved skin: alpha from the colour distance to it, above the installed eyes
    dist = np.linalg.norm(Ilab - Rlab, axis=1)
    alpha = np.clip((dist - 4.0) / 8.0, 0, 1) * (fm & (Q[:, 1] > BROW_Y))
    nb = np.where(nbr >= 0, nbr, np.arange(len(Q))[:, None])
    alpha = 0.5 * alpha + 0.5 * alpha[nb].mean(1)
    Rlab = Rlab * (1 - alpha[:, None]) + Ilab * alpha[:, None]
    Rv = np.clip(lab2rgb(Rlab), 0, 1) * 255.0
    print(f'  installed brow texels put back (alpha > 0.5): {int((alpha > 0.5).sum())}')
    R = Iimg.copy()
    R[ys, xs] = Rv
    feat = np.zeros((S, S), bool)
    feat[ys[fm], xs[fm]] = True
    gfeat = gut & feat[ny, nx]                                  # gutter texels whose nearest head texel changed
    R[gfeat] = R[ny[gfeat], nx[gfeat]]
    feat |= gfeat
    R = np.clip(R + 0.5, 0, 255).astype(np.uint8)
    Iu = np.clip(Iimg + 0.5, 0, 255).astype(np.uint8)
    base[feat] = R[feat]
    mcell = feat.reshape(MS, f, MS, f).any(axis=(1, 3))
    mm = rmask.reshape(MS, MS, -1) if rmask.ndim == 3 else rmask[..., None]
    live = mcell & (mm.max(-1) > 0)
    zm = np.repeat(np.repeat(live, f, 0), f, 1) & ~feat
    base[zm] = Iu[zm]
    if live.any():
        rmask[live] = 0
        g.set_image(msrc, png_bytes(rmask))
    g.set_image(bsrc, png_bytes(base))
    atlas = Iu.copy()
    atlas[feat] = R[feat]
    Image.fromarray(atlas).save(OD / f'face_{tier}_atlas.png')
    print(f'  feature texels {int(fm.sum())} (+{int(gfeat.sum())} gutter), texels above hf6 lids filled as skin {int(free.sum())}, mask cells cleared {int(live.sum())} (their other texels final look '
          f'{int(zm.sum())}) -> {OD / f"face_{tier}_atlas.png"}')
    if PREVIEW:
        yy, xx = np.nonzero(cov0)
        y0, y1, x0, x1 = yy.min(), yy.max() + 1, xx.min(), xx.max() + 1
        pv = [Iu[y0:y1, x0:x1], np.asarray(Fimg, np.uint8)[y0:y1, x0:x1], atlas[y0:y1, x0:x1]]
        edge = feat ^ np.roll(feat, 1, 0) | feat ^ np.roll(feat, 1, 1)
        ov = Iu.copy()
        ov[edge] = (0, 255, 255)
        pv.append(ov[y0:y1, x0:x1])
        Image.fromarray(np.concatenate(pv, 1)).save(OD / f'preview_{tier}.png')
g.save(OUT)
print('WROTE', OUT)
