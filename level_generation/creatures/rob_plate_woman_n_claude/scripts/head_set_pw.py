#!/usr/bin/env python3
"""1K head set of one plate woman tier (0 credits; after rob_archpriest_claude/scripts/project_head_ap.py, simpler):
the tier's composed body paint re-sampled into the head layout (HeadUV) as the base, and the tier's head turnaround
masters (references_hd/head, tier_b/head, tier_c/head) projected over it where they are sharper.

Registration per view, orthographic and isotropic (col = c0 + s * (X . right), row = r0 - s * z):
- tiers A and B (a face with eyes; scripts/head_landmarks_pw.json, read off pixel grids): rows piecewise linear
  through the chin, mouth, nose-tip and eye heights; columns: front by the eye shells' spacing about the eyes'
  midpoint, profiles isotropic (the rows' scale) about the nose tip; the back paints nothing (hair keeps Meshy's);
- tier C (closed helm, no eyes): every view by the helm's silhouette (its top and its widest extent across).
Texels: A and B paint only face skin and eyes from the masters (skin-class pixels: not the hair; eyes from the front
only); hair, helmet and brim keep the body paint (Meshy's hair continues over the head set without an edge). C paints
the whole helm from the masters. Weight (n.d)^3 where the texel is the front-most surface of the tier's own faces in
that view; projections fade out within FADE of the head set's border (the neck seam), and the projected colours are
shifted toward the body paint's mean on the same texels by GRADE (one tone with the neck).
Normal: gentle detail from the luminance (high-pass); ORM: the body's median roughness and metallic on those texels.
Writes textures/pw_head_<t>_basecolor.png, pw_head_<t>_normal_1k.png, pw_head_<t>_metal_rough_1k.png and
review/head/align_<t>_<view>.png (model head points over the master) and review/head/head_<t>.png.
V8 (env V8=1, 2026-12-11; supersedes the hybrid and the landmark/silhouette registration): L1's head_v8 masters are
painted over orthographic renders of the v7 model (references_hd/head_v8/<t>/, on grey 128; the alpha is the render's,
base_views/<view>.png), so each view projects back through its own camera (base_views/cameras.json: centre, ortho
scale, view direction; the GLB frame there is this Blender frame lifted by LIFT). Every head texel takes them (A and B:
face, eyes and the hair inside the head set; C: the whole helm and lower face), weight (n.d)^3 on the front-most
surface, fading out at the head set's border; no tone shift (they are painted on the model's own colours).
Env V8_DIR=<dir> projects another set registered the same way (e.g. the base renders themselves, as a check).
Args: <tier a|b|c>"""
import json, os, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
T = sys.argv[1].lower()
S = 2048
FADE = 0.025
GRADE = 0.7
D = np.load(HERE / 'work' / f'head_tris_{T}.npz')
P, N, HU, BU, PT, HD = D['p'], D['n'], D['hu'], D['bu'], D['part'], D['head'].astype(bool)
MASTERS = HERE / 'references_hd' / {'a': 'head', 'b': 'tier_b/head', 'c': 'tier_c/head'}[T]
V8 = bool(os.environ.get('V8'))
LIFT = 0.8256
if V8:
    MASTERS = Path(os.environ.get('V8_DIR', HERE / 'references_hd' / 'head_v8' / T))
    CAMS = json.load(open(HERE / 'references_hd' / 'head_v8' / T / 'base_views' / 'cameras.json'))
    GRADE = 0.0
    FADE = float(os.environ.get('V8_FADE', 0.006))   # the masters reach the head set's border (v7's pale bands were Meshy's paint kept there)
TEX = HERE / 'textures'; REV = HERE / 'review' / 'head'; REV.mkdir(parents=True, exist_ok=True)
OUT = Path(os.environ.get('HEAD_OUT', TEX)); OUT.mkdir(parents=True, exist_ok=True)   # where the head set is written
VIEWS = {'01_front': ((0, -1, 0), (1, 0, 0)), '03_left': ((1, 0, 0), (0, 1, 0)),
         '04_right': ((-1, 0, 0), (0, -1, 0)), '02_back': ((0, 1, 0), (-1, 0, 0))}
