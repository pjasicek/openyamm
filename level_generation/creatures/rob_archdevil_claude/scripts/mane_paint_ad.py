"""Lower mane strands (audit F5, 2026-12-12; archdevil REVIEW row 1). The head set paints only the upper hair; the
mane below it is body-set faces (part 1 behind the neck) that Meshy painted flat near-black, so from behind the mane
was a black slab with a hard edge where the head set's strands stop (a black box on the shoulders in Death and Dead).
This paints those texels with hair: Lab value and chroma of the head set's hair 4-12 cm above its lowest point, and
vertical strand detail from anisotropic noise in cylindrical coordinates round the neck axis (arc length x height,
sigma 0.6 mm across x 30 mm along), its contrast matched to the head set's hair, so no pattern repeats. The mane
texels are selected by bind position (body faces of part 1 behind the neck plane, above the shoulders) and by their
dark paint; the weight is feathered over 3 px inside the charts, and the chart-border ring is re-filled from the
centre-covered texels (gutter_fill keeps every touched texel).
Runs after ring_paint_ad.py, before fill_ad.sh (f3_rebuild_ad.sh).
Usage: mane_paint_ad.py <uv_ad_f3.npz> <basecolor in> <head basecolor> <basecolor out> [--overlay <png>]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

NPZ, SRC, HEAD, OUT = sys.argv[1:5]
OVERLAY = sys.argv[sys.argv.index('--overlay') + 1] if '--overlay' in sys.argv else None
NECK = np.array([0.0, 0.03, 0.42])       # Bip01 Neck bind position
Y_BACK = 0.02                            # behind this plane (+y is the back)
Z_LO, Z_HI = 0.40, 0.70                  # above the shoulders, below the crown
Z_MANE = 0.50                            # pieces whose median height is above this are mane
V_MAX = 0.16                             # the flat black paint (value 0..1)
SIG_S, SIG_Z, CELL = 0.0006, 0.030, 0.0003
BAND = 0.04                              # the tone: head-set hair 4-12 cm above its lowest point
                                         # (its bottom 4 cm is near-black too)

M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
WHITE = M.sum(1)


def rgb2lab(rgb):
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    t = (lin @ M.T) / WHITE
    f = np.where(t > (6 / 29) ** 3, np.cbrt(t), t / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def lab2rgb(lab):
    fy = (lab[..., 0] + 16) / 116
    f = np.stack([fy + lab[..., 1] / 500, fy, fy - lab[..., 2] / 200], -1)
    t = np.where(f > 6 / 29, f ** 3, 3 * (6 / 29) ** 2 * (f - 4 / 29)) * WHITE
    lin = np.clip(t @ np.linalg.inv(M).T, 0, 1)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)


d = np.load(NPZ, allow_pickle=True)
P, st, tot, lp = d['P'], d['start'], d['total'], d['loops']
# polygons fanned into triangles (loop indices), each triangle keeps its polygon's attributes
owner, loop_ix = [], []
for f, (s0, t) in enumerate(zip(st, tot)):
    for j in range(1, t - 1):
        owner.append(f)
        loop_ix.append((s0, s0 + j, s0 + j + 1))
owner, loop_ix = np.array(owner), np.array(loop_ix)
tri = lp[loop_ix]
fh, fp = d['f_head'].astype(bool)[owner], d['f_part'][owner]


def raster(faces, uvkey, size):
    """per-texel bind position (nan outside) of the faces, barycentric at texel centres; and centre coverage"""
    uv = d[uvkey][loop_ix[faces]]
    im = Image.new('I', (size, size))
    dr = ImageDraw.Draw(im)
    for k, f in enumerate(uv):
        dr.polygon([(float(u * size), float((1 - v) * size)) for u, v in f], fill=k + 1)
    lab = np.asarray(im) - 1
    gy, gx = np.nonzero(lab >= 0)
    k = lab[gy, gx]
    q = np.stack([(gx + 0.5) / size, 1 - (gy + 0.5) / size], 1)
    a, b, c = uv[k, 0], uv[k, 1], uv[k, 2]
    v0, v1, v2 = b - a, c - a, q - a
    den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
    den = np.where(np.abs(den) < 1e-12, 1e-12, den)
    w1 = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / den
    w2 = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / den
    w = np.clip(np.stack([1 - w1 - w2, w1, w2], 1), 0, 1)
    w /= np.maximum(w.sum(1, keepdims=True), 1e-6)
    xyz = np.full((size, size, 3), np.nan)
    xyz[gy, gx] = (P[tri[faces][k]] * w[:, :, None]).sum(1)
    return xyz


body = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float64) / 255
head = np.asarray(Image.open(HEAD).convert('RGB')).astype(np.float64) / 255
S = body.shape[0]

# --- the head set's lowest hair band: tone and strand contrast
hxyz = raster(np.nonzero(fh)[0], 'uv_HeadUV', head.shape[0])
hc = ~np.isnan(hxyz[..., 0])
hlab = rgb2lab(head)
hhair = hc & (hxyz[..., 1] > Y_BACK) & (hlab[..., 0] < 45) & (np.abs(hlab[..., 1]) < 12)
zb = np.percentile(hxyz[..., 2][hhair], 2)
band = hhair & (hxyz[..., 2] >= zb + BAND) & (hxyz[..., 2] < zb + 3 * BAND)
L_ref, a_ref, b_ref = np.median(hlab[band], 0)
hl_low = ndimage.gaussian_filter(np.where(hc, hlab[..., 0], 0), 6) / np.maximum(
    ndimage.gaussian_filter(hc.astype(float), 6), 1e-6)
L_std = float(np.std((hlab[..., 0] - hl_low)[band]))
print(f'HEADHAIR band z {zb + BAND:.3f}..{zb + 3 * BAND:.3f} texels {int(band.sum())} Lab {L_ref:.1f} {a_ref:.1f} {b_ref:.1f} '
      f'strand std {L_std:.1f}')

# --- the lower mane texels of the body set
faces = np.nonzero(~fh & (fp == 1))[0]
bxyz = raster(faces, 'uv_UVMap', S)
bc = ~np.isnan(bxyz[..., 0])
hsv_v = body.max(2)
X, Y, Z = bxyz[..., 0], bxyz[..., 1], bxyz[..., 2]
sel = bc & (Y > Y_BACK) & (Z > Z_LO) & (Z < Z_HI) & (hsv_v < V_MAX)
sel = ndimage.binary_opening(sel, iterations=1) & bc
# the collar's back and the neck under the mane are dark part-1 faces too: keep the connected pieces (UV components) of
# the selection whose median height is above Z_MANE (mane pieces 0.51-0.60, collar and neck pieces 0.43-0.48), so the
# cut follows the chart borders and no horizontal line crosses the mane
comp, ncomp = ndimage.label(sel)
med = ndimage.median(Z, comp, index=np.arange(1, ncomp + 1))
keep = np.zeros(ncomp + 1, bool)
keep[1:] = np.asarray(med) > Z_MANE
sel &= keep[comp]
cov_all = ~np.isnan(raster(np.nonzero(~fh)[0], 'uv_UVMap', S)[..., 0])
num = ndimage.gaussian_filter(sel.astype(float), 1.5)
w = np.where(sel, 1.0, np.clip(num / np.maximum(ndimage.gaussian_filter(bc.astype(float), 1.5), 1e-6), 0, 1)) * bc

# --- strand noise in (arc length round the neck axis, height)
r0 = 0.12
ang = np.arctan2(X - NECK[0], Y - NECK[1])
s_coord, z_coord = ang * r0, Z
m = w > 0
sv, zv = s_coord[m], z_coord[m]
s0, z0 = sv.min() - 0.01, zv.min() - 0.05
ns, nz = int((sv.max() - s0 + 0.01) / CELL) + 2, int((zv.max() - z0 + 0.05) / CELL) + 2
rng = np.random.default_rng(1218)
grid = ndimage.gaussian_filter(rng.standard_normal((ns, nz)), (SIG_S / CELL, SIG_Z / CELL), mode='wrap')
grid2 = ndimage.gaussian_filter(rng.standard_normal((ns, nz)), (3 * SIG_S / CELL, 0.6 * SIG_Z / CELL), mode='wrap')
grid = grid / grid.std() + 0.3 * grid2 / grid2.std()
grid /= grid.std()
n = ndimage.map_coordinates(grid, [(sv - s0) / CELL, (zv - z0) / CELL], order=1, mode='nearest')
lab = rgb2lab(body[m])
new = np.stack([L_ref + L_std * n, np.full_like(n, a_ref), np.full_like(n, b_ref)], 1)
new[:, 0] = np.clip(new[:, 0], 2, 70)
mix = w[m][:, None]
out = body.copy()
out[m] = np.clip(lab2rgb(lab * (1 - mix) + new * mix), 0, 1)

# --- the chart-border ring: texels outside every centre raster take the nearest centre-covered texel
_, (iy, ix) = ndimage.distance_transform_edt(~cov_all, return_indices=True)
ring = ~cov_all & (m[iy, ix])
out[ring] = out[iy[ring], ix[ring]]
Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(OUT)
print('MANE texels', int(sel.sum()), 'feathered', int(m.sum()), 'ring', int(ring.sum()), 'L', round(float(lab[:, 0].mean()), 1),
      '->', round(float(new[:, 0].mean()), 1), '->', OUT)
if OVERLAY:
    ov = (body * 255).astype(np.uint8).copy()
    ov[sel] = (ov[sel] * 0.3 + np.array([0, 255, 0]) * 0.7).astype(np.uint8)
    Image.fromarray(ov).resize((1024, 1024)).save(OVERLAY)
