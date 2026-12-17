#!/usr/bin/env python3
"""T -> R phase, lane B1: repaint a panel Meshy painted in the wrong colour on one side, using the base's own paint
to find the panel. Example: the corrupted angel R paint (2026-12-12): Meshy painted the -x greave's blue panel as
skin while the +x greave came out blue.
Panel texels: covered texels (new layout, work/raster<S>.npz) of triangles in the height band on the given side
whose base colour (the staged source's LOD0 base colour image at the dump's per-vertex UV) is in the base hue range.
Wrong texels: panel texels whose new paint is in the wrong hue range (e.g. skin). Their colour is replaced by the
colour of the same panel on the other side at the same luminance quantile (quantile map of the other side's
panel texels whose new paint is in the right hue range), keeping Meshy's light and shade; the mask is feathered 1.5 px.
Reads and overwrites textures/rob_<t>_raw_graded.png (the input kept once as rob_<t>_raw_graded_prepanel.png);
writes review/paint_t2r/<t>_panel_mask.png. Run after l6_compose.py, before l6_chart_level.py.
Usage: t2r_panel_recolour.py <family> <tier> --side -1 --y 0.1 0.56 (--base-hue 200 265 | --base-grey 0.2 0.3 0.85) --wrong-hue 5 42
                             [--right-hue 200 265] [--probe]"""
import argparse
import io
import json
import shutil
import struct
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage, sparse
from scipy.sparse.csgraph import connected_components

CREATURES = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument('family')
ap.add_argument('tier')
ap.add_argument('--side', type=float, required=True)
ap.add_argument('--y', type=float, nargs=2, required=True)
ap.add_argument('--base-hue', type=float, nargs=2)
ap.add_argument('--base-sat', type=float, default=0.3)
ap.add_argument('--base-grey', type=float, nargs=3, metavar=('SATMAX', 'VMIN', 'VMAX'),
                help='panel = base texels with saturation under SATMAX and value in [VMIN, VMAX] (bare steel that '
                     'the base tinted by its region ramps) instead of --base-hue')
ap.add_argument('--no-base', action='store_true', help='panel = every texel of the band (use with --piece)')
ap.add_argument('--mirror-piece', type=int, nargs=2, metavar=('PIECE', 'REACH_MM'),
                help='panel = texels whose 3D point lies within REACH_MM of LOD0 piece PIECE mirrored in x (the '
                     'counterpart of a separate shell welded into the other side)')
ap.add_argument('--mask', nargs=4, metavar=('GLB', 'IMAGE', 'CHANNEL', 'MIN'),
                help='panel = texels where channel CHANNEL of image IMAGE of GLB (same UVs as the base, e.g. the T '
                     'export\'s region mask) is at least MIN (0-1)')
ap.add_argument('--wrong-hue', type=float, nargs=2, required=True)
ap.add_argument('--wrong-sat', type=float, nargs=2, default=(0.0, 1.0))
ap.add_argument('--wrong-val', type=float, nargs=2, default=(0.0, 1.0))
ap.add_argument('--right-hue', type=float, nargs=2)
ap.add_argument('--piece', type=int, help='this side = only this LOD0 piece (t2r_piece_colour.py numbers)')
ap.add_argument('--probe', action='store_true')
a = ap.parse_args()
right_hue = a.right_hue or a.base_hue
assert right_hue, '--right-hue is needed with --base-grey'
HERE = CREATURES / f'rob_{a.family}_claude'
T = HERE / 'textures'
src = T / f'rob_{a.tier}_raw_graded.png'
keep = T / f'rob_{a.tier}_raw_graded_prepanel.png'
if not keep.exists() and not a.probe:
    shutil.copyfile(src, keep)
col = np.asarray(Image.open(keep if keep.exists() else src).convert('RGB'), np.float32)
S = col.shape[0]
r = np.load(HERE / 'work' / f'raster{S}.npz')
tri_id, bary = r['tri_id'], r['bary']
lay = np.load(HERE / 'work' / 'uv_rob1.npz')
xyz = lay['xyz']
d = np.load(HERE / 'work' / 'lod0_before.npz', allow_pickle=True)
assert len(d['tri']) == len(xyz) and np.array_equal(d['tri'], lay['tri']), 'dump and layout triangles differ'
buv = d['uv'][d['tri']]  # base UV per triangle corner