EYE, HAIR = 3, 2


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


def sample(img, cols, rows):
    h, w = img.shape[:2]
    x = np.clip(cols, 0, w - 1.001); y = np.clip(rows, 0, h - 1.001)
    x0, y0 = x.astype(int), y.astype(int); fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy) + img[y0 + 1, x0] * (1 - fx) * fy
            + img[y0 + 1, x0 + 1] * fx * fy)


def hsv(rgb):
    mx, mn = rgb.max(-1), rgb.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-6)
    hue = np.degrees(np.arctan2(np.sqrt(3) * (rgb[..., 1] - rgb[..., 2]), 2 * rgb[..., 0] - rgb[..., 1] - rgb[..., 2])) % 360
    return hue, sat, mx


def eye_blobs(img, n):
    """the n largest eye-white blobs (bright, unsaturated, small) in the face band, centroids (col, row)"""
    rgb, a = img[..., :3], img[..., 3]
    hue, sat, mx = hsv(rgb)
    skin = (a > 0.9) & (sat > 0.2) & ((hue < 40) | (hue > 340))
    near_skin = ndimage.binary_dilation(skin, iterations=6)
    white = (a > 0.9) & (mx > 0.55) & (sat < 0.25) & near_skin
    h = img.shape[0]
    white[: int(0.3 * h)] = False; white[int(0.7 * h):] = False
    lab, k = ndimage.label(white)
    if k == 0: return []
    sz = ndimage.sum(white, lab, range(1, k + 1))
    cand = [(s, i + 1) for i, s in enumerate(sz) if 15 < s < 4000]
    # an eye white has skin all round it: its ring is mostly skin
    good = []
    for s, i in sorted(cand, reverse=True):
        m = lab == i; ring = ndimage.binary_dilation(m, iterations=4) & ~m
        if skin[ring].mean() > 0.4:
            cy, cx = ndimage.center_of_mass(m); good.append((cx, cy, s))
        if len(good) == n: break
    return good


def alpha_box(img):
    a = img[..., 3] > 0.5
    rows = np.nonzero(a.any(1))[0]; cols = np.nonzero(a.any(0))[0]
    return cols.min(), cols.max(), rows.min(), rows.max(), a


# model landmarks
head_ids = np.nonzero(HD)[0]
HP = P[head_ids].reshape(-1, 3)
top_z = HP[:, 2].max()
regions = HP                                   # what counts for the silhouette (C: the helm; A/B: head faces)
# everything of the tier round the head (the helmet brim and hair occlude; A's helmet top is the crown)
ctr = HP.mean(0)
near = np.linalg.norm(P.mean(1) - ctr, axis=1) < 0.3
ALLP = P[near].reshape(-1, 3)
top_all = ALLP[ALLP[:, 0] ** 2 + ALLP[:, 1] ** 2 < 0.15 ** 2][:, 2].max()
eyes_m = None
if (PT[HD] == EYE).any():
    ev = P[HD & (PT == EYE)].reshape(-1, 3)
    eyes_m = [ev[ev[:, 0] > 0].mean(0), ev[ev[:, 0] < 0].mean(0)]
print('MODEL top', round(float(top_all), 4), 'eyes', None if eyes_m is None else [e.round(4).tolist() for e in eyes_m])

def load_master(v):
    im = np.asarray(Image.open(MASTERS / f'{v}.png').convert('RGBA')).astype(np.float32) / 255
    if V8:   # grey-128 paint: the alpha is the base render's (L1 keeps every outline pixel), eroded 2 px
        ra = Image.open(HERE / 'references_hd' / 'head_v8' / T / 'base_views' / f'{v}.png').convert('RGBA')
        ra = np.asarray(ra.getchannel('A').resize((im.shape[1], im.shape[0]), Image.BILINEAR)).astype(np.float32) / 255
        im[..., 3] = ndimage.binary_erosion(ra > 0.5, iterations=2).astype(np.float32)
    return im


