"""New parts of the Fallen Angel (numpy, glTF coordinates: Y up, +Z front, +X the figure's left), from the base LOD0
(probe_regions.py npz) and the robe outline measured on the masters (measure_robe.py json):

Robe: a closed tube from inside the belt (Y_TOP) to the hem (Y_HEM). The top rows follow the torso's own cross-section
(polar radius per angle around the waist centre: just inside the belt, then just outside the cut edge of the kilt);
below, a superellipse whose half-width is the larger of the master's front outline and the legs + MARGIN, whose front
and back are the larger of a hang line (belly to above the toes, small of the back to behind the heels) and the legs +
MARGIN; the two blend over the hips. Weights: pelvis at the top, the legs below (split left/right by x, thigh then calf
at CALF_SHARE).

Hair: a curtain around the back of the head (columns from -TH to +TH degrees, 0 = straight back), from the upper back
of the skull (embedded 4 mm) down to the shoulder blades at the back and the shoulders at the sides; each column keeps
HAIR_GAP over the body (head, neck, trapezius, back; arms and wings ignored) and falls without tucking in faster than
TUCK per metre. Weights head -> neck -> Spine2 by height.

Deleted from the base (rule shared with fa_geom.py): faces with every vertex at y in (DEL_LO, DEL_HI) and |x| <
DEL_X, not on an arm, hand or wing (the kilt, its tabs, thighs, knees and greaves).
Usage: build_parts.py <regions npz> <robe master json> <out npz> <preview png> [key=value]"""
import sys
import json
import numpy as np

reg, mjson, out, preview = sys.argv[1:5]
opt = dict(a.split('=', 1) for a in sys.argv[5:])
f = lambda k, v: float(opt.get(k, v))
Y_TOP, Y_HEM = f('y_top', 1.00), f('y_hem', 0.155)
DEL_LO, DEL_HI, DEL_X = f('del_lo', 0.22), f('del_hi', 0.965), f('del_x', 0.42)
MARGIN = f('margin', 0.035)
FIG_H = f('fig_h', 1.745)
NA = int(opt.get('na', 36))
EXP = f('exp', 2.4)
CALF_SHARE = f('calf_share', 0.85)
HEM_FRONT, HEM_BACK = f('hem_front', 0.16), f('hem_back', -0.25)
TH = f('th', 105.0)
HAIR_GAP, TUCK = f('hair_gap', 0.016), f('tuck', 0.25)
NH_COL, NH_ROW = int(opt.get('nh_col', 21)), int(opt.get('nh_row', 24))

d = np.load(reg)
P, idx, names, dom = d['P'], d['idx'], [str(n) for n in d['names']], d['dom']
dname = np.array([names[k] for k in dom])
armish = np.array([any(s in n for s in ('Arm', 'Hand', 'Finger', 'Wing', 'Forearm', 'Shield', 'Sword')) for n in dname])
legish = np.array([any(s in n for s in ('Thigh', 'Calf', 'Foot', 'Toe')) for n in dname])

# deletion rule (must match fa_geom.py)
fy = P[idx][:, :, 1]
fx = P[idx][:, :, 0]
del_face = ((fy > DEL_LO) & (fy < DEL_HI)).all(1) & (np.abs(fx) < DEL_X).all(1) & ~armish[idx].any(1)
keep_v = np.zeros(len(P), bool)
keep_v[idx[~del_face].ravel()] = True
print('delete faces', int(del_face.sum()), 'of', len(idx))


def smooth(a, n=2):
    a = a.copy()
    for _ in range(n):
        a[1:-1] = 0.25 * a[:-2] + 0.5 * a[1:-1] + 0.25 * a[2:]
    return a


def smooth_circ(a, n=2):
    for _ in range(n):
        a = 0.25 * np.roll(a, 1) + 0.5 * a + 0.25 * np.roll(a, -1)
    return a


# ---------------------------------------------------------------- robe
torso = keep_v & ~armish & (np.abs(P[:, 0]) < 0.25)
wsel = torso & (np.abs(P[:, 1] - 0.97) < 0.02)
wc = np.array([0.5 * (P[wsel, 0].min() + P[wsel, 0].max()), 0.5 * (P[wsel, 2].min() + P[wsel, 2].max())])
phi = np.linspace(0, 2 * np.pi, NA, endpoint=False)  # 0 = +x (left), pi/2 = +z (front)


