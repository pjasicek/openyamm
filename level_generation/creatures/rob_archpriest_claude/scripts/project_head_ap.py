#!/usr/bin/env python3
"""1K head set of the Archpriest from the four gated head masters (references_hd/head/clean/, clean_head_masters.py),
projected onto the head faces' HeadUV (0 credits; after mm6_gua_rebuild_claude/scripts/project_heads.py, without its
helmet layers: here the hair is its own part and only occludes).

Registration by landmarks, not by canvas (reviewers r1/r3): each view maps model height z to an image row through a
piecewise-linear curve over its own landmark rows (crown-of-skull top, eye line, mouth line, jaw underside) against the
model's (scripts/head_landmarks.json, measured on the mesh by head_landmarks.py). The profiles sit ~27 px higher than
the front and their lower face is ~7 % shorter; the per-view curve takes both out. Columns: one scale per view (its
eye-to-jaw px per metre) about a reference column (front: the eyes' midpoint = the model's x 0; profiles: the nose tip).

Per texel of the head faces (2048 raster, written at 1024): position and smooth normal; per view a z-buffer of the
whole body except the wings and the halo (the hair occludes); a view contributes where the texel is the front-most
surface, the view's pixel is opaque and of the texel's class (skin texels take only skin pixels: the blonde strands
over the brow in a view must not paint the forehead), weight (n.d)^3. The eye shells take the front view only.
Texels no view reaches (the forehead above the master's lower hairline, under the hair) continue the projected skin
smoothly (push-pull fill). The eye shells take the front's eye region whole (white, lids, lashes); the hair-shell faces
over the brow take the master's strands graded to the model's hair paint.
2026-12-11 (head on the head-only Meshy face): the profiles' skin darker than PROFILE_DARK of their median is shadow
under the hair, not skin; the hair statistics come from the body hair within NEAR of the head set's hair faces; hair
texels the front does not reach, and those within BLEND of the body hair, take the body hair paint there (12 nearest
samples, 3D), so the head set's hair meets the hood's paint without an edge. review/head/viewmap.png: which view paints
each texel (red front, green 03, blue 04).
Normal: skin pores from the luminance (high-pass, gentle). ORM from the body's skin roughness.
Writes textures/ap_head_basecolor.png (1024), ap_head_normal_1k.png, ap_head_metal_rough_1k.png and
review/head/projection_<view>.png (weight maps). Args: [seam gain] (head_seam_ap.py's body / head, default 1)."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parents[1]
S = 2048
D = np.load(HERE / 'work' / 'head_tris.npz')
P, N, HU, BU, PT, HD = D['p'], D['n'], D['hu'], D['bu'], D['part'], D['head'].astype(bool)
LM = json.load(open(HERE / 'scripts' / 'head_landmarks.json'))
EYE_PART = LM['eye_part']; SKIP = set(LM['skip_parts'])          # wings and halo do not occlude
OUT = HERE / 'textures'; REV = HERE / 'review' / 'head'; REV.mkdir(parents=True, exist_ok=True)
# views: direction from the model to the camera, image-right axis (Blender: front -y, up z)
VIEWS = {'01_front': ((0, -1, 0), (1, 0, 0)), '03_left': ((1, 0, 0), (0, 1, 0)),
         '04_right': ((-1, 0, 0), (0, -1, 0)), '02_back': ((0, 1, 0), (-1, 0, 0))}


def raster(uv, attrs, size):
    """per texel barycentric interpolation of attrs (list of (T,3,k) arrays) over triangles in uv (T,3,2)"""
    out = [np.zeros((size, size, a.shape[2]), np.float32) for a in attrs]
    cov = np.zeros((size, size), bool); tid = np.full((size, size), -1, np.int32)
    q = np.stack([uv[..., 0], 1 - uv[..., 1]], -1) * size
    for k in range(len(uv)):
        a, b, c = q[k]
        x0, y0 = np.maximum(np.floor(q[k].min(0)).astype(int) - 1, 0)
        x1, y1 = np.minimum(np.ceil(q[k].max(0)).astype(int) + 1, size - 1)
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-12: continue
        l0 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / den
        l1 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / den
        l2 = 1 - l0 - l1
        m = (l0 >= -0.01) & (l1 >= -0.01) & (l2 >= -0.01)
        ny, nx = ys[m].astype(int), xs[m].astype(int)
        for o, at in zip(out, attrs):
            o[ny, nx] = l0[m, None] * at[k, 0] + l1[m, None] * at[k, 1] + l2[m, None] * at[k, 2]
        cov[ny, nx] = True; tid[ny, nx] = k
    return out, cov, tid


def rowmap(z, zs, rows):
    """model height -> image row, piecewise linear through the landmarks, end slopes extended"""
    zs, rows = np.asarray(zs, float), np.asarray(rows, float)
    o = np.argsort(zs); zs, rows = zs[o], rows[o]
    r = np.interp(z, zs, rows)
    lo, hi = z < zs[0], z > zs[-1]
    r[lo] = rows[0] + (z[lo] - zs[0]) * (rows[1] - rows[0]) / (zs[1] - zs[0])
    r[hi] = rows[-1] + (z[hi] - zs[-1]) * (rows[-1] - rows[-2]) / (zs[-1] - zs[-2])
    return r


def to_image(X, view):
    d, r = (np.array(v, float) for v in VIEWS[view]); L = LM['views'][view]
    rows = rowmap(X[..., 2], LM['model_z'], L['rows'])
    zs = np.array(LM['model_z'], float); rr = np.array(L['rows'], float)
    s = L.get('h_scale') or abs((rr.max() - rr.min()) / (zs.max() - zs.min()))   # px per metre across
    cols = L['ref_col'] + s * (X @ r - LM['model_ref'][view])
    return cols, rows


def zbuffer(view, res=1024):
    d, r = (np.array(v, float) for v in VIEWS[view]); u = np.array([0, 0, 1.0])
    keep = ~np.isin(PT, list(SKIP))
    T = P[keep]
    c = LM['centre']; half = LM['half']
    Q = T - np.array(c)
    sx = (Q @ r / half + 1) * res / 2; sy = (1 - Q @ u / half) * res / 2; zz = Q @ d
    Z = np.full((res, res), -1e9)
    for k in range(len(T)):
        ax, bx, cx = sx[k]; ay, by, cy = sy[k]
        x0, x1 = int(max(min(ax, bx, cx), 0)), int(min(max(ax, bx, cx) + 1, res - 1))
        y0, y1 = int(max(min(ay, by, cy), 0)), int(min(max(ay, by, cy) + 1, res - 1))
        if x1 < x0 or y1 < y0: continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12: continue
        l0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den; l1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
        l2 = 1 - l0 - l1; m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        z = l0 * zz[k, 0] + l1 * zz[k, 1] + l2 * zz[k, 2]
        sub = Z[y0:y1 + 1, x0:x1 + 1]; w = m & (z > sub); sub[w] = z[w]
    return Z, (r, u, d, c, half, res)


def visible(X, view, zb):
    Z, (r, u, d, c, half, res) = zb
    Q = X - np.array(c)
    sx = ((Q @ r / half + 1) * res / 2).astype(int).clip(0, res - 1); sy = ((1 - Q @ u / half) * res / 2).astype(int).clip(0, res - 1)
    # the texel is visible when nothing lies more than 4 mm in front of it (3x3 max: raster gaps)
    Zm = ndimage.maximum_filter(Z, 3)
    return (Q @ d) >= Zm[sy, sx] - 0.004


def sample(img, cols, rows):
    h, w = img.shape[:2]
    x = np.clip(cols, 0, w - 1.001); y = np.clip(rows, 0, h - 1.001)
    x0, y0 = x.astype(int), y.astype(int); fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy) + img[y0 + 1, x0] * (1 - fx) * fy
            + img[y0 + 1, x0 + 1] * fx * fy)


def classes(img):
    """skin = opaque and not the blonde hair (hue 24-32 deg, lighter) nor the white eyes: classifying skin itself
    rejected freckles, pores and the brows and left speckles"""
    rgb, a = img[..., :3], img[..., 3]
    mx, mn = rgb.max(2), rgb.min(2); sat = (mx - mn) / np.maximum(mx, 1e-6)
    hue = np.degrees(np.arctan2(np.sqrt(3) * (rgb[..., 1] - rgb[..., 2]), 2 * rgb[..., 0] - rgb[..., 1] - rgb[..., 2])) % 360
    eye = (a > 0.9) & (mx > 0.75) & (sat < 0.2)
    hair = (hue > 23.5) & (hue < 45) & (sat > 0.2)          # also the dark strands in the hair's shadow
    hair = ndimage.binary_opening(hair, iterations=2)
    hair = ndimage.binary_dilation(hair, iterations=3)
    skin = (a > 0.9) & ~hair & ~eye & (mx > 0.2)          # not the black hair-shadow behind the jaw and ears
    skin = ndimage.binary_erosion(skin, iterations=1)
    return skin, eye


def push_pull(col, w):
    """fill where w is small from the weighted colours around (pyramid down, then up): a smooth continuation of the
    projected skin over the texels no view reaches (the forehead above the master's lower hairline, under the hair)"""
    levels = [(col * w[..., None], w)]
    while levels[-1][1].shape[0] > 4:
        c, ww = levels[-1]
        h = c.shape[0] // 2
        levels.append((c.reshape(h, 2, h, 2, 3).sum((1, 3)), ww.reshape(h, 2, h, 2).sum((1, 3))))
    c, ww = levels[-1]; cur = c / np.maximum(ww, 1e-9)[..., None]
    for c, ww in reversed(levels[:-1]):
        up = np.repeat(np.repeat(cur, 2, 0), 2, 1)
        a = np.clip(ww, 0, 1)[..., None]
        cur = (c / np.maximum(ww, 1e-9)[..., None]) * a + up * (1 - a)
        cur = np.where(ww[..., None] > 0, cur, up)
    return cur


def srgb2lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def lin2srgb(c): return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)