# base colour image of LOD0's first material in the staged source
stem = json.load(open(HERE / 'texpass.json'))['targets'][0][1]
raw = open(HERE / 'work' / 'before_texpass' / f'{stem}.glb', 'rb').read()
n = struct.unpack('<I', raw[12:16])[0]
doc = json.loads(raw[20:20 + n])
binoff = 20 + n + 8
img = doc['textures'][doc['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
bv = doc['bufferViews'][doc['images'][img]['bufferView']]
data = raw[binoff + bv.get('byteOffset', 0): binoff + bv.get('byteOffset', 0) + bv['byteLength']]
base = np.asarray(Image.open(io.BytesIO(data)).convert('RGB'), np.float32)
BH, BW = base.shape[:2]


def hsv(c):
    h = np.asarray(Image.fromarray(np.clip(c[None], 0, 255).astype(np.uint8)).convert('HSV'), np.float32)[0]
    return h[:, 0] * 360 / 255, h[:, 1] / 255, h[:, 2] / 255


def in_hue(h, rng):
    lo, hi = rng
    return (h >= lo) & (h <= hi) if lo <= hi else (h >= lo) | (h <= hi)


cen = xyz.mean(1)
band = (cen[:, 1] >= a.y[0]) & (cen[:, 1] <= a.y[1])
cov = tri_id >= 0
ys, xs = np.nonzero(cov)
t = tri_id[ys, xs]
keep_b = band[t]
ys, xs, t = ys[keep_b], xs[keep_b], t[keep_b]
q = (buv[t] * bary[ys, xs][:, :, None]).sum(1)
bc = base[np.clip((q[:, 1] * BH).astype(int), 0, BH - 1), np.clip((q[:, 0] * BW).astype(int), 0, BW - 1)]
bh, bs, _ = hsv(bc)
def piece_labels():
    wt_ = d['weld'][d['tri']]
    nw_ = int(d['weld'].max()) + 1
    r_ = np.concatenate([wt_[:, 0], wt_[:, 1], wt_[:, 2]])
    c_ = np.concatenate([wt_[:, 1], wt_[:, 2], wt_[:, 0]])
    _, lab_ = connected_components(sparse.coo_matrix((np.ones(len(r_)), (r_, c_)), shape=(nw_, nw_)), directed=False)
    return lab_[wt_[:, 0]]


if a.mirror_piece:
    from scipy.spatial import cKDTree
    tl_all = piece_labels()
    PT = xyz[tl_all == a.mirror_piece[0]].copy()
    PT[:, :, 0] *= -1
    samples = np.concatenate([(PT * np.array([1 - u - v, u, v])[None, :, None]).sum(1)
                              for u, v in [(i / 10, j / 10) for i in range(11) for j in range(11 - i)]])
    tp_ = (xyz[t] * bary[ys, xs][:, :, None]).sum(1)
    dm, _ = cKDTree(samples).query(tp_)
    panel = (dm < a.mirror_piece[1] / 1000) & (tl_all[t] != a.mirror_piece[0])
elif a.mask:
    mraw = open(Path(a.mask[0]), 'rb').read()
    mn = struct.unpack('<I', mraw[12:16])[0]
    mdoc = json.loads(mraw[20:20 + mn])
    mbv = mdoc['bufferViews'][mdoc['images'][int(a.mask[1])]['bufferView']]
    mdata = mraw[20 + mn + 8 + mbv.get('byteOffset', 0): 20 + mn + 8 + mbv.get('byteOffset', 0) + mbv['byteLength']]
    mimg = np.asarray(Image.open(io.BytesIO(mdata)).convert('RGBA'), np.float32) / 255
    MH, MW = mimg.shape[:2]
    mv = mimg[np.clip((q[:, 1] * MH).astype(int), 0, MH - 1), np.clip((q[:, 0] * MW).astype(int), 0, MW - 1),
              int(a.mask[2])]
    panel = mv >= float(a.mask[3])
elif a.no_base:
    panel = np.ones(len(t), bool)
elif a.base_grey:
    bv_ = bc.max(1) / 255
    panel = (bs < a.base_grey[0]) & (bv_ >= a.base_grey[1]) & (bv_ <= a.base_grey[2])
else:
    panel = in_hue(bh, a.base_hue) & (bs >= a.base_sat)
nh, ns, nv = hsv(col[ys, xs])
this_side = np.sign(cen[t, 0]) == np.sign(a.side)
if a.piece is not None:
    wt = d['weld'][d['tri']]
    nw = int(d['weld'].max()) + 1
    rr = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
    cc = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
    _, lab = connected_components(sparse.coo_matrix((np.ones(len(rr)), (rr, cc)), shape=(nw, nw)), directed=False)
    in_piece = lab[wt[:, 0]][t] == a.piece
    if a.probe:
        bp = in_piece
        print('piece', a.piece, 'texels', int(bp.sum()), 'base hue hist', np.histogram(bh[bp], 12, (0, 360))[0].tolist(),
              'base sat p50', round(float(np.median(bs[bp])), 2), 'new hue hist',
              np.histogram(hsv(col[ys[bp], xs[bp]])[0], 12, (0, 360))[0].tolist())
    this_side &= in_piece
wrong = panel & this_side & in_hue(nh, a.wrong_hue) & (ns >= a.wrong_sat[0]) & (ns <= a.wrong_sat[1]) \
    & (nv >= a.wrong_val[0]) & (nv <= a.wrong_val[1])
good = panel & ~this_side & in_hue(nh, right_hue) & (ns >= 0.25)
if a.mirror_piece:  # the colour source is the mirrored piece itself
    good = (tl_all[t] == a.mirror_piece[0]) & in_hue(nh, right_hue) & (ns >= 0.25)
print('band texels', len(t), 'panel this side', int((panel & this_side).sum()), 'wrong', int(wrong.sum()),
      'panel other side', int((panel & ~this_side).sum()), 'good there', int(good.sum()))
if a.probe:
    ps = panel & this_side
    hist = np.histogram(nh[ps], bins=12, range=(0, 360))[0]
    print('new paint hue histogram on this side panel (30 degree bins):', hist.tolist(),
          'sat p50', round(float(np.median(ns[ps])), 2))
if a.probe or not wrong.any():
    raise SystemExit

lum = col[ys, xs] @ np.array([0.2126, 0.7152, 0.0722], np.float32)
gl = np.sort(lum[good])
gc = col[ys[good], xs[good]][np.argsort(lum[good])]
k = max(len(gc) // 64, 1)
gc = ndimage.uniform_filter1d(gc, k, axis=0)
wl = lum[wrong]
qw = np.argsort(np.argsort(wl)) / max(len(wl) - 1, 1)
new = gc[np.clip((qw * (len(gc) - 1)).round().astype(int), 0, len(gc) - 1)]
m = np.zeros(tri_id.shape, np.float32)
m[ys[wrong], xs[wrong]] = 1
target = col.copy()
target[ys[wrong], xs[wrong]] = new
mf = np.maximum(ndimage.gaussian_filter(m, 1.5), m)[..., None] * cov[..., None]
# the feather reaches neighbours that keep their own colour: blend only towards a blurred target there
tb = np.stack([ndimage.gaussian_filter(target[..., c] * m, 1.5) / np.maximum(ndimage.gaussian_filter(m, 1.5), 1e-4)
               for c in range(3)], -1)
target = np.where(m[..., None] > 0, target, tb)
out = col * (1 - mf) + target * mf
Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(src)
(HERE / 'review' / 'paint_t2r').mkdir(parents=True, exist_ok=True)
Image.fromarray((mf[..., 0] * 255).astype(np.uint8)).resize((1024, 1024)).save(
    HERE / 'review' / 'paint_t2r' / f'{a.tier}_panel_mask.png')
print('PANEL', a.family, a.tier, 'recoloured', int(wrong.sum()), 'texels, other side mean',
      gc.mean(0).round().astype(int).tolist())
