#!/usr/bin/env python3
"""Succubus copy (2026-12-11, L1 item 21: her head masters in references_hd/head/, one tier; the mesh is the witch's,
so work/head_tris.npz is the witch's; the hair class is the jet-black mass, not the blonde hue band).
1K head set of the Witch (tiers A and B) from the item-18 head masters (references_hd/head/ for A, head/tier_b/ for
B), projected onto the head faces' HeadUV. 0 credits. After rob_archpriest_claude/scripts/project_head_ap.py, but no
landmark registration: L1 painted the masters as edits of renders of this very model (head/base_views/, cameras in
cameras.json: orthographic, Blender space of the export), so each view maps a point through its own camera.

Per texel of the head faces (2048 raster, written at 1024): position and smooth normal (work/head_tris.npz,
dump_head_wi.py); per view a z-buffer of the whole body (the hair occludes); a view contributes where the texel is the
front-most surface and the view's pixel is skin (skin texels) or opaque (eye shells, front view only), weight (n.d)^3.
The skin/eye/hair classes are read on tier A's views and used for tier B too (B is a repaint of A with the same
outline; its red-orange hair shares the skin's hue range). Texels no view reaches (under the hair) continue the
projected skin (push-pull fill). Neck seam: the head set's skin just above the jaw plane is blended toward the body paint's
throat colour (fading out SEAM_FADE above the plane), so the face meets the neck without an edge.
Normal: gentle pores from the luminance (high-pass). ORM: the body's median roughness.
Writes textures/su_head_<tier>_basecolor.png (1024), su_head_normal_1k.png, su_head_metal_rough_1k.png and
review/head/projection_<tier>_<view>.png, review/head/align_<view>.png (the model's head outline over the master).
Args: none."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
S = 2048
SEAM, SEAM_FADE = 0.03, 0.022   # body samples within SEAM of the head; blend band above the jaw plane
Z0, Y0, SLOPE = 1.649, 0.04, 0.6   # head_uv_wi.py's jaw plane
FRONT_HALF_Y = 0.08          # the throat and jaw side of the seam (the face's front is y -0.02, the nape 0.17)
D = np.load(HERE.parent / 'rob_witch_claude' / 'work' / 'head_tris.npz')
P, N, HU, BU, PT, HD = D['p'], D['n'], D['hu'], D['bu'], D['part'], D['head'].astype(bool)
EYE_PART = 3
REF = HERE / 'references_hd' / 'head'
CAM = json.load(open(REF / 'base_views' / 'cameras.json'))
RES = CAM['resolution']
OUT = HERE / 'textures'; REV = HERE / 'review' / 'head'; REV.mkdir(parents=True, exist_ok=True)
UP = np.array([0.0, 0.0, 1.0])
VIEWS = {}
for v, c in CAM['cameras'].items():
    vd = np.array(c['view_dir'], float); VIEWS[v] = dict(loc=np.array(c['location'], float), d=-vd, r=np.cross(vd, UP),
                                                         scale=float(c['ortho_scale']))


def to_image(X, view, res=RES):
    c = VIEWS[view]; Q = X - c['loc']
    return (Q @ c['r'] / c['scale'] + 0.5) * res, (0.5 - Q @ UP / c['scale']) * res


def raster(uv, attrs, size):
    out = [np.zeros((size, size, a.shape[2]), np.float32) for a in attrs]
    cov = np.zeros((size, size), bool)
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
        cov[ny, nx] = True
    return out, cov


def zbuffer(view, res=1254):
    c = VIEWS[view]
    sx, sy = to_image(P, view, res); zz = (P - c['loc']) @ c['d']
    Z = np.full((res, res), -1e9); MASK = np.zeros((res, res), bool)
    for k in range(len(P)):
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
        if HD[k] or P[k][:, 2].min() > CAM['cut_z']:
            MASK[y0:y1 + 1, x0:x1 + 1] |= m
    return Z, MASK


def visible(X, view, Z):
    c = VIEWS[view]; res = Z.shape[0]
    sx, sy = to_image(X, view, res)
    sx = sx.astype(int).clip(0, res - 1); sy = sy.astype(int).clip(0, res - 1)
    Zm = ndimage.maximum_filter(Z, 3)
    return ((X - c['loc']) @ c['d']) >= Zm[sy, sx] - 0.004


def sample(img, cols, rows):
    h, w = img.shape[:2]
    x = np.clip(cols, 0, w - 1.001); y = np.clip(rows, 0, h - 1.001)
    x0, y0 = x.astype(int), y.astype(int); fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy) + img[y0 + 1, x0] * (1 - fx) * fy
            + img[y0 + 1, x0 + 1] * fx * fy)


def classes(img):
    """skin = opaque, not the blonde hair (hue 30-60, saturated, as tier A paints it) nor the eye whites"""
    rgb, a = img[..., :3], img[..., 3]
    mx, mn = rgb.max(2), rgb.min(2); sat = (mx - mn) / np.maximum(mx, 1e-6)
    hue = np.degrees(np.arctan2(np.sqrt(3) * (rgb[..., 1] - rgb[..., 2]), 2 * rgb[..., 0] - rgb[..., 1] - rgb[..., 2])) % 360
    eye = (a > 0.9) & (mx > 0.75) & (sat < 0.2)
    # small white spots are the master's highlights (nose, lips, cheeks): skin with their own paint, not eyes
    el, en = ndimage.label(eye)
    es = ndimage.sum(np.ones(eye.shape), el, range(1, en + 1))
    eye &= np.isin(el, 1 + np.nonzero(es >= 600)[0])
    hair = (a > 0.9) & (mx < 0.24) & ~eye          # the jet-black hair mass
    hair = ndimage.binary_opening(hair, iterations=2)
    big, n = ndimage.label(hair)
    size = ndimage.sum(np.ones(hair.shape), big, range(1, n + 1))
    hair = np.isin(big, 1 + np.nonzero(size > 3000)[0])          # the hair mass, not the brows or a freckle
    hair = ndimage.binary_dilation(hair, iterations=3)
    skin = (a > 0.9) & ~hair & ~eye & (mx > 0.2)
    skin = ndimage.binary_erosion(skin, iterations=1)
    # grey pixels (the eye whites in shade) and the whites' light rim are not skin
    _l = rgb.mean(2); med = np.median(_l[skin])
    skin &= ~(ndimage.distance_transform_edt(~eye) < 10) | (_l < 1.15 * med)
    skin &= ~((sat < 0.12) & (mx > 0.3) & (ndimage.distance_transform_edt(~eye) < 40))
    # the hair's shadow on the cheek and under the jaw: dark skin within 30 px of the hair mass
    skin &= ~((ndimage.distance_transform_edt(~hair) < 30) & (_l < 0.75 * med))
    return skin, eye, hair & (a > 0.9)


def push_pull(col, w):
    levels = [(col * w[..., None], w)]
    while levels[-1][1].shape[0] > 4:
        c, ww = levels[-1]
        h = c.shape[0] // 2
        levels.append((c.reshape(h, 2, h, 2, 3).sum((1, 3)), ww.reshape(h, 2, h, 2).sum((1, 3))))
    c, ww = levels[-1]; cur = c / np.maximum(ww, 1e-9)[..., None]
    gm = levels[0][0].reshape(-1, 3).sum(0) / max(levels[0][1].sum(), 1e-9)
    cur = np.where(ww[..., None] > 0, cur, gm)
    for c, ww in reversed(levels[:-1]):
        up = ndimage.zoom(cur, (2, 2, 1), order=1, mode='nearest')
        a = np.clip(ww, 0, 1)[..., None]
        cur = (c / np.maximum(ww, 1e-9)[..., None]) * a + up * (1 - a)
        cur = np.where(ww[..., None] > 0, cur, up)
    return cur


def srgb2lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def lin2srgb(c): return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)


head = np.nonzero(HD)[0]
(pos, nrm, buv, prt), cov = raster(HU[head], [P[head], N[head], BU[head], PT[head][:, None, None].repeat(3, 1).astype(np.float32)], S)
nrm /= np.maximum(np.linalg.norm(nrm, axis=2, keepdims=True), 1e-6)
is_eye = cov & (np.rint(prt[..., 0]) == EYE_PART)
idx = np.nonzero(cov)
X, Nn = pos[idx], nrm[idx]
te = is_eye[idx]
ZB = {}
for view in VIEWS:
    Z, MASK = zbuffer(view)
    ZB[view] = Z
    a = np.asarray(Image.open(REF / f'{view}.png').convert('RGBA'))[..., 3] > 127
    over = np.zeros((RES, RES, 3), np.uint8); over[a] = (90, 90, 90); over[MASK] = (200, 60, 60); over[a & MASK] = (230, 230, 230)
    Image.fromarray(over).resize((512, 512)).save(REV / f'align_{view}.png')
    print('ALIGN', view, 'IoU head+hair outline vs master alpha', round(float((a & MASK).sum() / max((a | MASK).sum(), 1)), 3))
CLS = {}
for view in VIEWS:
    CLS[view] = classes(np.asarray(Image.open(REF / f'{view}.png').convert('RGBA')).astype(np.float32) / 255)
    cm = np.zeros((RES, RES, 3), np.uint8); cm[CLS[view][0]] = (230, 180, 150); cm[CLS[view][1]] = (80, 160, 255)
    Image.fromarray(cm).save(REV / f'classes_{view}.png')

# body skin near the neck seam (for the grade): body skin faces (part 1, not head) within SEAM_FADE of a head face
cent = P.mean(1); head_tree = cKDTree(cent[HD & (PT == 1)])
nb = (~HD) & (PT == 1) & (head_tree.query(cent, distance_upper_bound=SEAM)[0] < SEAM) & (cent[:, 1] < FRONT_HALF_Y)
_bary = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1 / 3, 1 / 3, 1 / 3]], np.float32)
seam_p = np.einsum('kj,fjc->fkc', _bary, P[nb]).reshape(-1, 3)
seam_u = np.einsum('kj,fjc->fkc', _bary, BU[nb]).reshape(-1, 2)
print('SEAM body samples (front half: the nape under the hair is painted hair in the body texture)', len(seam_p))
body_tree = cKDTree(cent[(~HD) & (PT == 1)])
dseam = body_tree.query(X)[0]

_fc = cent[HD & (PT == 1) & (cent[:, 1] < 0.06) & (cent[:, 2] < 1.84)]
_bh = (PT == 2) & (cKDTree(_fc).query(cent)[0] < 0.05)
body_hair_u = np.einsum('kj,fjc->fkc', _bary, BU[_bh]).reshape(-1, 2)
print('HAIR body samples round the face', len(body_hair_u))
SKIN_MED = (0.68, 0.47, 0.39)   # sRGB, the head set's skin (both tiers about this)
orm_body = np.asarray(Image.open(OUT / 'su_metal_rough_1k.png').convert('RGB')).astype(np.float32)
for tier, folder, bodytex in (('a', REF, 'su_basecolor.png'),):
    body = np.asarray(Image.open(OUT / bodytex).convert('RGB')).astype(np.float32) / 255
    bh, bw = body.shape[:2]
    # hair seen on head-set faces (the scalp at the hairline, visible between the veil and the face: the master paints
    # strands there) is graded to the body's own hair paint round the face, so the head set's hair meets the veil's
    fimg = np.asarray(Image.open(folder / '01_front.png').convert('RGBA')).astype(np.float32) / 255
    hsrc = srgb2lin(fimg[..., :3][CLS['01_front'][2]])
    HSRC = (hsrc.mean(0), hsrc.std(0) + 1e-3)
    _hb = body_hair_u[:, 0] * bw - 0.5, (1 - body_hair_u[:, 1]) * bh - 0.5
    hdst = srgb2lin(sample(body, *_hb))
    HDST = (hdst.mean(0), hdst.std(0) + 1e-3)
    acc = np.zeros((len(X), 3)); wsum = np.zeros(len(X))
    for view in VIEWS:
        img = np.asarray(Image.open(folder / f'{view}.png').convert('RGBA')).astype(np.float32) / 255
        skin, eye, hairm = CLS[view]
        vis = visible(X, view, ZB[view])
        cols, rows = to_image(X, view)
        w = np.clip(Nn @ VIEWS[view]['d'], 0, None) ** 3 * vis
        ci = np.clip(np.rint(cols).astype(int), 0, RES - 1); ri = np.clip(np.rint(rows).astype(int), 0, RES - 1)
        ok = np.where(te, (img[ri, ci, 3] > 0.9) & (view == '01_front'), skin[ri, ci] | hairm[ri, ci])
        w = w * ok
        c = srgb2lin(sample(img[..., :3], cols - 0.5, rows - 0.5))
        hh = hairm[ri, ci] & ~te
        c[hh] = np.clip((c[hh] - HSRC[0]) / HSRC[1] * HDST[1] + HDST[0], 0, 1)
        acc += c * w[:, None]; wsum += w
        wm = np.zeros((S, S)); wm[idx] = w
        Image.fromarray((np.clip(wm, 0, 1) * 255).astype(np.uint8)).resize((512, 512)).save(REV / f'projection_{tier}_{view}.png')
    col = np.zeros((S, S, 3)); col[idx] = acc / np.maximum(wsum, 1e-6)[:, None]
    ws = np.zeros((S, S)); ws[idx] = wsum
    a = np.clip(ws / 0.15, 0, 1) * cov * ~is_eye
    lin = push_pull(np.where(a[..., None] > 0, col, 0), a)
    lin = np.where((is_eye & (ws > 0))[..., None], col, lin)
    # texels no view reaches whose own body paint (UVMap) is hair: the scalp at the hairline seen only between the veil
    # and the face from a three-quarter view; a skin fill there read as pale or dark strips beside the temples
    own = srgb2lin(sample(body, buv[..., 0] * bw - 0.5, (1 - buv[..., 1]) * bh - 0.5))
    hairlike = np.linalg.norm(own - HDST[0], axis=-1) < np.linalg.norm(own - srgb2lin(np.array(SKIN_MED)), axis=-1)
    unseen = cov & ~is_eye & (ws < 0.05) & hairlike
    lin = np.where(unseen[..., None], own, lin)
    print('UNSEEN hair-painted head texels', int(unseen.sum()))
    # neck seam: the head set's skin just above the jaw plane (the head set's lower edge) is blended toward the body
    # paint's throat colour (full at the plane, none SEAM_FADE above it): the master's under-jaw is shadow, the body's
    # throat is lit, and a per-channel gain (2-3x there) would have lit the whole jaw
    bc = srgb2lin(sample(body, seam_u[:, 0] * bw - 0.5, (1 - seam_u[:, 1]) * bh - 0.5))
    target = np.median(bc, 0)
    # Succubus (2026-12-11): her body paint's throat is a light peach (linear 0.82/0.33/0.20), her masters' face a fair
    # olive; filling the jaw band and underside with the body's throat read as a flat peach jaw and a line under the
    # lip. The fill takes the face's own skin instead (well-seen skin-like texels: hue 8-40 deg, saturation 0.2-0.6,
    # not the eyes, the lips or the hair), and neck_blend_su.py brings the body's neck to it.
    sk = srgb_of = np.clip(lin2srgb(lin), 0, 1)
    mx, mn = sk.max(-1), sk.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-6)
    hue = np.degrees(np.arctan2(np.sqrt(3) * (sk[..., 1] - sk[..., 2]), 2 * sk[..., 0] - sk[..., 1] - sk[..., 2])) % 360
    face = cov & ~is_eye & (ws > 0.5) & (hue > 8) & (hue < 40) & (sat > 0.2) & (sat < 0.6) & (mx > 0.35)
    print('JAWFILL body throat (lin)', target.round(3), 'face skin (lin)', np.median(lin[face], 0).round(3), 'texels', int(face.sum()))
    target = np.median(lin[face], 0)
    plane = Z0 + np.clip(X[:, 1] - Y0, 0, None) * SLOPE
    t = np.clip((X[:, 2] - plane) / SEAM_FADE, 0, 1); fade = (1 - t * t * (3 - 2 * t)) * ~te
    # and the jaw's underside (facing down, below the mouth): the masters paint it as deep shadow
    u = np.clip((-Nn[:, 2] - 0.2) / 0.4, 0, 1) * (X[:, 2] < 1.69) * ~te
    fade = np.maximum(fade, u * u * (3 - 2 * u))
    lin[idx] = lin[idx] * (1 - fade[:, None]) + target[None] * fade[:, None]
    gain = target
    out = np.clip(lin2srgb(lin), 0, 1)
    _, (iy, ix) = ndimage.distance_transform_edt(~cov, return_indices=True)
    out = out[iy, ix]
    base = Image.fromarray((out * 255 + 0.5).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)
    base.save(OUT / f'su_head_{tier}_basecolor.png')
    print('HEADSET', tier, 'coverage by views', round(float((ws > 0.05).sum() / cov.sum()), 3), 'throat colour (linear)', gain.round(3), 'texels blended', int((fade > 0.05).sum()))
    if tier == 'a':
        L = np.asarray(base.convert('L')).astype(np.float32) / 255
        hp = L - ndimage.gaussian_filter(L, 3)
        gy, gx = np.gradient(ndimage.gaussian_filter(hp, 0.7))
        n = np.dstack([-gx * 2.5, gy * 2.5, np.ones_like(L)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
        Image.fromarray(((n * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)).save(OUT / 'su_head_normal_1k.png')
        rough = float(np.median(orm_body[..., 1]))
        orm = np.dstack([np.full(L.shape, 255.0), np.full(L.shape, rough), np.zeros(L.shape)])
        Image.fromarray(orm.astype(np.uint8)).save(OUT / 'su_head_metal_rough_1k.png')