head = np.nonzero(HD)[0]
(pos, nrm, buv, prt), cov, tid = raster(HU[head], [P[head], N[head], BU[head], PT[head][:, None, None].repeat(3, 1).astype(np.float32)], S)
nrm /= np.maximum(np.linalg.norm(nrm, axis=2, keepdims=True), 1e-6)
is_eye = cov & (np.rint(prt[..., 0]) == EYE_PART)
is_hairpart = cov & (np.rint(prt[..., 0]) == 2)
body = np.asarray(Image.open(HERE / 'textures' / 'ap_basecolor.png').convert('RGB')).astype(np.float32) / 255
bh, bw = body.shape[:2]
acc = np.zeros((S, S, 3)); wsum = np.zeros((S, S)); VIEWW = {}; PERVIEW = {}
# hair colour statistics: the front master's hair pixels against the body paint on the hair part's faces
_f = np.asarray(Image.open(HERE / 'references_hd' / 'head' / 'clean' / '01_front.png').convert('RGBA')).astype(np.float32) / 255
_s, _e = classes(_f); _h = _f[..., :3][(_f[..., 3] > 0.9) & ~_s & ~_e]
HAIR_SRC = (_h.mean(0), _h.std(0) + 1e-3)
# the body hair round the head set's hair faces (2026-12-11): within NEAR of them, so the grade matches the hair the
# head set meets, not the darker back of the hood; sampled at 6 points per triangle
NEAR = 0.04
PROFILE_DARK = 0.75
HIGHLIGHT_PX = 600         # white spots smaller than this (master pixels) are highlights, not eyes
HIGHLIGHT_GAIN = 1.12
EYE_RIM_PX = 14
EYE_RIM_LIGHT = 1.2
HAIR_SHADOW_PX = 30
_bary = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1 / 3, 1 / 3, 1 / 3], [0.6, 0.2, 0.2], [0.2, 0.6, 0.2]], np.float32)
_hd_hair = (PT == 2) & HD
_bd_hair = (PT == 2) & ~HD
_cent_h = P[_hd_hair].mean(1)
_tree_h = cKDTree(_cent_h)
_near = _tree_h.query(P[_bd_hair].mean(1), distance_upper_bound=NEAR)[0] < NEAR
_bp = np.einsum('kj,fjc->fkc', _bary, P[_bd_hair][_near]).reshape(-1, 3)
_bu = np.einsum('kj,fjc->fkc', _bary, BU[_bd_hair][_near]).reshape(-1, 2)
_hc = sample(body, _bu[:, 0] * bw - 0.5, (1 - _bu[:, 1]) * bh - 0.5)
_lum = _hc.mean(1)
_ok = _lum > np.percentile(_lum, 10)          # not the dark roots Meshy painted at the parting
BODY_HAIR_P, BODY_HAIR_C = _bp[_ok], _hc[_ok]
BODY_HAIR_TREE = cKDTree(BODY_HAIR_P)
HAIR_DST = (BODY_HAIR_C.mean(0), BODY_HAIR_C.std(0) + 1e-3)
print('HAIR local body samples', len(BODY_HAIR_C))
print('HAIR master', HAIR_SRC[0].round(3), 'model paint', HAIR_DST[0].round(3))
idx = np.nonzero(cov)
X, Nn = pos[idx], nrm[idx]
for view in VIEWS:
    img = np.asarray(Image.open(HERE / 'references_hd' / 'head' / 'clean' / f'{view}.png').convert('RGBA')).astype(np.float32) / 255
    skin, eye = classes(img)
    # small white spots outside the eyes are the master's specular highlights (the nose tip, the lips): as non-skin they
    # left the nose tip to the profiles' grazing samples, a dark brown blob (2026-12-11); they paint the skin round
    # them, HIGHLIGHT_GAIN lighter
    _el, _en = ndimage.label(eye)
    _es = ndimage.sum(np.ones(eye.shape), _el, range(1, _en + 1))
    for _k in 1 + np.nonzero(_es < HIGHLIGHT_PX)[0]:
        _m = _el == _k
        _ring = ndimage.binary_dilation(_m, iterations=6) & ~_m & skin
        if _ring.sum() < 10:
            continue
        img[..., :3][_m] = np.clip(img[..., :3][_ring].mean(0) * HIGHLIGHT_GAIN, 0, 1)
        eye &= ~_m; skin |= _m
    _l = img[..., :3].mean(2)
    _med = np.median(_l[skin])
    if view in ('03_left', '04_right'):
        # the profiles' skin darkens under the hair behind the cheek (the jaw's shadow): below PROFILE_DARK of the
        # view's median skin luminance it is shadow, which the front or the fill paints instead
        skin &= _l > PROFILE_DARK * _med
    # every view: skin within HAIR_SHADOW_PX of the hair and darker than PROFILE_DARK of the median is the hair's
    # shadow on the cheek (the front's face edge under the curls), not the skin's colour
    # (the hair: its large connected regions only; brows and lashes are non-skin too, and their shadows are features)
    _hl, _hn = ndimage.label((img[..., 3] > 0.9) & ~skin & ~eye)
    _hs = ndimage.sum(np.ones_like(_l), _hl, range(1, _hn + 1))
    _big = np.isin(_hl, 1 + np.nonzero(_hs > 20000)[0])
    _near_hair = ndimage.distance_transform_edt(~_big) < HAIR_SHADOW_PX
    skin &= ~(_near_hair & (_l < PROFILE_DARK * _med))
    # light skin pixels round the eyes (the whites' antialiased rim, the lid's shine) painted grey-white flakes on the
    # lids' outer corners, where the model's openings are narrower than the master's (2026-12-11)
    _near_eye = ndimage.distance_transform_edt(~eye) < EYE_RIM_PX
    skin &= ~(_near_eye & (_l > EYE_RIM_LIGHT * _med))
    # and grey pixels (saturation under 0.2): the profiles' eye whites are grey in shade, under the eye class's 0.75
    _rgb = img[..., :3]; _mx = _rgb.max(2)
    skin &= ~(((_mx - _rgb.min(2)) / np.maximum(_mx, 1e-6) < 0.2) & (_mx > 0.3))
    hairmask = (img[..., 3] > 0.9) & ~skin & ~eye
    zb = zbuffer(view)
    vis = visible(X, view, zb)
    cols, rows = to_image(X, view)
    d = np.array(VIEWS[view][0], float)
    # hair-shell texels at (n.d)^1: the crown faces the front at a grazing angle and still takes its strands
    w = np.clip(Nn @ d, 0, None) ** np.where(is_hairpart[idx], 1, 3) * vis
    ci, ri = np.clip(np.rint(cols).astype(int), 0, img.shape[1] - 1), np.clip(np.rint(rows).astype(int), 0, img.shape[0] - 1)
    te = is_eye[idx]; th = is_hairpart[idx]
    # the hair-shell faces over the brow (forehead_faces.py) take whatever the master shows there, skin or hair
    # the eye shells take the front's eye region whole (white, lids and lashes): the model's openings are larger than
    # the master's eyes, so a white-only shell showed white masks
    # the hair-shell faces take the front only (from the profiles they caught the side view's eye and cheek)
    ok = np.where(te | th, (img[ri, ci, 3] > 0.9) & (view == '01_front'), skin[ri, ci])
    w = w * ok
    c = sample(img[..., :3], cols - 0.5, rows - 0.5)
    if th.any():
        # the master's blonde strands over the brow, graded to the model's own hair paint (mean and spread per channel)
        hh = th & hairmask[ri, ci]
        c[hh] = np.clip((c[hh] - HAIR_SRC[0]) / HAIR_SRC[1] * HAIR_DST[1] + HAIR_DST[0], 0, 1)
    PERVIEW[view] = (srgb2lin(c), w)
    wm = np.zeros((S, S)); wm[idx] = w
    VIEWW[view] = wm
    Image.fromarray((np.clip(wm, 0, 1) * 255).astype(np.uint8)).resize((512, 512)).save(REV / f'projection_{view}.png')
    print('VIEW', view, 'texels', int((w > 0.01).sum()), 'of', len(w))
