"""Hair outside the head set in the head set's grey (audit F5, 2026-12-12; tier B row 7 of
rise_of_baa/audit_20261212/plate_woman_n/REVIEW.md). The hair below the shoulders is body-material faces (part HAIR
outside the head set) whose paint (Meshy's and the V8 master projection in head_set_pw.py) came out pale beige, close
to the skin, while the head set's hair and Maestro's Zealot are grey; at the head set's lower border a horizontal
line showed where the two met. The body hair and the head set's hair below the ears change:
- chroma: Lab a and b move to the median of the head set's upper hair (head-set hair is told from skin by its
  low-passed chroma, since Meshy's parts mix the two), half the texel's own chroma detail kept, on the body hair and all head-set
  hair (its lower part had the same beige); the head set's value darkens by DARK below the ears (strength 0 at
  ZB + 0.10 m to 1 at its 5th height percentile ZB);
- value near the border: each body hair texel's broad L (masked low-pass, sigma 8 px) moves to the broad L of the
  nearest head-set hair texel (3D), weighted exp(-d / FADE) (FADE 4 cm), so the two sets meet without a line; lower
  down the body hair keeps its own value gradient, darkened by DARK (L x DARK) towards the head set's tone.
Runs after `head_set_pw.py <t>` (V8), before `repack_pw.py textures <t>`; gutters re-filled last.

Usage: python3 scripts/hair_tone_pw.py <tier a|b> [DARK, default 0.85]
Writes textures/pw_<t>_basecolor.png and pw_head_<t>_basecolor.png in place (head_set_pw.py rewrites both, so run this
once after every head set run)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
from gutter_fill import coverage, pad  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
T = sys.argv[1]
HAIR, EYE = 2, 3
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


D = np.load(HERE / f'work/head_tris_{T}.npz')
PT, HD, P = D['part'], D['head'].astype(bool), D['p']


from scipy.spatial import cKDTree  # noqa: E402

FADE = 0.04
DARK = float(sys.argv[2]) if len(sys.argv) > 2 else 0.85


def pos_raster(uv, faces, size):
    """per-texel bind position (nan outside) of the given faces (UVs Blender v-up), barycentric at texel centres."""
    im = Image.new('I', (size, size))
    dr = ImageDraw.Draw(im)
    for f in faces:
        dr.polygon([(float(u * size), float((1 - v) * size)) for u, v in uv[f]], fill=int(f) + 1)
    lab = np.asarray(im) - 1
    gy, gx = np.nonzero(lab >= 0)
    f = lab[gy, gx]
    q = np.stack([(gx + 0.5) / size, 1 - (gy + 0.5) / size], 1)
    a, b, c = uv[f, 0], uv[f, 1], uv[f, 2]
    v0, v1, v2 = b - a, c - a, q - a
    den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
    den = np.where(np.abs(den) < 1e-12, 1e-12, den)
    w1 = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / den
    w2 = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / den
    w = np.clip(np.stack([1 - w1 - w2, w1, w2], 1), 0, 1)
    w /= np.maximum(w.sum(1, keepdims=True), 1e-6)
    xyz = np.full((size, size, 3), np.nan)
    xyz[gy, gx] = (P[f] * w[:, :, None]).sum(1)
    return xyz


def broad_l(img_lab, m, sigma):
    mf = m.astype(np.float64)
    L = np.where(m, img_lab[..., 0], 0)
    return ndimage.gaussian_filter(L, sigma) / np.maximum(ndimage.gaussian_filter(mf, sigma), 1e-6)


body_path = HERE / f'textures/pw_{T}_basecolor.png'
body = np.asarray(Image.open(body_path).convert('RGB')).astype(np.float64) / 255
head = np.asarray(Image.open(HERE / f'textures/pw_head_{T}_basecolor.png').convert('RGB')).astype(np.float64) / 255
bxyz = pos_raster(D['bu'], np.nonzero(~HD & (PT == HAIR))[0], body.shape[0])
hxyz = pos_raster(D['hu'], np.nonzero(HD & (PT != EYE))[0], head.shape[0])
blab, hlab = rgb2lab(body), rgb2lab(head)
bm = ~np.isnan(bxyz[..., 0])
# head-set hair by colour, not by part: Meshy's parts 2 and 19 both hold hair (the back of the head) and skin (the
# face); hair has Lab a ~2, b ~3 (beige tips up to b ~8), skin a 13-21, b 15-24. Soft weight on the chroma low-passed
# over 3 px, so the hair-over-face strands keep a smooth edge.
hc = ~np.isnan(hxyz[..., 0])
cf = np.maximum(ndimage.gaussian_filter(hc.astype(np.float64), 3), 1e-6)
sa = ndimage.gaussian_filter(np.where(hc, hlab[..., 1], 0), 3) / cf
sb = ndimage.gaussian_filter(np.where(hc, hlab[..., 2], 0), 3) / cf
whair = np.where(hc, np.clip((10 - sa) / 4, 0, 1) * np.clip((13 - sb) / 4, 0, 1), 0)
hm, core = whair > 0, whair > 0.5
hz = hxyz[..., 2]
ref = (whair > 0.99) & (hz > np.median(hz[core]))                    # the upper half of the head-set hair
a_ref, b_ref = np.median(hlab[ref][:, 1]), np.median(hlab[ref][:, 2])
# the head-set hair fades to the same pale beige below the ears: its value darkens by DARK there, with a strength
# rising from 0 at ZB + 0.10 m to 1 at ZB (ZB: the head-set hair's 5th height percentile); chroma moves everywhere
ZB = float(np.percentile(hz[core], 5))
hs = np.where(hm, np.clip((ZB + 0.10 - hz) / 0.10, 0, 1), 0)
hb = broad_l(hlab, core, 4)
h_src = hlab[hm]
h_out = h_src.copy()
wh = whair[hm]
k = 1 + hs[hm] * wh * (DARK - 1)
h_out[:, 0] = hb[hm] * k + (h_src[:, 0] - hb[hm])
for c, r in ((1, a_ref), (2, b_ref)):
    h_out[:, c] = h_src[:, c] + wh * (r + 0.5 * (h_src[:, c] - r) - h_src[:, c])
hres = head.copy()
hres[hm] = np.clip(lab2rgb(h_out), 0, 1)
hlab2 = rgb2lab(hres)
hb2 = broad_l(hlab2, core, 6)
# body hair: chroma to the head set's grey; broad value near the border from the toned head set (median of the 32
# nearest head-set hair texels in 3D, so a dark under-layer texel cannot print a blotch), elsewhere x DARK
bb = broad_l(blab, bm, 8)
d, nn = cKDTree(hxyz[core]).query(bxyz[bm], k=32)
w = np.exp(-d[:, 0] / FADE)
src = blab[bm]
bb24 = broad_l(blab, bm, 24)
L_far = (bb24[bm] + 0.4 * (bb[bm] - bb24[bm])) * DARK        # mid-scale blotches of the old paint at 40 %
# the nearest head-set texels include the shadowed under-layer of the hair sheets: never darker than the far tone
L_target = np.maximum(np.median(hb2[core][nn], axis=1), L_far) * w + L_far * (1 - w)
out = src.copy()
out[:, 0] = L_target + (src[:, 0] - bb[bm])
out[:, 1] = a_ref + 0.5 * (src[:, 1] - np.median(src[:, 1]))
out[:, 2] = b_ref + 0.5 * (src[:, 2] - np.median(src[:, 2]))
res = body.copy()
res[bm] = np.clip(lab2rgb(out), 0, 1)


def ring_from_centres(img, faces, uvk):
    """texels outside every face's centre raster take the nearest centre-covered texel's value (the ring a triangle
    touches would otherwise keep the old paint: gutter_fill keeps every touched texel)"""
    c = ~np.isnan(pos_raster(D[uvk], np.nonzero(faces)[0], img.shape[0])[..., 0])
    _, (iy, ix) = ndimage.distance_transform_edt(~c, return_indices=True)
    return img[iy, ix]


hres = ring_from_centres(hres, HD, 'hu')
res = ring_from_centres(res, ~HD, 'bu')
huv = D['hu'][HD].copy()
huv[..., 1] = 1 - huv[..., 1]
hres = pad((hres * 255 + 0.5).astype(np.uint8), coverage(huv, hres.shape[0], hres.shape[1]))
Image.fromarray(hres).save(HERE / f'textures/pw_head_{T}_basecolor.png')
print('HAIRTONE', T, 'head-set hair texels', int(hm.sum()), 'core', int(core.sum()), 'darkened', int((hs > 0).sum()), 'ZB', round(ZB, 3))
# gutters last (TEXTURE_QUALITY_PASS.md): the texels round the hair charts still held the old pale paint
uv = D['bu'][~HD].copy()
uv[..., 1] = 1 - uv[..., 1]
res = pad((res * 255 + 0.5).astype(np.uint8), coverage(uv, res.shape[0], res.shape[1]))
Image.fromarray(res).save(body_path)
print('HAIRTONE', T, 'body hair texels', int(bm.sum()), 'head ref a/b', round(float(a_ref), 1), round(float(b_ref), 1),
      'L median', round(float(np.median(src[:, 0])), 1), '->', round(float(np.median(out[:, 0])), 1),
      'b median', round(float(np.median(src[:, 2])), 1), '->', round(float(np.median(out[:, 2])), 1),
      'within FADE of the head set', int((d[:, 0] < FADE).sum()))