imgs = {v: load_master(v) for v in VIEWS}
LM = json.load(open(HERE / 'scripts' / 'head_landmarks_pw.json'))
REG = {}
for v, (d, r) in VIEWS.items():
    d, r = np.array(d, float), np.array(r, float)
    img = imgs[v]; c0_, c1_, r0_, r1_, a = alpha_box(img)
    if V8:
        cam = CAMS['cameras'][v]; vd = np.array(cam['view_dir'], float)
        REG[v] = dict(cam=True, right=np.cross(vd, [0, 0, 1.0]).tolist(), centre=CAMS['centre'],
                      scale=float(cam['ortho_scale']), size=img.shape[1])
    elif T in 'ab' and v in LM[T]:
        L = LM[T][v]; zs = np.array(LM['model_z']); rows = np.array(L['rows'], float)
        sv = abs((rows[0] - rows[-1]) / (zs[-1] - zs[0]))
        if 'eye_cols' in L:
            s = (L['eye_cols'][1] - L['eye_cols'][0]) / (2 * LM['model_eye_x']); ref = (L['eye_cols'][0] + L['eye_cols'][1]) / 2
            mref = 0.0
        else:
            s = sv; ref = L['nose_col']; mref = LM['model_nose_y'] * (r @ np.array([0, 1.0, 0]))
        REG[v] = dict(rows=L['rows'], s=float(s), ref=float(ref), mref=float(mref))
    elif T in 'ab':
        REG[v] = None                                       # the back paints nothing on A and B (hair keeps Meshy's)
    else:                                                   # C: the helm's silhouette (top, widest extent across)
        hp = P[HD].reshape(-1, 3); w = hp @ r
        s = (c1_ - c0_) / (w.max() - w.min())
        REG[v] = dict(s=float(s), c0=float(c0_ - s * w.min()), r0=float(r0_ + s * hp[:, 2].max()))
    print('REG', v, REG[v])


def to_img(X, v):
    r = np.array(VIEWS[v][1], float); g = REG[v]
    if 'cam' in g:   # V8: the base render's orthographic camera (GLB frame = this frame lifted by LIFT)
        Q = X + np.array([0, 0, LIFT]) - np.array(g['centre']); k = g['size'] / g['scale']
        return g['size'] / 2 + (Q @ np.array(g['right'])) * k, g['size'] / 2 - Q[..., 2] * k
    if 'rows' in g:
        zs, rows = np.array(LM['model_z']), np.array(g['rows'], float)
        z = X[..., 2]
        rr = np.interp(z, zs, rows)
        lo, hi = z < zs[0], z > zs[-1]
        rr = np.where(lo, rows[0] + (z - zs[0]) * (rows[1] - rows[0]) / (zs[1] - zs[0]), rr)
        rr = np.where(hi, rows[-1] + (z - zs[-1]) * (rows[-1] - rows[-2]) / (zs[-1] - zs[-2]), rr)
        return g['ref'] + g['s'] * (X @ r - g['mref']), rr
    return g['c0'] + g['s'] * (X @ r), g['r0'] - g['s'] * X[..., 2]


def zbuffer(v, res=1024):
    d, r = (np.array(x, float) for x in VIEWS[v]); u = np.array([0, 0, 1.0])
    Tt = P[near]; half = 0.3
    Q = Tt - ctr
    sx = (Q @ r / half + 1) * res / 2; sy = (1 - Q @ u / half) * res / 2; zz = Q @ d
    Z = np.full((res, res), -1e9)
    for k in range(len(Tt)):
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
    Zm = ndimage.maximum_filter(Z, 3)
    def vis(X):
        Q = X - ctr
        sx = ((Q @ r / half + 1) * res / 2).astype(int).clip(0, res - 1); sy = ((1 - Q @ u / half) * res / 2).astype(int).clip(0, res - 1)
        return (Q @ d) >= Zm[sy, sx] - 0.004
    return vis