for view, (c, w) in PERVIEW.items():
    acc[idx] += c * w[:, None]; wsum[idx] += w
col = acc / np.maximum(wsum, 1e-6)[..., None]
# debug map: which view paints each texel (red front, green 03 left, blue 04 right), for render_head_ap.py
_vm = np.stack([VIEWW.get(v, np.zeros((S, S))) for v in ('01_front', '03_left', '04_right')], 2)
_vm = _vm / np.maximum(_vm.sum(2, keepdims=True), 1e-6) * cov[..., None]
Image.fromarray((_vm * 255).astype(np.uint8)).resize((1024, 1024)).save(REV / 'viewmap.png')
# the fill takes skin only: from the hair charts and the eye shells beside a skin chart in the atlas it painted dark and
# white patches on the cheeks' edge under the hood (2026-12-11)
a = np.clip(wsum / 0.15, 0, 1) * cov * ~is_hairpart * ~is_eye
# nor from grazing projections of shadowed skin (weight under 0.4, linear luminance under 0.35 of the well-seen skin's
# median: the under-jaw and the cheek's edge under the hood seen edge-on), which filled the unseen cheek edge dark
_lc = col @ np.array([0.2126, 0.7152, 0.0722])
_seen = (a > 0) & (wsum > 0.4)
a = a * ~((wsum < 0.4) & (_lc < 0.35 * np.median(_lc[_seen])))
lin = push_pull(np.where(a[..., None] > 0, col, 0), a)
lin = np.where((is_eye & (wsum > 0))[..., None], col, lin)
# hair-shell texels the front does not reach keep the body's own hair paint (a skin fill there read as flat patches)
ah = np.clip(wsum / 0.15, 0, 1)[..., None]
_hi = np.nonzero(is_hairpart)
_d, _k = BODY_HAIR_TREE.query(pos[_hi], k=12)
_wk = 1.0 / np.maximum(_d, 1e-4)
_local = srgb2lin((BODY_HAIR_C[_k] * _wk[..., None]).sum(1) / _wk.sum(1)[:, None])
local = np.zeros_like(lin); local[_hi] = _local
# within BLEND of the body hair the head set's hair fades into the body's own paint there (no edge at the face outline)
BLEND = 0.02
_t = np.clip(_d[:, 0] / BLEND, 0, 1); _b = 1 - _t * _t * (3 - 2 * _t)
bl = np.zeros(lin.shape[:2]); bl[_hi] = _b
# the face's own body hair paint where it is hair-bright (it is continuous with the hood's faces round it), else the
# neighbours' (Meshy painted the parting's roots dark brown there)
fall = srgb2lin(sample(body, buv[..., 0] * bw - 0.5, (1 - buv[..., 1]) * bh - 0.5))
_fl = fall @ np.array([0.2126, 0.7152, 0.0722]); _ll = local @ np.array([0.2126, 0.7152, 0.0722])
own = np.where((_fl > 0.75 * _ll)[..., None], fall, local)
hair_lin = col * ah + own * (1 - ah)
hair_lin = hair_lin * (1 - bl[..., None]) + own * bl[..., None]
lin = np.where(is_hairpart[..., None], hair_lin, lin)
# seam gain (head_seam_ap.py: body / head luminance across the neck seam), argv[1], default 1
GAIN = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
lin = lin * np.where(is_eye, 1.0, GAIN)[..., None]
out = np.clip(lin2srgb(lin), 0, 1)
# gutter: nearest covered texel
_, (iy, ix) = ndimage.distance_transform_edt(~cov, return_indices=True)
out = out[iy, ix]
base = Image.fromarray((out * 255 + 0.5).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)
base.save(OUT / 'ap_head_basecolor.png')
# normal from luminance (gentle pores and creases), roughness from the body's skin
L = np.asarray(base.convert('L')).astype(np.float32) / 255
hp = L - ndimage.gaussian_filter(L, 3)
gy, gx = np.gradient(ndimage.gaussian_filter(hp, 0.7))
k = 2.5
n = np.dstack([-gx * k, gy * k, np.ones_like(L)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
Image.fromarray(((n * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)).save(OUT / 'ap_head_normal_1k.png')
orm_body = np.asarray(Image.open(HERE / 'textures' / 'ap_metal_rough_1k.png').convert('RGB')).astype(np.float32)
rough = float(np.median(orm_body[..., 1]))
orm = np.dstack([np.full(L.shape, 255.0), np.full(L.shape, rough), np.zeros(L.shape)])
Image.fromarray(orm.astype(np.uint8)).save(OUT / 'ap_head_metal_rough_1k.png')
cover = (wsum > 0.05) & cov
print('HEADSET coverage by views', round(float(cover.sum() / cov.sum()), 3), 'eyes', int(is_eye.sum()), 'rough', rough)
