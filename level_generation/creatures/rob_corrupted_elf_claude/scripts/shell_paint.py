"""Corrupted Elf cloth shells: paint a shell part's texture by projecting orthographic master views onto it.

The views are elf_head_render.py's sets (01_front, 02_back, 03_left, 04_right + cameras.json), rendered from a tier's
viewer GLB in its rest pose (= the bind pose). Masters are edits of those renders with the outline kept, so the same
cameras project them back (proj_views.py: front-most own surface, eroded id mask, best-facing view wins, sets in the
order given, a glancing look for texels no set sees well).

The part's outer primitive (material Elf_<part>) and its lining primitive's triangles with UV area (the rim takes the
outer edge's UVs, zero area, and is left to the outer surface) are projected; a part without a lining primitive (the
A hair cap) has outer charts only. Charts are the connected texel regions of each kind (outer, lining) as rasterised
(any layout: relay_shell_uv.py's sparrow-packed islands or the old column layout). Each chart fills its unpainted
texels from its own nearest painted texel; a chart with under 50 painted texels (a lining no master saw) takes each
texel's colour from the nearest painted outer texel in 3D. The gutters then take the nearest chart texel's colour.
--soften k (0..1, default 1): the result's detail above a 6-texel blur is scaled by k (a master's fold shading that
comes out stripy). Writes <out png> (RGB) and <out png>.json (coverage per set).

--crown c0,c1[,kd]: outer texels facing up past c0..c1 (normal z, smoothstep) blend to the median colour of the painted
outer texels facing up c0-0.25..c0 plus kd (default 1) x the fine detail (the side masters paint the crown only at glancing
angles: radial wedges). --edge-trim d (m): texels within d of the outer border (welded: the face opening and the hem)
are filled from the chart's nearest painted texel instead of projected (the masters' hair bled onto the hood edge).
Usage: shell_paint.py <viewer glb> <part name> <out png> <size> <views dir>[:<masters dir>] [...] [--soften k]
       [--crown c0,c1] [--edge-trim d]
       a views dir holds the renders and cameras.json; the masters dir (default: the views dir) holds the paint."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import proj_views as pv
if '--front-cut' in sys.argv:          # in front of the head the views' round cut reaches k x its radius (the nose tip)
    _k = sys.argv.index('--front-cut')
    pv.FRONT_CUT = float(sys.argv[_k + 1])
    del sys.argv[_k:_k + 2]  # noqa: E402

argv = sys.argv[1:]
SOFTEN = 1.0
CROWN = None
EDGE_TRIM = 0.0
if '--edge-trim' in argv:
    k = argv.index('--edge-trim')
    EDGE_TRIM = float(argv[k + 1])
    del argv[k:k + 2]
if '--crown' in argv:
    k = argv.index('--crown')
    CROWN = tuple(float(v) for v in argv[k + 1].split(','))
    del argv[k:k + 2]
if '--soften' in argv:
    k = argv.index('--soften')
    SOFTEN = float(argv[k + 1])
    del argv[k:k + 2]
GLB, PART, OUT, SIZE = argv[0], argv[1], argv[2], int(argv[3])
SETS = argv[4:]
g = Glb(GLB)
doc = g.doc
mats = [m['name'] for m in doc['materials']]
body_mesh = next(n['mesh'] for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
prims = doc['meshes'][body_mesh]['primitives']


def prim_arrays(p):
    return g.accessor(p['attributes']['POSITION']).astype(float), g.accessor(p['indices']).reshape(-1, 3)


part = next(p for p in prims if mats[p['material']] == f'Elf_{PART}')
PP, PT = prim_arrays(part)
PUV = g.accessor(part['attributes']['TEXCOORD_0']).astype(float)
PN = g.accessor(part['attributes']['NORMAL']).astype(float)
lin = next((p for p in prims if mats[p['material']] == f'Elf_{PART}_lining'), None)
if lin is not None:
    LP, LT = prim_arrays(lin)
    LUV = g.accessor(lin['attributes']['TEXCOORD_0']).astype(float)
    LN = g.accessor(lin['attributes']['NORMAL']).astype(float)
    d1, d2 = LUV[LT[:, 1]] - LUV[LT[:, 0]], LUV[LT[:, 2]] - LUV[LT[:, 0]]
    LT = LT[np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) * SIZE * SIZE > 0.01]   # the rim: zero UV area
    PT = np.r_[PT, LT + len(PP)]
    KIND = np.r_[np.zeros(len(PP)), np.ones(len(LP))]                       # per vertex: 0 outer, 1 lining
    PP, PUV, PN = np.r_[PP, LP], np.r_[PUV, LUV], np.r_[PN, LN]
else:
    KIND = np.zeros(len(PP))
# occluders: every primitive that is not hidden (the viewer GLB keeps one tier's parts), less what the set's render
# deleted (proj_views.render_drops: the quiver in head and bust views, which left the capelet's back behind it to a
# glancing side view, gold rings smeared)
occ_prims = [p for p in prims if not mats[p['material']].startswith('Elf_Hidden')]
occ = [prim_arrays(p) for p in occ_prims]
own_ids = [k for k, p in enumerate(occ_prims) if mats[p['material']] in (f'Elf_{PART}', f'Elf_{PART}_lining')]
body_prim = next(p for p in occ_prims if mats[p['material']].startswith('M154_'))
drop_cache = {}


def occ_for(cams):
    key = (cams.get('mode'), tuple(sorted({k for k, _, _ in cams.get('dropped', [])})))
    if key not in drop_cache:
        drop_cache[key] = [(Po, To[~pv.render_drops(g, p, cams)]) if p is body_prim else (Po, To)
                           for p, (Po, To) in zip(occ_prims, occ)]
    return drop_cache[key]

S = SIZE
have, TP, TN, TK = pv.texels(S, PP, PT, PUV, PN, values=KIND[:, None])
print('texels on the chart', int(have.sum()))
colour, got, report = pv.project(SETS, TP, TN, occ, own_ids, pv.head_point(g), occ_for=occ_for)
idx = np.flatnonzero(have.ravel())
is_lin = TK[:, 0] > 0.5
img = np.zeros((S, S, 3))
flat = img.reshape(-1, 3)
flat[idx[got]] = colour[got]
known = np.zeros(S * S, bool)
known[idx[got]] = True
known = known.reshape(S, S)
if EDGE_TRIM > 0:                                          # the border band: filled from inside the chart
    BP = pv.to_blender(g.accessor(part['attributes']['POSITION']).astype(float))
    BT = g.accessor(part['indices']).reshape(-1, 3)
    _, wv = np.unique(np.round(BP / 1e-6).astype(np.int64), axis=0, return_inverse=True)
    wv = wv.reshape(-1)
    WT = wv[BT]
    e = np.sort(np.r_[WT[:, [0, 1]], WT[:, [1, 2]], WT[:, [2, 0]]], 1)
    ue, ce = np.unique(e, axis=0, return_counts=True)
    rep_v = np.zeros(wv.max() + 1, np.int64)
    rep_v[wv] = np.arange(len(wv))
    be = ue[ce == 1]
    pts = [BP[rep_v[be[:, 0]]] + (BP[rep_v[be[:, 1]]] - BP[rep_v[be[:, 0]]]) * f for f in np.linspace(0, 1, 9)]
    dist, _ = cKDTree(np.concatenate(pts)).query(TP)
    trim = dist < EDGE_TRIM
    kf = known.reshape(-1)
    kf[idx[trim]] = False
    known = kf.reshape(S, S)
    print('edge trim: border edges', len(be), 'texels un-painted', int((trim & got).sum()))
kind = np.full(S * S, -1, np.int8)
kind[idx] = is_lin
kind = kind.reshape(S, S)
lab_o, n_o = ndimage.label(kind == 0)
lab_l, n_l = ndimage.label(kind == 1)
chart = np.where(kind == 1, lab_l + n_o, lab_o)          # 1..n_o outer charts, n_o+1.. lining charts
pos_of = np.full(S * S, -1, np.int64)
pos_of[idx] = np.arange(len(idx))
pos_of = pos_of.reshape(S, S)
src_3d = got & ~is_lin if (got & ~is_lin).any() else got   # the 3D fallback's sources: painted outer texels
tree = cKDTree(TP[src_3d])
src_rc = np.unravel_index(idx[src_3d], (S, S))
out = img.copy()
lin_known = int(known[kind == 1].sum())
fallback = []
for c in range(1, n_o + n_l + 1):
    m = chart == c
    k = m & known
    if k.sum() >= 50:
        _, (iy, ix) = ndimage.distance_transform_edt(~k, return_indices=True)
        out[m] = img[iy[m], ix[m]]
    else:
        _, near = tree.query(TP[pos_of[m]])
        out[m] = img[src_rc[0][near], src_rc[1][near]]
        fallback.append((('lining' if c > n_o else 'outer') + f' {c}', int(m.sum())))
_, (iy, ix) = ndimage.distance_transform_edt(chart == 0, return_indices=True)
if CROWN is not None:                                      # the crown: the well-seen band's colour, smoothed
    c0, c1 = CROWN[:2]
    kd = CROWN[2] if len(CROWN) > 2 else 1.0          # how much of the fine detail stays
    up = TN[:, 2]
    sm = np.clip((up - c0) / (c1 - c0), 0, 1)
    sm = sm * sm * (3 - 2 * sm) * ~is_lin
    rr, cc = np.unravel_index(idx, (S, S))
    srcs = np.flatnonzero(~is_lin & (up < c0) & known.reshape(-1)[idx])
    tgt = np.flatnonzero(sm > 0)
    if len(srcs) and len(tgt):
        band = srcs[up[srcs] > c0 - 0.25]                  # the band just below the crown: its median colour
        col = np.median(out[rr[band], cc[band]], axis=0)[None, :]
        a_ = sm[tgt, None]
        filled = out[iy, ix]
        blur = np.stack([ndimage.gaussian_filter(filled[..., c], 3 * S / 1024) for c in range(3)], -1)
        detail = (filled - blur)[rr[tgt], cc[tgt]]
        out[rr[tgt], cc[tgt]] = (1 - a_) * out[rr[tgt], cc[tgt]] + a_ * (col + kd * detail)
    print('crown texels smoothed', int((sm > 0).sum()), 'fully', int((sm > 0.99).sum()))
img = out[iy, ix]                                          # gutters: the nearest chart texel
print('charts: outer', n_o, 'lining', n_l, '; from the nearest outer texel in 3D (chart, texels):', fallback)
print('lining texels painted', lin_known)
if SOFTEN != 1.0:
    blur = np.stack([ndimage.gaussian_filter(img[..., c], 6 * S / 1024) for c in range(3)], -1)
    img = blur + SOFTEN * (img - blur)
Image.fromarray(np.clip(img * 255 + 0.5, 0, 255).astype(np.uint8)).save(OUT)
json.dump({'texels': int(have.sum()), 'painted': int(got.sum()), 'per_set': report, 'soften': SOFTEN},
          open(OUT + '.json', 'w'), indent=1)
print('WROTE', OUT, 'painted', int(got.sum()), 'of', int(have.sum()), report)