# alignment sheets: the model's head points over each master
for v in VIEWS:
    if REG[v] is None: continue
    im = Image.fromarray((imgs[v][..., :3] * 255).astype(np.uint8)).convert('RGB'); dr = ImageDraw.Draw(im)
    dvec = np.array(VIEWS[v][0], float)
    fr = HD & (np.einsum('fkc,c->f', N, dvec) / 3 > 0.2)
    pts = P[fr].mean(1); cs, rs = to_img(pts, v)
    for c_, r_, pp in zip(cs, rs, PT[fr]):
        col = (255, 0, 255) if pp == EYE else (0, 255, 0) if pp in (1, 19, 21) else (0, 160, 255) if pp == HAIR else (255, 255, 0)
        dr.ellipse((float(c_) - 2, float(r_) - 2, float(c_) + 2, float(r_) + 2), fill=col)
    im.resize((512, 512)).save(REV / f'align_{T}_{v}.png')
    if V8:   # the share of the model's facing head points that land inside the render's alpha
        ci = np.clip(np.rint(cs).astype(int), 0, imgs[v].shape[1] - 1); ri = np.clip(np.rint(rs).astype(int), 0, imgs[v].shape[0] - 1)
        print('ALIGN', v, 'inside alpha', round(float((imgs[v][ri, ci, 3] > 0.5).mean()), 4), 'of', len(cs))

