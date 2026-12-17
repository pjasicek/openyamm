"""Corrupted Elf hood shells (coordinator 2026-12-11: B red hood with a short capelet, C dark green hood over the
cloak; Blender-free, 0 credits). Builds a cloth shell round the bind-pose head and shoulders of the cut body
(cut_helmet.py output) as a parametric ring loft, at several resolutions (LOD0..3), with an inner lining and a rim,
UVs and skin weights, into an npz that attach_parts.py adds to the GLB.

Geometry (glTF: y up, the elf faces +z, +x is his left):
- Body envelope: LOD0 vertices except the quiver and arrows (loose parts under 400 vertices mostly on B_Spine2) and
  the bow (parts on the Bow/StringNock joints). Cylindrical coordinates about an axis that runs through the head's
  centre above HEAD_Y0 and the torso's centre below TORSO_Y1 (blended between). r_env(theta, y) = the largest radius
  per 5 degree x 1 cm bin, gaps filled round the ring.
- Head part (y >= the head's widest ring per column): the hood follows r_env + offset (a dome). Below it the cloth
  drapes: per column the concave hull of the profile r(y), then a running maximum downward (it never tucks in under a
  support: a curtain falling from the chin, the back of the head and the shoulders).
- Offsets: --offset (sides, face rim), plus --loose at the back and top (a hood is loose there).
- Face opening: an ellipse in (theta, y) round the front: |theta| < a(y) = a_max sqrt(1 - ((y - yc)/h)^2), from
  --chin to --brow. Each ring's columns span [a, 2 pi - a]: the opening's edge is the first and last column (a clean
  edge, no staircase); where a = 0 the two columns meet at the front (the hood's centre seam).
- Rings: constant height from the crown down to --ring-split, then per column down to the hem: hem(theta) blends
  --hem-front, --hem-side and --hem-back.
- Lining: the outer surface moved --lining m inward along its normals, same weights, reversed winding; a rim joins
  them along the open edges (the face opening and the hem).
- UVs: outer surface u = column, v = arc length down the column, in [0, 0.74] x [0, 1]; lining in [0.76, 1] x [0, 1];
  the rim takes the outer edge's UVs.
- Skin: inverse-distance blend of the K nearest envelope vertices' weights, restricted to the head/neck/spine/clavicle
  joints (upper arms at most --arm-max), then smoothed over the grid; rings above the chin take Head/Neck only.

Usage: hood_shell.py <cut glb> <out npz> [--name hood_b] [--hem-front 1.24 --hem-side 1.22 --hem-back 1.10]
       [--offset 0.012] [--loose 0.012] [--lining 0.003] [--chin 1.345] [--brow 1.535] [--a-max 72] [--obj out.obj]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('out')
ap.add_argument('--name', default='hood')
ap.add_argument('--hem-front', type=float, default=1.24)
ap.add_argument('--hem-side', type=float, default=1.22)
ap.add_argument('--hem-back', type=float, default=1.10)
ap.add_argument('--ring-split', type=float, default=1.33)
ap.add_argument('--offset', type=float, default=0.012)
ap.add_argument('--loose', type=float, default=0.012)
ap.add_argument('--lining', type=float, default=0.003)
ap.add_argument('--chin', type=float, default=1.345)
ap.add_argument('--brow', type=float, default=1.535)
ap.add_argument('--a-max', type=float, default=72.0)
ap.add_argument('--peak', type=float, default=0.015, help='m: the crown apex moved back (a slight hood point)')
ap.add_argument('--arm-max', type=float, default=0.3)
ap.add_argument('--head-band', type=float, default=0.0,
                help='hood, m (0 = the old rule): each vertex blends the head (envelope vertices with B_Head >= 0.5, '
                     'Head/Neck weights) and the body round the neck and shoulders (the rest, the allowed joints) '
                     'by which is nearer, over this band of distance difference, instead of the head alone for '
                     'every ring above the chin (the side drape lay on the shoulders and trapezius, which reach '
                     '1.36-1.41 m, and left them bare when the head bowed in Hit)')
ap.add_argument('--twist-max', type=float, default=0.0,
                help='hood: the upper-arm twist joints allowed up to this weight (0: not at all, as before)')
ap.add_argument('--shoulder-zone', default='',
                help='with --head-band, x0,x1,y0,y1 (m): after smoothing, vertices with |x| past x0..x1 and y '
                     'below y0..y1 (smoothsteps) take the body weights alone (the shoulders under the drape)')
ap.add_argument('--smooth', type=float, default=12, help='weight smoothing passes over the grid')
ap.add_argument('--head-bias', type=float, default=0.0,
                help='with --head-band, m: the head counts as this much farther (the body wins near the shoulders)')
ap.add_argument('--head-min-y', type=float, default=0.0,
                help='with --head-band, m: the head group only from envelope vertices above this height (the dome)')
ap.add_argument('--lods', default='36x22,24x15,16x10,12x7', help='columns x rings per LOD')
ap.add_argument('--obj', default=None)
ap.add_argument('--mode', default='hood', choices=('hood', 'cloak'),
                help='cloak: an open sheet from --cloak-top round the back to the hem, its front edges at '
                     '--front-top deg off the front at the top and --front-mid deg below the shoulders, flaring by '
                     '--flare m at the hem; the arms below the shoulder caps are left out of its envelope (it hangs '
                     'behind them), its weights are spine, clavicles, pelvis and thighs (at most --thigh-max)')
ap.add_argument('--cloak-top', type=float, default=1.335)
ap.add_argument('--front-top', type=float, default=55.0)
ap.add_argument('--front-mid', type=float, default=105.0)
ap.add_argument('--flare', type=float, default=0.10)
ap.add_argument('--thigh-max', type=float, default=0.35)
ap.add_argument('--shoulder-y', type=float, default=1.29,
                help='hood: the drape bridges the neck from the widest head ring down to this height; below it the '
                     'capelet lies on the body (envelope + offset), it does not hang off the shoulder tips')
ap.add_argument('--cape-extra', type=float, default=0.0, help='m: extra offset below the neck (a capelet over a cloak)')
ap.add_argument('--folds', type=int, default=0, help='cloak: number of vertical folds round the back')
ap.add_argument('--fold-amp', type=float, default=0.02, help='m: fold depth at the hem (none at the top)')
args = ap.parse_args()
CLOAK = args.mode == 'cloak'

HEAD_Y0, TORSO_Y1 = 1.40, 1.30
g = Glb(Path(args.glb))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
pr = m.primitives[0]
P, T, J, Wt = pr['positions'].astype(float), pr['triangles'], pr['joints'], pr['weights']
jn = [names[j] for j in m.joints]

# envelope vertices: drop the quiver/arrows and the bow
key = np.round(P / 1e-5).astype(np.int64)
_, weld = np.unique(key, axis=0, return_inverse=True)
weld = weld.reshape(-1)
nw = weld.max() + 1
ea = np.r_[weld[T[:, 0]], weld[T[:, 1]], weld[T[:, 2]]]
eb = np.r_[weld[T[:, 1]], weld[T[:, 2]], weld[T[:, 0]]]
_, lab = connected_components(coo_matrix((np.ones(len(ea)), (ea, eb)), shape=(nw, nw)), directed=False)
lab = lab[weld]


def wsum(joint_names):
    idx = [i for i, n in enumerate(jn) if n in joint_names]
    return np.where(np.isin(J, idx), Wt, 0).sum(1)


w_sp, w_bow = wsum({'B_Spine2'}), wsum({'Bow', 'StringNock'})
keep = np.ones(len(P), bool)
for c in np.unique(lab):
    v = lab == c
    if (v.sum() < 400 and w_sp[v].mean() > 0.5) or w_bow[v].mean() > 0.5:
        keep[v] = False
if CLOAK:   # the cloak hangs behind the arms: arms below the shoulder caps are not in its envelope
    w_arm = wsum({n for n in jn if any(k in n for k in ('UpperArm', 'Forearm', 'Hand', 'Finger'))})
    keep &= ~((w_arm > 0.5) & (P[:, 1] < 1.22))
E = P[keep]
EJ, EW = J[keep], Wt[keep]
print('envelope vertices', len(E), 'of', len(P))

# axis centre per height
hd = E[(E[:, 1] > 1.40) & (E[:, 1] < 1.50) & (np.abs(E[:, 0]) < 0.13)]
to = E[(E[:, 1] > 1.18) & (E[:, 1] < 1.28) & (np.abs(E[:, 0]) < 0.14)]
CH = np.array([(hd[:, 0].min() + hd[:, 0].max()) / 2, (hd[:, 2].min() + hd[:, 2].max()) / 2])
CT = np.array([(to[:, 0].min() + to[:, 0].max()) / 2, (to[:, 2].min() + to[:, 2].max()) / 2])
print('head centre', CH.round(3), 'torso centre', CT.round(3))


def centre(y):
    s = np.clip((np.asarray(y) - TORSO_Y1) / (HEAD_Y0 - TORSO_Y1), 0, 1)[..., None]
    return CT * (1 - s) + CH * s


def cyl(p):
    c = centre(p[:, 1])
    dx, dz = p[:, 0] - c[:, 0], p[:, 2] - c[:, 1]
    return np.arctan2(dx, dz) % (2 * np.pi), np.hypot(dx, dz)   # theta 0 = front (+z), pi/2 = his left (+x)


# envelope grid
NB, DY = 72, 0.01
Y0 = min(args.hem_back, args.hem_side, args.hem_front) - 0.04
Y1 = float(E[:, 1].max()) + 0.01
ys = np.arange(Y0, Y1 + DY, DY)
sel = (E[:, 1] >= Y0) & (E[:, 1] <= Y1)
th, rr = cyl(E[sel])
bi = np.minimum((th / (2 * np.pi) * NB).astype(int), NB - 1)
yi = np.clip(((E[sel, 1] - Y0) / DY).astype(int), 0, len(ys) - 1)
R = np.full((len(ys), NB), np.nan)
np.fmax.at(R, (yi, bi), rr)
# a vertex covers its neighbours a little (bins are fine): max over +-1 bin in theta
R = np.fmax(R, np.fmax(np.roll(R, 1, 1), np.roll(R, -1, 1)))
for i in range(len(ys)):
    row = R[i]
    ok = ~np.isnan(row)
    if ok.sum() == 0:
        continue
    xs = np.flatnonzero(ok)
    R[i] = np.interp(np.arange(NB), np.r_[xs - NB, xs, xs + NB], np.r_[row[xs], row[xs], row[xs]])
top_row = np.flatnonzero(~np.isnan(R).all(1)).max()
y_top = ys[top_row]
R = R[:top_row + 1]
ys = ys[:top_row + 1]
R[np.isnan(R)] = 0.0
# head dome above the widest head ring per column, drape below it
D = R.copy()
head_rows = ys >= 1.38
for b in range(NB):
    col = R[:, b]
    hr = np.flatnonzero(head_rows)
    k0 = hr[np.argmax(col[hr])]                   # widest head ring of this column
    pts = [(ys[k], col[k]) for k in range(0, k0 + 1)]
    # upper concave hull of (y, r) for y <= y(k0): r as a concave function of y
    hull = []
    for p in pts:
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2], hull[-1]
            if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) >= 0:
                hull.pop()
            else:
                break
        hull.append(p)
    hx, hy = np.array(hull).T
    D[:k0 + 1, b] = np.interp(ys[:k0 + 1], hx, hy)
    # running maximum downward (from the widest head ring to the hem)
    D[:k0 + 1, b] = np.maximum.accumulate(D[:k0 + 1, b][::-1])[::-1]
    if not CLOAK:
        # the hood bridges the neck only: from the widest head ring down to the shoulder line (hull of that span),
        # below it the capelet lies on the body
        ks = int(np.clip(round((args.shoulder_y - ys[0]) / DY), 0, k0))
        pts = [(ys[k], col[k]) for k in range(ks, k0 + 1)]
        hull = []
        for p in pts:
            while len(hull) >= 2:
                (x1, y1), (x2, y2) = hull[-2], hull[-1]
                if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) >= 0:
                    hull.pop()
                else:
                    break
            hull.append(p)
        hx, hy = np.array(hull).T
        D[ks:k0 + 1, b] = np.interp(ys[ks:k0 + 1], hx, hy)
        D[:ks, b] = col[:ks]
D = np.maximum(D, R)
D_BASE = D
if not CLOAK:   # smooth the capelet part a little (it lies on the body: no single-bin bumps), never below R
    from scipy.ndimage import gaussian_filter
    Ds = gaussian_filter(D, sigma=(1.2, 1.5), mode=('nearest', 'wrap'))
    D = np.maximum(Ds, R)
D_BASE = D


D_FOR = {}


def dilated(NS):
    """D widened by half a column spacing of a ring of NS columns (plus one bin) in theta and one row in y"""
    if NS not in D_FOR:
        from scipy.ndimage import maximum_filter
        rb = int(np.ceil(360.0 / NS / 2 / (360.0 / NB))) + 1
        D_FOR[NS] = maximum_filter(D, size=(3, 2 * rb + 1), mode=('nearest', 'wrap'))
    return D_FOR[NS]


def r_at(theta, y, NS=None):
    """drape radius at (theta, y) (bilinear on the grid, widened for a ring of NS columns)"""
    D = dilated(NS) if NS else D_BASE
    f = (np.asarray(theta) % (2 * np.pi)) / (2 * np.pi) * NB - 0.5
    b0 = np.floor(f).astype(int)
    fb = f - b0
    yy = np.clip((np.asarray(y) - ys[0]) / DY, 0, len(ys) - 1.0001)
    k0 = np.floor(yy).astype(int)
    fk = yy - k0
    v = lambda k, b: D[k, b % NB]  # noqa: E731
    return (v(k0, b0) * (1 - fb) * (1 - fk) + v(k0, b0 + 1) * fb * (1 - fk)
            + v(k0 + 1, b0) * (1 - fb) * fk + v(k0 + 1, b0 + 1) * fb * fk)


def offset(theta, y):
    back = np.clip(-np.cos(theta), 0, 1)
    up = np.clip((y - 1.38) / 0.12, 0, 1)
    cape = args.cape_extra * np.clip((args.ring_split + 0.02 - y) / 0.05, 0, 1)
    return args.offset + cape + args.loose * np.maximum(back, up * 0.6) * np.clip((y - 1.30) / 0.10, 0, 1)


A_MAX = np.radians(args.a_max)
YC, HH = (args.chin + args.brow) / 2, (args.brow - args.chin) / 2


def opening(y):
    q = 1 - ((np.asarray(y) - YC) / HH) ** 2
    return np.where(q > 0, A_MAX * np.sqrt(np.clip(q, 0, 1)), 0.0)


def hem(theta):
    c = np.cos(theta)
    return (args.hem_side + (args.hem_front - args.hem_side) * np.clip(c, 0, 1) ** 2
            + (args.hem_back - args.hem_side) * np.clip(-c, 0, 1) ** 2)


# skin source: envelope vertices restricted to the hood (cloak) joints
if CLOAK:
    ALLOWED = {'B_Neck': 1.0, 'B_Spine2': 1.0, 'B_Spine1': 1.0, 'B_Spine': 1.0, 'B_Pelvis': 1.0,
               'B_L_Clavicle': 1.0, 'B_R_Clavicle': 1.0, 'B_L_Thigh': args.thigh_max, 'B_R_Thigh': args.thigh_max}
else:
    ALLOWED = {'B_Head': 1.0, 'B_Neck': 1.0, 'B_Spine2': 1.0, 'B_Spine1': 1.0, 'B_L_Clavicle': 1.0,
               'B_R_Clavicle': 1.0, 'B_L_UpperArm': args.arm_max, 'B_R_UpperArm': args.arm_max,
               'B_L_UpperArmTwist': args.twist_max, 'B_R_UpperArmTwist': args.twist_max}
NJ = len(jn)
EWf = np.zeros((len(E), NJ))
np.add.at(EWf, (np.repeat(np.arange(len(E)), 4), EJ.reshape(-1)), EW.reshape(-1))
amask = np.array([ALLOWED.get(n, 0.0) for n in jn])
headmask = np.array([1.0 if n in ('B_Head', 'B_Neck') else 0.0 for n in jn])
tree = cKDTree(E)


def build_cloak(NS, NY):
    """outer grid (NY+1 rings x NS+1 columns): ring 0 at --cloak-top, the last at the hem; columns span the back
    between the front edges"""
    grid = np.zeros((NY + 1, NS + 1, 3))
    ft, fm = np.radians(args.front_top), np.radians(args.front_mid)
    for k in range(NY + 1):
        s = k / NY
        a = ft + (fm - ft) * np.clip(s / 0.25, 0, 1) ** 0.7
        thetas = a + (2 * np.pi - 2 * a) * np.arange(NS + 1) / NS
        yk = args.cloak_top + (hem(thetas) - args.cloak_top) * s ** 1.15
        back = 0.5 + 0.5 * np.clip(-np.cos(thetas), 0, 1)
        u = np.arange(NS + 1) / NS
        folds = args.fold_amp * s ** 1.2 * 0.5 * (1 - np.cos(2 * np.pi * args.folds * u)) if args.folds else 0.0
        r = r_at(thetas, yk, NS) + args.offset * (0.6 + 0.4 * np.clip(s / 0.1, 0, 1)) + args.flare * s ** 1.5 * back \
            + folds
        c = centre(yk)
        grid[k, :, 0] = c[:, 0] + r * np.sin(thetas)
        grid[k, :, 2] = c[:, 1] + r * np.cos(thetas)
        grid[k, :, 1] = yk
    return grid, 0


def build(NS, NY):
    """outer grid (NY+1 rings x NS+1 columns): positions; ring 0 is the apex"""
    if CLOAK:
        return build_cloak(NS, NY)
    n_up = max(3, int(round(NY * 0.62)))
    n_lo = NY - n_up
    y_apex = y_top + args.offset + args.loose * 0.6
    up_t = np.linspace(0, 1, n_up + 1)[1:]
    ring_y = args.ring_split + (y_apex - args.ring_split) * (1 - up_t) ** 0.9     # crown -> split
    grid = np.zeros((NY + 1, NS + 1, 3))
    gy = np.zeros((NY + 1, NS + 1))
    for k in range(NY + 1):
        if k == 0:
            yk = np.full(NS + 1, y_apex)
            a = 0.0
        elif k <= n_up:
            yk = np.full(NS + 1, ring_y[k - 1])
            a = float(opening(yk[0]))
        else:
            s = (k - n_up) / n_lo
            a = 0.0
        thetas = a + (2 * np.pi - 2 * a) * np.arange(NS + 1) / NS
        if k > n_up:
            yk = args.ring_split + (hem(thetas) - args.ring_split) * s
        r = r_at(thetas, yk, NS) + offset(thetas, yk)
        if k == 0:
            r = np.zeros_like(r)
        c = centre(yk)
        grid[k, :, 0] = c[:, 0] + r * np.sin(thetas)
        grid[k, :, 2] = c[:, 1] + r * np.cos(thetas) - (args.peak if k == 0 else 0.0)
        grid[k, :, 1] = yk
        gy[k] = yk
    # crown: rings above the head close smoothly (the dome's r falls to 0 at the apex: rings 1.. already follow
    # r_env which is ~0 near the top; blend the first rings toward the apex for a round crown)
    return grid, n_up


def normals_of(V, F):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    vn = np.zeros_like(V)
    for i in range(3):
        np.add.at(vn, F[:, i], fn)
    return vn / np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)


def idw(V, which_tree, rows, mask):
    d, idx = which_tree.query(V, k=8)
    w = 1.0 / np.maximum(d, 1e-4) ** 2
    W = (EWf[rows[idx]] * w[..., None]).sum(1) * mask
    return W / np.maximum(W.sum(1, keepdims=True), 1e-12), d[:, 0]


NEAR = not CLOAK and args.head_band > 0
if NEAR:
    head_rows = np.flatnonzero((EWf[:, jn.index('B_Head')] >= 0.5) & (E[:, 1] > args.head_min_y))
    body_rows = np.flatnonzero(EWf[:, jn.index('B_Head')] < 0.5)
    head_tree, body_tree = cKDTree(E[head_rows]), cKDTree(E[body_rows])


def skin(V, ring_y, grid_shape):
    if NEAR:
        Wh, dh = idw(V, head_tree, head_rows, headmask)
        Wb, db = idw(V, body_tree, body_rows, amask)
        h = np.clip(0.5 + (db - dh - args.head_bias) / (2 * args.head_band), 0, 1)
        h = h * h * (3 - 2 * h)
        W = h[:, None] * Wh + (1 - h[:, None]) * Wb
        print(f'skin: head share mean {h.mean():.2f}, head-only {(h > 0.99).mean():.2f}, body-only '
              f'{(h < 0.01).mean():.2f}')
    else:
        d, idx = tree.query(V, k=8)
        w = 1.0 / np.maximum(d, 1e-4) ** 2
        W = (EWf[idx] * w[..., None]).sum(1)
        W *= amask
    if not CLOAK and not NEAR:
        above = ring_y >= args.chin - 0.01
        W[above] *= headmask
    if not NEAR:
        bad = W.sum(1) < 1e-6
        W[bad] = EWf[idx[bad, 0]] * (amask if CLOAK else headmask)
    W /= np.maximum(W.sum(1, keepdims=True), 1e-12)
    # smooth over the grid (ring/column neighbours; columns wrap only where the ring is closed: ignore, small)
    nr, nc = grid_shape
    G = W.reshape(nr, nc, NJ)
    for _ in range(int(args.smooth)):
        S = G.copy()
        S[1:-1] = (G[:-2] + G[2:] + 2 * G[1:-1]) / 4
        S[:, 1:-1] = (S[:, :-2] + S[:, 2:] + 2 * S[:, 1:-1]) / 4
        G = S
    W = G.reshape(-1, NJ)
    if NEAR and args.shoulder_zone:
        x0, x1, y0, y1 = (float(v) for v in args.shoulder_zone.split(','))
        sx = np.clip((np.abs(V[:, 0]) - x0) / (x1 - x0), 0, 1)
        sy = np.clip((y1 - V[:, 1]) / (y1 - y0), 0, 1)
        z_ = sx * sx * (3 - 2 * sx) * sy * sy * (3 - 2 * sy)
        W = (1 - z_[:, None]) * W + z_[:, None] * Wb
        print(f'shoulder zone: {(z_ > 0.01).sum()} vertices, {(z_ > 0.99).sum()} body only')
    face = (ring_y >= args.chin + 0.02) & (not CLOAK) & (not NEAR)  # old rule: the face rim and dome, head alone
    W[face] *= headmask
    W /= np.maximum(W.sum(1, keepdims=True), 1e-12)
    top = np.argsort(-W, 1)[:, :4]
    tw = np.take_along_axis(W, top, 1)
    tw /= tw.sum(1, keepdims=True)
    return top.astype(np.uint16), tw.astype(np.float32)


out = {}
for li, spec in enumerate(args.lods.split(',')):
    NS, NY = (int(x) for x in spec.split('x'))
    grid, n_up = build(NS, NY)
    nr, nc = grid.shape[:2]
    V = grid.reshape(-1, 3)
    vid = np.arange(nr * nc).reshape(nr, nc)
    F = []
    for k in range(nr - 1):
        for j in range(nc - 1):
            a, b, c, d = vid[k, j], vid[k, j + 1], vid[k + 1, j], vid[k + 1, j + 1]
            if k == 0 and not CLOAK:
                F.append((a, c, d))           # apex fan (a == b in position)
            else:
                F += [(a, c, d), (a, d, b)]
    F = np.array(F)
    # orient outward: the face normal away from the axis
    fc = V[F].mean(1)
    cc = centre(fc[:, 1])
    radial = np.c_[fc[:, 0] - cc[:, 0], np.zeros(len(fc)), fc[:, 2] - cc[:, 1]]
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    flip = (fn * radial).sum(1) < 0
    if flip.mean() > 0.5:
        F = F[:, [0, 2, 1]]
    N = normals_of(V, F)
    # the closed rings' two end columns coincide (the front seam) and the apex vertices: one normal per position
    kq = np.round(V / 1e-6).astype(np.int64)
    _, wi = np.unique(kq, axis=0, return_inverse=True)
    wi = wi.reshape(-1)
    acc = np.zeros((wi.max() + 1, 3))
    np.add.at(acc, wi, N)
    N = acc[wi] / np.maximum(np.linalg.norm(acc[wi], axis=1, keepdims=True), 1e-12)
    # uvs: u by column, v by arc length down each column
    seg = np.linalg.norm(np.diff(grid, axis=0), axis=2)
    arc = np.r_[np.zeros((1, nc)), np.cumsum(seg, 0)]
    arc /= arc[-1:].max()
    U = np.repeat((np.arange(nc) / (nc - 1))[None], nr, 0)
    UVo = np.c_[0.01 + 0.72 * U.reshape(-1), 0.01 + 0.98 * arc.reshape(-1)]
    UVi = np.c_[0.77 + 0.22 * U.reshape(-1), 0.01 + 0.98 * arc.reshape(-1)]
    ring_y = grid[..., 1].reshape(-1)
    Jo, Wo = skin(V, ring_y, (nr, nc))
    # lining: the outer surface moved inward, reversed winding
    Vi = V - N * args.lining
    Fi = F[:, [0, 2, 1]]
    # rim along the open edges (column 0 and column nc-1 from ring 1, and the hem ring): its own vertices, an outer
    # and an inner copy of each edge vertex, both with the outer edge's UV (no stretch across the charts); both
    # windings so it never shows a hole from either side
    k_first = 0 if CLOAK else 1
    edges = [(vid[k, 0], vid[k + 1, 0]) for k in range(k_first, nr - 1)]
    edges += [(vid[k + 1, nc - 1], vid[k, nc - 1]) for k in range(k_first, nr - 1)]
    edges += [(vid[nr - 1, j], vid[nr - 1, j + 1]) for j in range(nc - 1)]
    if CLOAK:                                   # and the top edge
        edges += [(vid[0, j + 1], vid[0, j]) for j in range(nc - 1)]
    ev = np.unique(np.array(edges).reshape(-1))
    slot = {int(v): i for i, v in enumerate(ev)}
    base_o, base_i = len(Vi), len(Vi) + len(ev)
    rim = []
    for a, b in edges:
        ao, bo, ai, bi = base_o + slot[a], base_o + slot[b], base_i + slot[a], base_i + slot[b]
        rim += [(ao, bo, bi), (ao, bi, ai)]
    rim = np.array(rim)
    rim = np.r_[rim, rim[:, [0, 2, 1]]]
    VI = np.r_[Vi, V[ev], Vi[ev]]
    FI = np.r_[Fi, rim]
    NI = np.r_[-N, N[ev], N[ev]]
    UI = np.r_[UVi, UVo[ev], UVo[ev]]
    JI = np.r_[Jo, Jo[ev], Jo[ev]]
    WI = np.r_[Wo, Wo[ev], Wo[ev]]
    for tag, arrs in (('outer', (V, N, UVo, Jo, Wo, F)), ('inner', (VI, NI, UI, JI, WI, FI))):
        for k, a in zip(('positions', 'normals', 'uv', 'joints', 'weights', 'triangles'), arrs):
            out[f'lod{li}_{tag}_{k}'] = a.astype(np.uint32) if k == 'triangles' else \
                (a if k in ('joints', 'weights') else a.astype(np.float32))
    print(f'LOD{li} {NS}x{NY}: outer {len(V)} vertices {len(F)} triangles; lining+rim {len(VI)} vertices '
          f'{len(FI)} triangles')
    if li == 0 and args.obj:
        with open(args.obj, 'w') as f:
            for p in np.r_[V, VI]:
                f.write(f'v {p[0]:.5f} {p[1]:.5f} {p[2]:.5f}\n')
            for t in np.r_[F, FI + len(V)]:
                f.write(f'f {t[0] + 1} {t[1] + 1} {t[2] + 1}\n')
out['joint_names'] = np.array(jn)
out['name'] = np.array(args.name)
np.savez(args.out, **out)
# clearance: body envelope vertices outside the outer LOD0 surface (radially), head region and capelet region
grid0, _ = build(*(int(x) for x in args.lods.split(',')[0].split('x')))
print('apex y', round(float(grid0[0, 0, 1]), 3), 'top of head', round(float(y_top), 3))
print('WROTE', args.out)