def torso_radius(y, half=0.015):
    s = torso & (np.abs(P[:, 1] - y) < half)
    q = P[s][:, [0, 2]] - wc
    ang = np.arctan2(q[:, 1], q[:, 0]) % (2 * np.pi)
    rad = np.hypot(q[:, 0], q[:, 1])
    r = np.full(NA, np.nan)
    for k, a in enumerate(phi):
        dd = np.abs((ang - a + np.pi) % (2 * np.pi) - np.pi)
        m = dd < np.pi / NA * 1.6
        if m.any():
            r[k] = rad[m].max()
    ok = ~np.isnan(r)
    r = np.interp(np.arange(NA), np.arange(NA)[ok], r[ok], period=NA)
    return smooth_circ(r, 2)


# master front outline (H units from the head top) -> metres
M = json.load(open(mjson))
rows = [r for r in M['01_front.png']['rows'] if r and 0.42 < r[0] < 0.93]
my = np.array([(1 - r[0]) * FIG_H for r in rows])
mhw = np.array([max(-r[1], r[2]) * FIG_H for r in rows])
order = np.argsort(my)
my, mhw = my[order], mhw[order]

ys = [Y_TOP, 0.97, 0.945] + list(np.arange(0.90, Y_HEM + 0.01, -0.05))
if ys[-1] > Y_HEM + 0.005:
    ys.append(Y_HEM)
ys = np.array(ys)
colv = d['col'][:, :3]
cmx, cmn = colv.max(1), colv.min(1)
csat = (cmx - cmn) / np.maximum(cmx, 1e-6)
kiltcol = ((colv[:, 1] > colv[:, 0]) & (colv[:, 1] > colv[:, 2]) & (csat > 0.2)) | ((cmx < 0.35) & (colv[:, 0] >= colv[:, 2]) & (csat > 0.25))
skincol = (colv[:, 0] > colv[:, 1]) & (colv[:, 1] > colv[:, 2]) & (csat > 0.25) & (csat <= 0.6) & (cmx > 0.35)
# thighs: skin only (the kilt's trims and rings are thigh-weighted); calves and ankles: skin and greaves
IB = None
jrest = {}
for side in 'LR':
    pass
# limb axes from the joint rest positions (probe of the inverse bind matrices, see probe_base.py)
from glb import Glb as _G  # noqa: E402
_g = _G(opt.get('base_glb', reg.replace('measure/base_regions.npz', 'base/mm7_m150.glb')))
_sk = _g.doc['skins'][0]
_ib = _g.accessor(_sk['inverseBindMatrices']).reshape(-1, 4, 4)
for _k, _j in enumerate(_sk['joints']):
    jrest[_g.doc['nodes'][_j]['name']] = np.linalg.inv(_ib[_k].T)[:3, 3]