def components(tris):
    """connected components of triangles welded by position (0.2 mm)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _, vid = np.unique(np.round(tris.reshape(-1, 3) / 2e-4).astype(np.int64), axis=0, return_inverse=True)
    vid = vid.reshape(-1)
    inc = coo_matrix((np.ones(len(vid)), (np.repeat(np.arange(len(tris)), 3), vid)), shape=(len(tris), vid.max() + 1))
    inc = inc.tocsr()
    return connected_components(inc @ inc.T, directed=False)[1]


# C SPLIT (V8, 2026-12-11): C's head set is the closed helm with its visor plates (the component reaching highest)
# and, under it, the inner head with the face (the other components). L1's masters paint a neat visor and the face
# where the mesh has its lower visor plates and cheek plates, so projected whole they put face and lip colour on the
# plates (v8: the lower face read torn and lumpy). With the split the masters' skin pixels paint only the inner head
# and their gold, steel and dark slit pixels only the helm; each side's gaps are filled from its own seen texels.
CSPLIT = V8 and T == 'c' and not os.environ.get('V8_C_NOSPLIT')
comp = components(P[head_ids]) if CSPLIT else np.zeros(len(head_ids), int)
if CSPLIT:
    helm_c = max(range(comp.max() + 1), key=lambda c: P[head_ids][comp == c][..., 2].max())
    comp = (comp != helm_c).astype(int)          # 0 helm and plates, 1 inner head (skin)
    print('CSPLIT helm tris', int((comp == 0).sum()), 'inner head tris', int((comp == 1).sum()))
(pos, nrm, buv, prt, cpl), cov = raster(HU[head_ids], [P[head_ids], N[head_ids], BU[head_ids],
                                                      PT[head_ids][:, None, None].repeat(3, 1).astype(np.float32),
                                                      comp[:, None, None].repeat(3, 1).astype(np.float32)], S)
nrm /= np.maximum(np.linalg.norm(nrm, axis=2, keepdims=True), 1e-6)
prt = np.rint(prt[..., 0]).astype(int)
cpl = np.rint(cpl[..., 0]).astype(int)
body = np.asarray(Image.open(TEX / f'pw_{T}_basecolor.png').convert('RGB')).astype(np.float32) / 255
bh, bw = body.shape[:2]
idx = np.nonzero(cov)
X, Nn, PR, SK = pos[idx], nrm[idx], prt[idx], cpl[idx] == 1
base = sample(body, buv[idx][:, 0] * bw - 0.5, (1 - buv[idx][:, 1]) * bh - 0.5)
# distance to the head set's border (non-head faces of the tier near the head): the projections fade out there
nonhead = P[~HD & near].mean(1)
dist = cKDTree(nonhead).query(X)[0] if len(nonhead) else np.full(len(X), 1.0)
fade = np.clip(dist / FADE, 0, 1)
if T in 'ab':
    target = np.isin(PR, [1, 19, EYE])
else:
    target = PR == 21
# HYBRID (A and B, default): Meshy's own paint keeps the eyes, brows and forehead (sharp and in place on the shells);
# the masters replace the lower face (nose, mouth, chin, cheeks) outright below the eyes, registered by the
# landmarks, with full weight wherever a view sees the texel (no half blend: v1's blend doubled the lips and brows)
HYBRID = T in 'ab' and not os.environ.get('NOHYBRID') and not V8
if V8:
    target = np.ones(len(X), bool)   # every head texel (A, B: face, eyes, the head set's hair; C: helm and face)
EZ = LM['model_z'][3]
TOPZ = float(os.environ.get('HYBRID_TOP', LM['model_z'][2] - 0.003))  # top: 3 mm under the nose tip (full 8 mm lower)
lowf = np.clip((TOPZ - X[:, 2]) / 0.008, 0, 1) if HYBRID else np.ones(len(X))
if HYBRID:
    # Meshy's region mask labels parts of the chin, lower lip and nose bridge as hair (the old paint kept a second
    # lower lip there): front texels near the midline count as face too; the master's hair pixels still paint nothing
    midface = (PR == HAIR) & (np.abs(X[:, 0]) < 0.032) & (X[:, 1] < -0.004)
    target = (target | midface) & (PR != EYE) & (lowf > 0)
    print('MIDFACE hair-labelled texels taken as face', int((midface & (lowf > 0)).sum()))
acc = np.zeros((len(X), 3)); wsum = np.zeros(len(X))
for v, (d, r) in VIEWS.items():
    if REG[v] is None or (os.environ.get("HYBRID_VIEWS") and v not in os.environ["HYBRID_VIEWS"].split(",")): continue
    d = np.array(d, float)
    img = imgs[v]
    hue, sat, mx = hsv(img[..., :3])
    cols, rows = to_img(X, v)
    ci = np.clip(np.rint(cols).astype(int), 0, img.shape[1] - 1); ri = np.clip(np.rint(rows).astype(int), 0, img.shape[0] - 1)
    opaque = img[ri, ci, 3] > 0.9
    if CSPLIT:
        metal = ((hue > 33) & (hue < 70) & (sat > 0.3) & (mx > 0.3)) | ((sat < 0.14) & (mx > 0.45))
        dark = mx < 0.16
        ok = opaque & np.where(SK, ~metal[ri, ci], metal[ri, ci] | dark[ri, ci])
    elif V8:
        ok = opaque
    elif T in 'ab':
        skinpx =(sat[ri, ci] > 0.15) & ((hue[ri, ci] < 22) | (hue[ri, ci] > 340)) & (mx[ri, ci] > 0.2)
        if HYBRID:  # only the face well inside its skin (the jaw edge against the hair maps onto the wider Meshy jaw)
            skin_img = (sat > 0.15) & ((hue < 22) | (hue > 340)) & (mx > 0.2) & (img[..., 3] > 0.9)
            skin_img = ndimage.binary_opening(skin_img, iterations=2)
            skin_img = ndimage.binary_fill_holes(skin_img)
            skin_img = ndimage.binary_erosion(skin_img, iterations=int(os.environ.get("HYBRID_ERODE", 14)))
            skinpx = skinpx & skin_img[ri, ci]
        ok = np.where(PR == EYE, opaque & (v == '01_front'), opaque & skinpx & (v != '02_back'))
    else:
        ok = opaque
    vis = zbuffer(v)(X)
    w = np.clip(Nn @ d, 0, None) ** 3 * vis * ok * target * np.where(PR == EYE, 1.0, fade)
    c = sample(img[..., :3], cols - 0.5, rows - 0.5)
    if os.environ.get("DEBUG_PATCH"):  # where a texel box (head texture pixels, 2048) samples this master
        u0, v0, u1, v1 = map(int, os.environ["DEBUG_PATCH"].split(","))
        sel = (idx[1] >= u0) & (idx[1] < u1) & (idx[0] >= v0) & (idx[0] < v1) & (w > 0.001)
        dim = Image.fromarray((img[..., :3] * 255).astype(np.uint8)); ddr = ImageDraw.Draw(dim)
        for c_, r_ in zip(cols[sel][::7], rows[sel][::7]): ddr.point((float(c_), float(r_)), fill=(255, 0, 255))
        dim.save(REV / f"debug_patch_{T}_{v}.png"); print("DEBUG", v, int(sel.sum()), "texels")
    acc += c * w[:, None]; wsum += w
    print('VIEW', v, 'texels', int((w > 0.05).sum()), 'of', int(target.sum()))
proj = acc / np.maximum(wsum, 1e-6)[:, None]
seen = wsum > 0.05
# tone: the projection shifted toward the body paint's mean on the same (non-eye) texels
tone = seen & (PR != EYE)
if tone.any():
    shift = (base[tone].mean(0) - proj[tone].mean(0)) * GRADE
    proj = np.clip(proj + np.where((PR == EYE)[:, None], 0, shift), 0, 1)
    print('TONE shift', shift.round(3))
a = np.clip(wsum / 0.25, 0, 1)[:, None]
if HYBRID:
    # the lower face is repainted whole: the masters where a view sees the texel well inside the face's skin, and
    # elsewhere (the Meshy face is a narrower wedge than the masters' broad face, so its sides and its own misplaced
    # lower lip get no master pixel) the masters' skin carried over in texture space (normalised Gaussian fill)
    ac = np.clip(wsum / 0.02, 0, 1)
    A = np.zeros((S, S, 3), np.float32); Wt = np.zeros((S, S), np.float32)
    A[idx] = proj * ac[:, None]; Wt[idx] = ac
    sig = float(os.environ.get('HYBRID_FILL_SIGMA', 24))
    Ab = np.dstack([ndimage.gaussian_filter(A[..., k], sig) for k in range(3)]); Wb = ndimage.gaussian_filter(Wt, sig)
    skin_med = np.median(proj[ac > 0.5], 0) if (ac > 0.5).any() else base.mean(0)
    fillc = Ab[idx] / np.maximum(Wb[idx], 1e-6)[:, None]
    fw = np.clip(Wb[idx] / 0.05, 0, 1)[:, None]
    fillc = fillc * fw + skin_med * (1 - fw)
    proj = proj * ac[:, None] + fillc * (1 - ac[:, None])
    a = (np.where(target, 1.0, 0.0) * lowf * fade)[:, None]
    print('FILL lower-face texels', int((target & (lowf > 0)).sum()), 'seen', int(((ac > 0.5) & target).sum()))
if V8:
    # any view's sight counts (the hair's inner faces beside the cheeks are seen only at grazing angles), and texels no
    # view sees (inner hair, under the brim) take the masters' colour carried over in texture space (normalised
    # Gaussian fill), not Meshy's paint (v7's pale bands beside the cheeks)
    ac = np.clip(wsum / 0.01, 0, 1)
    A = np.zeros((S, S, 3), np.float32); Wt = np.zeros((S, S), np.float32)
    A[idx] = proj * ac[:, None]; Wt[idx] = ac
    sig = float(os.environ.get('V8_FILL_SIGMA', 12))
    Ab = np.dstack([ndimage.gaussian_filter(A[..., k], sig) for k in range(3)]); Wb = ndimage.gaussian_filter(Wt, sig)
    fillc = Ab[idx] / np.maximum(Wb[idx], 1e-6)[:, None]
    fw = np.clip(Wb[idx] / 0.05, 0, 1)
    if CSPLIT:   # each side filled from its own seen texels, wider passes for plates no view sees in the right colour
        fillc = np.zeros((len(X), 3)); fw = np.ones(len(X))
        for side in (False, True):
            m = SK == side; got = np.zeros(len(X), bool)
            for sg in (sig, 3 * sig, 9 * sig):
                A = np.zeros((S, S, 3), np.float32); Wt = np.zeros((S, S), np.float32)
                A[idx[0][m], idx[1][m]] = proj[m] * ac[m, None]; Wt[idx[0][m], idx[1][m]] = ac[m]
                Ab = np.dstack([ndimage.gaussian_filter(A[..., k], sg) for k in range(3)])
                Wb = ndimage.gaussian_filter(Wt, sg)
                wv = Wb[idx]; new = m & ~got & (wv > 1e-3)
                fillc[new] = Ab[idx][new] / wv[new, None]; got |= new
            seen_m = m & (ac > 0.5)
            fillc[m & ~got] = np.median(proj[seen_m], 0) if seen_m.any() else base[m].mean(0)
            print('CSPLIT', 'skin' if side else 'helm', 'texels', int(m.sum()), 'seen', int(seen_m.sum()),
                  'median', (np.median(proj[seen_m], 0) * 255).round().tolist() if seen_m.any() else None)
    proj = proj * ac[:, None] + fillc * (1 - ac[:, None])
    a = (np.maximum(ac, fw) * np.where(PR == EYE, 1.0, fade))[:, None]
    print('V8 texels seen', int((ac > 0.5).sum()), 'filled', int(((ac <= 0.5) & (fw > 0.5)).sum()), 'of', len(X))
if os.environ.get('NOPROJ'):  # Meshy's own face only (the body paint re-sampled), for comparison
    a = a * 0
outc = proj * a + base * (1 - a)
img = np.zeros((S, S, 3), np.float32); img[idx] = outc
_, (iy, ix) = ndimage.distance_transform_edt(~cov, return_indices=True)
img = img[iy, ix]
basec = Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)
basec.save(OUT / (f'pw_head_{T}_basecolor_meshy.png' if os.environ.get('NOPROJ') else f'pw_head_{T}_basecolor.png'))
L = np.asarray(basec.convert('L')).astype(np.float32) / 255
hp = L - ndimage.gaussian_filter(L, 3)
gy, gx = np.gradient(ndimage.gaussian_filter(hp, 0.7))
n = np.dstack([-gx * 2.5, gy * 2.5, np.ones_like(L)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
if os.environ.get('NOPROJ'):
    sys.exit(0)
Image.fromarray(((n * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)).save(OUT / f'pw_head_{T}_normal_1k.png')
orm_body = np.asarray(Image.open(TEX / f'pw_{T}_metal_rough_1k.png').convert('RGB')).astype(np.float32)
oh, ow = orm_body.shape[:2]
ob = sample(orm_body, buv[idx][:, 0] * ow - 0.5, (1 - buv[idx][:, 1]) * oh - 0.5)
if CSPLIT:   # the inner head is skin: A's measured skin roughness and metal (rough 0.53, metal 0.08)
    ob[SK] = [255, 136, 20]
orm = np.zeros((S, S, 3), np.float32); orm[idx] = ob; orm = orm[iy, ix]
orm[..., 0] = 255
Image.fromarray(np.clip(orm, 0, 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(OUT / f'pw_head_{T}_metal_rough_1k.png')
print('HEADSET', T, 'texels', len(X), 'projected', round(float(seen.mean()), 3), 'target', int(target.sum()))
json.dump({k: v for k, v in REG.items()}, open(REV / f'registration_{T}.json', 'w'), indent=1)

if V8 and T in 'ab':
    # V8 hair round the face (A, B): the hair strips beside the cheeks and over the shoulders are body-material faces
    # (part HAIR outside the head set) that Meshy painted pale; the masters paint them too, into the tier's body paint
    # (textures/pw_<t>_basecolor.png, the repack's source: rerun `repack_pw.py textures <t>` after this). Only texels
    # a view sees, fading in from 1 cm to 4 cm above the base renders' cut; the original is kept once as _v7.png.
    cut = CAMS['cut_z'] - LIFT
    selb = (~HD) & near & (P.mean(1)[:, 2] > cut + 0.01) & ((PT == HAIR) | ((PT == 19) & (P.mean(1)[:, 2] > LM['model_z'][0])))
    # hair, and the jaw's sides above the chin outside the head set (the neck keeps its paint)
    keep = TEX / f'pw_{T}_basecolor_v7.png'
    bsrc = keep if keep.exists() else TEX / f'pw_{T}_basecolor.png'   # always painted over the v7 paint
    bimg = np.asarray(Image.open(bsrc).convert('RGB')).astype(np.float32) / 255
    BS = bimg.shape[0]
    (bpos, bnrm), bcov = raster(BU[selb], [P[selb], N[selb]], BS)
    bnrm /= np.maximum(np.linalg.norm(bnrm, axis=2, keepdims=True), 1e-6)
    bidx = np.nonzero(bcov); BX, BN = bpos[bidx], bnrm[bidx]
    bacc = np.zeros((len(BX), 3)); bw = np.zeros(len(BX))
    for v, (d, r) in VIEWS.items():
        d = np.array(d, float); img = imgs[v]
        cols, rows = to_img(BX, v)
        ci = np.clip(np.rint(cols).astype(int), 0, img.shape[1] - 1); ri = np.clip(np.rint(rows).astype(int), 0, img.shape[0] - 1)
        w = np.clip(BN @ d, 0, None) ** 3 * zbuffer(v)(BX) * (img[ri, ci, 3] > 0.9)
        bacc += sample(img[..., :3], cols - 0.5, rows - 0.5) * w[:, None]; bw += w
    bproj = bacc / np.maximum(bw, 1e-6)[:, None]
    hf = np.clip((BX[:, 2] - cut - 0.01) / 0.03, 0, 1)
    bac = np.clip(bw / 0.01, 0, 1)
    # hair texels no view sees (strips turned edge-on beside the cheeks): the seen hair carried over in texture space
    Ab = np.zeros((BS, BS, 3), np.float32); Wb_ = np.zeros((BS, BS), np.float32)
    Ab[bidx] = bproj * bac[:, None]; Wb_[bidx] = bac
    Ab = np.dstack([ndimage.gaussian_filter(Ab[..., k], 10) for k in range(3)]); Wb_ = ndimage.gaussian_filter(Wb_, 10)
    bfill = Ab[bidx] / np.maximum(Wb_[bidx], 1e-6)[:, None]; bfw = np.clip(Wb_[bidx] / 0.05, 0, 1)
    bproj = bproj * bac[:, None] + bfill * (1 - bac[:, None])
    ba = (np.maximum(bac, bfw) * hf)[:, None]
    newb = bimg.copy(); newb[bidx] = bproj * ba + bimg[bidx] * (1 - ba)
    keep = TEX / f'pw_{T}_basecolor_v7.png'
    if OUT == TEX and not keep.exists():
        Image.fromarray((bimg * 255 + 0.5).astype(np.uint8)).save(keep)
    Image.fromarray((np.clip(newb, 0, 1) * 255 + 0.5).astype(np.uint8)).save(OUT / f'pw_{T}_basecolor.png')
    print('V8HAIR', T, 'body hair texels', len(BX), 'painted', int((ba[:, 0] > 0.5).sum()), '->', OUT / f'pw_{T}_basecolor.png')