def seg_dist(X, a, b):
    ab = b - a
    t_ = np.clip(((X - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(X - (a + t_[:, None] * ab), axis=1)


LIMB_R = f('limb_r', 0.105)
dist = np.full(len(P), 9.0)
for s_ in 'LR':
    th_, ca_, fo_ = jrest[f'B_{s_}_Thigh'], jrest[f'B_{s_}_Calf'], jrest[f'B_{s_}_Foot']
    dist = np.minimum(dist, np.minimum(seg_dist(P, th_, ca_), seg_dist(P, ca_, fo_)))
legs = legish & (dist < LIMB_R) & (np.abs(P[:, 0]) < 0.42)
Wb, Fb, Bb = [], [], []
for y in ys:
    s = legs & (np.abs(P[:, 1] - y) < 0.03) & (P[:, 1] < 0.95)
    if s.sum() < 3:
        Wb.append(0.0); Fb.append(-9.0); Bb.append(9.0)
        continue
    Wb.append(np.abs(P[s, 0]).max() + MARGIN)
    Fb.append(P[s, 2].max() + MARGIN)
    Bb.append(P[s, 2].min() - MARGIN)
Wb, Fb, Bb = map(np.array, (Wb, Fb, Bb))
print('legs W', np.round(Wb, 3).tolist())
print('legs F', np.round(Fb, 3).tolist())
print('legs B', np.round(Bb, 3).tolist())
r945 = torso_radius(0.945)
ring945 = wc + (r945 + 0.004)[:, None] * np.stack([np.cos(phi), np.sin(phi)], 1)
F0, B0 = ring945[:, 1].max(), ring945[:, 1].min()
W0 = np.abs(ring945[:, 0]).max()
u = np.clip((0.945 - ys) / (0.945 - Y_HEM), 0, 1)
W = np.maximum(np.maximum(Wb, np.interp(ys, my, mhw)), W0)
F = np.maximum(Fb, F0 + (HEM_FRONT - F0) * u)
B = np.minimum(Bb, B0 + (HEM_BACK - B0) * u ** 0.7)
# cloth drapes: below its widest point the outline comes back in by at most DRAPE per metre of fall
DRAPE = f('drape', 0.12)
for i in range(1, len(ys)):
    dy = ys[i - 1] - ys[i]
    if ys[i] < 0.9:
        W[i] = max(W[i], W[i - 1])
        F[i] = max(F[i], F[i - 1] - DRAPE * dy)
        B[i] = min(B[i], B[i - 1] + DRAPE * dy)
W, F, B = smooth(W), smooth(F), smooth(B)
ring_pts = []
cs, sn = np.cos(phi), np.sin(phi)
se = lambda c: np.sign(c) * np.abs(c) ** (2 / EXP)
for i, y in enumerate(ys):
    if y >= 0.944:
        dl = {Y_TOP: -0.012, 0.97: -0.005, 0.945: 0.004}[min((Y_TOP, 0.97, 0.945), key=lambda v: abs(v - y))]
        rr = torso_radius(y) + dl
        xz = wc + rr[:, None] * np.stack([cs, sn], 1)
    else:
        cz = 0.5 * (F[i] + B[i])
        D = 0.5 * (F[i] - B[i])
        el = np.stack([W[i] * se(cs), cz + D * se(sn)], 1)
        bl = np.clip((0.945 - y) / (0.945 - 0.78), 0, 1)
        bl = bl * bl * (3 - 2 * bl)
        xz = (1 - bl) * ring945 + bl * el
    ring_pts.append(np.column_stack([xz[:, 0], np.full(NA, y), xz[:, 1]]))
RV = np.concatenate(ring_pts)
RF = []
for i in range(len(ys) - 1):
    for k in range(NA):
        a, b = i * NA + k, i * NA + (k + 1) % NA
        c, e = (i + 1) * NA + (k + 1) % NA, (i + 1) * NA + k
        RF.append([a, e, c, b])  # outward normals (checked below)
RF = np.array(RF)
# robe weights
t = np.clip((Y_TOP - RV[:, 1]) / (Y_TOP - Y_HEM), 0, 1)
leg_share = np.clip((t - 0.06) / 0.40, 0, 1)
leg_share = leg_share * leg_share * (3 - 2 * leg_share)
xn = RV[:, 0] / np.maximum(np.abs(RV[:, 0]).max(), 1e-6)
sL = np.clip(0.5 + 0.5 * xn / 0.6, 0, 1)
sL = sL * sL * (3 - 2 * sL)
knee_y = 0.52
c = np.clip((knee_y + 0.08 - RV[:, 1]) / 0.30, 0, 1)
c = c * c * (3 - 2 * c) * CALF_SHARE
RW = {'B_Pelvis': 1 - leg_share,
      'B_L_Thigh': leg_share * sL * (1 - c), 'B_L_Calf': leg_share * sL * c,
      'B_R_Thigh': leg_share * (1 - sL) * (1 - c), 'B_R_Calf': leg_share * (1 - sL) * c}

# ---------------------------------------------------------------- hair
headv = (dname == 'B_Head') & (P[:, 1] > 1.55)
hc = P[headv].mean(0)
hx, hz = hc[0], hc[2]
wingj = np.array(['Wing' in n for n in names])
wingw = (d['W'] * wingj[d['J']]).sum(1)
hairbody = keep_v & ~armish & (P[:, 1] > 1.15) & (wingw < 0.15)
q = P[hairbody]
qa = np.degrees(np.arctan2(q[:, 0] - hx, -(q[:, 2] - hz)))  # 0 = back, + = left (+x)
qr = np.hypot(q[:, 0] - hx, q[:, 2] - hz)
# head equator: the height of the widest back-of-head radius
eq_sel = (np.abs(qa) < 30) & (q[:, 1] > 1.5) & (dname[hairbody] == 'B_Head')
yy = np.arange(1.45, 1.70, 0.01)
rb = [qr[eq_sel & (np.abs(q[:, 1] - y) < 0.006)].max() if (eq_sel & (np.abs(q[:, 1] - y) < 0.006)).any() else 0 for y in yy]
print('back-of-head radius by height', [(round(float(y), 2), round(float(r), 3)) for y, r in zip(yy[::3], rb[::3])])
Y_EQ = f('y_eq', 1.56)
X_BOT = f('x_bot', 0.12)
NU = int(opt.get('nu', 10))
thetas = np.linspace(-TH, TH, NH_COL)
HV = np.zeros((NH_ROW, NH_COL, 3))
NL = NH_ROW - NU
for j, th in enumerate(thetas):
    a = abs(th) / TH
    tr = np.radians(th)
    y_top = 1.67 - 0.05 * a ** 1.5
    y_end = 1.24 + 0.06 * a ** 2
    # upper rows: polar around the head axis, over the skull (first row embedded)
    for i, y in enumerate(np.linspace(y_top, Y_EQ, NU)):
        m = (np.abs(qa - th) < 9) & (np.abs(q[:, 1] - y) < 0.014)
        rbody = qr[m].max() if m.any() else 0.08
        rho = rbody + (HAIR_GAP * 0.75 if i else -0.004)
        HV[i, j] = [hx + rho * np.sin(tr), y, hz - rho * np.cos(tr)]
    # lower rows: x narrows toward the back (X_BOT at the bottom), z keeps HAIR_GAP behind the back surface and
    # moves forward no faster than TUCK per metre of fall
    x0, z_prev, y_prev = HV[NU - 1, j, 0], HV[NU - 1, j, 2], Y_EQ
    for k, y in enumerate(np.linspace(Y_EQ, y_end, NL + 1)[1:]):
        w = np.clip((Y_EQ - y) / 0.16, 0, 1)
        w = w * w * (3 - 2 * w)
        x = (1 - w) * x0 + w * X_BOT * (th / TH)
        m = (np.abs(q[:, 0] - x) < 0.03) & (np.abs(q[:, 1] - y) < 0.014) & (q[:, 2] < hz)
        zb = q[m, 2].min() - HAIR_GAP if m.any() else z_prev
        z = min(zb, z_prev + TUCK * (y_prev - y))
        HV[NU + k, j] = [x, y, z]
        z_prev, y_prev = z, y
# the lower rows: z smoothed across columns (the back's muscle relief made the hem wavy), never closer to the back
zlim = HV[NU:, :, 2].copy()
for _ in range(6):
    HV[NU:, 1:-1, 2] = 0.25 * HV[NU:, :-2, 2] + 0.5 * HV[NU:, 1:-1, 2] + 0.25 * HV[NU:, 2:, 2]
    HV[NU:, :, 2] = np.minimum(HV[NU:, :, 2], zlim)
# smooth radii across columns and rows (keep heights)
for _ in range(2):
    HV[:, 1:-1, [0, 2]] = 0.25 * HV[:, :-2, [0, 2]] + 0.5 * HV[:, 1:-1, [0, 2]] + 0.25 * HV[:, 2:, [0, 2]]
    HV[1:-1, :, [0, 2]] = 0.25 * HV[:-2, :, [0, 2]] + 0.5 * HV[1:-1, :, [0, 2]] + 0.25 * HV[2:, :, [0, 2]]
HVf = HV.reshape(-1, 3)
HF = []
for i in range(NH_ROW - 1):
    for j in range(NH_COL - 1):
        a, b = i * NH_COL + j, i * NH_COL + j + 1
        c2, e = (i + 1) * NH_COL + j + 1, (i + 1) * NH_COL + j
        HF.append([a, b, c2, e])
HF = np.array(HF)
sm = lambda lo, hi, x: np.clip((x - lo) / (hi - lo), 0, 1) ** 2 * (3 - 2 * np.clip((x - lo) / (hi - lo), 0, 1))
hy = HVf[:, 1]
wh = sm(1.38, 1.53, hy)
ws = 1 - sm(1.26, 1.42, hy)
wn = np.clip(1 - wh - ws, 0, 1)
tot = wh + ws + wn
HW = {'B_Head': wh / tot, 'B_Neck': wn / tot, 'B_Spine2': ws / tot}


def orient(V, Fc, centre_fn):
    """Flip the quads whose normal points toward the inside (centre_fn gives the inside point per face)."""
    v = V[Fc]
    n = np.cross(v[:, 1] - v[:, 0], v[:, 3] - v[:, 0])
    cen = v.mean(1)
    inside = centre_fn(cen)
    inward = (n * (cen - inside)).sum(1) < 0
    if inward.mean() > 0.5:  # one orientation for the whole sheet
        Fc[:] = Fc[:, ::-1]
    return int(inward.sum())


fr = orient(RV, RF, lambda c: np.column_stack([np.zeros(len(c)), c[:, 1], np.full(len(c), 0.5 * (F.mean() + B.mean()))]))
fh = orient(HVf, HF, lambda c: np.column_stack([np.full(len(c), hx), np.minimum(c[:, 1], Y_EQ), np.full(len(c), hz)]))
print('robe', len(RV), 'verts', len(RF), 'quads (flipped', fr, ') rows', np.round(ys, 3).tolist())
print('robe W', np.round(W, 3).tolist())
print('robe F', np.round(F, 3).tolist())
print('robe B', np.round(B, 3).tolist())
print('hair', len(HVf), 'verts', len(HF), 'quads (flipped', fh, ') head centre', np.round(hc, 3).tolist(), 'Y_EQ', Y_EQ)
np.savez(out, RV=RV, RF=RF, HV=HVf, HF=HF, robe_w=json.dumps({k: v.tolist() for k, v in RW.items()}),
         hair_w=json.dumps({k: v.tolist() for k, v in HW.items()}), del_face=del_face,
         params=json.dumps(dict(del_lo=DEL_LO, del_hi=DEL_HI, del_x=DEL_X, y_top=Y_TOP, y_hem=Y_HEM)))


# preview (PIL): front, side and top views; kept base vertices dark, deleted light, robe blue, hair red
from PIL import Image, ImageDraw
S = 600
img = Image.new('RGB', (3 * S, int(S * 1.1)), 'white')
dr = ImageDraw.Draw(img)


def to_px(panel, a, y, top=False):
    if top:
        return panel * S + S / 2 + a * S / 0.8, S * 0.55 - y * S / 0.8
    return panel * S + S / 2 + a * S / 1.3, S * 1.05 - y * S / 1.9 * 1.0


for panel, i0 in ((0, 0), (1, 2)):
    for kv, colr in ((keep_v, (90, 90, 90)), (~keep_v, (210, 210, 210))):
        for p in P[kv][::2]:
            x, y = to_px(panel, p[i0], p[1])
            dr.point((x, y), fill=colr)
    for k in range(0, NA, 2):
        dr.line([to_px(panel, p[i0], p[1]) for p in RV[k::NA]], fill=(0, 0, 255))
    for i in range(len(ys)):
        ring = RV[i * NA:(i + 1) * NA]
        dr.line([to_px(panel, p[i0], p[1]) for p in np.vstack([ring, ring[:1]])], fill=(80, 80, 255))
    for j in range(NH_COL):
        dr.line([to_px(panel, p[i0], p[1]) for p in HV[:, j]], fill=(255, 0, 0))
s = keep_v & (P[:, 1] > 1.2)
for p in P[s]:
    dr.point(to_px(2, p[0], p[2], True), fill=(90, 90, 90))
for i in range(0, NH_ROW, 3):
    dr.line([to_px(2, p[0], p[2], True) for p in HV[i]], fill=(255, 0, 0))
dr.text((10, 5), 'front (x)', fill='black'); dr.text((S + 10, 5), 'side (z, front right)', fill='black')
dr.text((2 * S + 10, 5), 'top view above y 1.2 (front down)', fill='black')
img.save(preview)
