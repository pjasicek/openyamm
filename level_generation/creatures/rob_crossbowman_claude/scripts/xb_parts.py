#!/usr/bin/env python3
"""Crossbowman (lane L6b, "helmets + crossbow"): the rigid new parts as closed solids in the BIND pose, fitted to the
LOD0 body (work/lod0_before.npz, the base's triangles in the dump's order):

  helm_a    A, Maestro xm1004: a steel kettle hat (chapel de fer): round crown with a low comb, a wide brim drooping
            1.5 cm with a rolled edge, over the white coif;
  helm_b    B, xm1005: a round steel skull cap over the mail coif, its rim lower at the back, a raised brow band;
  helm_c    C, xm1006: a pointed (Norman) nasal helmet: conical crown, brow band, nasal over the nose bridge, a short
            finial;
  pltop_l/r C's silver shoulder plates (xb_plates.py): flat, flared pauldrons of two lames, rigid on B_L/R_Clavicle.

Every crown is a surface of revolution about a vertical axis through the skull, with an elliptical section (side,
front and back radii) scaled by s(v) at the height fraction v (rim plane tilted front/back): fitted so the inner
surface clears every sampled head point (face/neck piece 10 and coif piece 9; skull closed under the old helmet,
head_probe.py) by CLEAR. Writes work/l6b/parts/<name>.npz (pos, tri, joint, group per triangle) and a fit report
work/l6b/parts/fit.json. Usage: xb_parts.py"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'rise_of_baa' / 'scripts'))
from l6_head_split import dump_pieces  # noqa: E402

OUT = HERE / 'work' / 'l6b' / 'parts'
OUT.mkdir(parents=True, exist_ok=True)
CLEAR = 0.006       # inner surface over the coif/scalp
THK = 0.0035        # steel thickness

d = dict(np.load(HERE / 'work' / 'lod0_before.npz'))
pid = dump_pieces(d)
P, tri = d['pos'], d['tri']


def sample(pieces, n_per=6, seed=1):
    """Points on the triangles of the given pieces (corners, centroids and random barycentric samples)."""
    rng = np.random.default_rng(seed)
    T = tri[np.isin(pid, pieces)]
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    out = [a, b, c, (a + b + c) / 3]
    for _ in range(n_per):
        r = rng.random((len(T), 2))
        f = r.sum(1) > 1
        r[f] = 1 - r[f]
        out.append(a + r[:, :1] * (b - a) + r[:, 1:] * (c - a))
    return np.concatenate(out)


HEAD = sample([10, 9])
top = HEAD[HEAD[:, 1] > 1.53]
AX, AZ = (top[:, 0].min() + top[:, 0].max()) / 2, (top[:, 2].min() + top[:, 2].max()) / 2
SKULL_TOP = HEAD[:, 1].max()


# ---------------------------------------------------------------- mesh helpers
class Mesh:
    def __init__(self):
        self.pos, self.tri, self.grp = [], [], []
        self.n = 0

    def add(self, pos, tri, group):
        self.pos.append(np.asarray(pos, float))
        self.tri.append(np.asarray(tri, int) + self.n)
        self.grp += [group] * len(tri)
        self.n += len(pos)

    def arrays(self):
        return np.concatenate(self.pos), np.concatenate(self.tri), np.array(self.grp)


def grid_tris(nu, nv, wrap=True, flip=False):
    """Quads of an (nu x nv) grid (rows u, columns v, v wrapping) as triangles."""
    t = []
    for i in range(nu - 1):
        for j in range(nv if wrap else nv - 1):
            a, b = i * nv + j, i * nv + (j + 1) % nv
            c, e = (i + 1) * nv + j, (i + 1) * nv + (j + 1) % nv
            t += [[a, c, b], [b, c, e]]
    t = np.array(t)
    return t[:, ::-1] if flip else t


def grid_normals(G):
    """Outward-ish normals of a grid surface G[nu, nv, 3] (v wraps): cross of the u and v tangents."""
    du = np.gradient(G, axis=0)
    dv = np.roll(G, -1, 1) - np.roll(G, 1, 1)
    n = np.cross(dv, du)
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12
    return n


def shell_from_grid(m, G, thk, group, cap_top=True, rim_group=None):
    """A closed solid from an inner surface grid G[nu, nv] (u: rim -> top, v around): outer = inner + normal * thk,
    the rim strip closes them; the top row (a pole) is fanned to a single vertex on each side."""
    nu, nv, _ = G.shape
    N = grid_normals(G)
    # make the normals point away from the axis (the outward side)
    c = G.reshape(-1, 3).mean(0)
    if np.mean(np.sum((G - c) * N, axis=2)) < 0:
        N = -N
    if cap_top:
        N[-1] = np.array([0, 1, 0])
    O = G + N * thk
    rows = nu - 1 if cap_top else nu
    inner = G[:rows].reshape(-1, 3)
    outer = O[:rows].reshape(-1, 3)
    base = m.n
    m.add(outer, grid_tris(rows, nv), group)                         # outer faces out
    m.add(inner, grid_tris(rows, nv, flip=True), group)              # inner faces in
    # rim strip (u = 0): outer row 0 and inner row 0
    t = []
    for j in range(nv):
        a, b = base + j, base + (j + 1) % nv                         # outer
        c, e = base + rows * nv + j, base + rows * nv + (j + 1) % nv  # inner
        t += [[a, b, c], [b, e, c]]
    m.tri.append(np.array(t))
    m.grp += [rim_group or group] * len(t)
    if cap_top:
        to, ti = O[-1].mean(0), G[-1].mean(0)
        k0 = m.n
        m.add([to, ti], np.zeros((0, 3), int), group)
        t = []
        for j in range(nv):
            a, b = base + (rows - 1) * nv + j, base + (rows - 1) * nv + (j + 1) % nv
            c, e = base + rows * nv + (rows - 1) * nv + j, base + rows * nv + (rows - 1) * nv + (j + 1) % nv
            t += [[a, b, k0], [e, c, k0 + 1]]
        m.tri.append(np.array(t))
        m.grp += [group] * len(t)
    return O


def ring_solid(m, centre_fn, nv, group):
    """A closed ring (band or tube) from a list of cross-section loops: centre_fn(j) -> (k, 3) loop points for the
    j-th of nv stations around; loops are joined station to station (wrapping) and along the loop (closed)."""
    L = np.stack([centre_fn(j) for j in range(nv)])            # nv, k, 3
    k = L.shape[1]
    base = m.n
    m.add(L.reshape(-1, 3), np.zeros((0, 3), int), group)
    t = []
    for j in range(nv):
        for i in range(k):
            a = base + j * k + i
            b = base + j * k + (i + 1) % k
            c = base + ((j + 1) % nv) * k + i
            e = base + ((j + 1) % nv) * k + (i + 1) % k
            t += [[a, c, b], [b, c, e]]
    m.tri.append(np.array(t))
    m.grp += [group] * len(t)


def box_solid(m, corners, group):
    """A closed hexahedron from 8 corners (bottom 4 counter-clockwise seen from outside-bottom, then top 4)."""
    q = [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6],
         [3, 0, 4], [3, 4, 7]]
    m.add(corners, q, group)


# ---------------------------------------------------------------- crown fitting
def crown_fn(spec):
    """Point on the crown's inner surface for height fraction v and angle phi (0 = front +z, + = his left +x)."""
    def f(v, phi, rx, rzf, rzb, yt):
        yr = spec['rim_mid'] + spec['rim_tilt'] * np.cos(phi)
        y = yr + (yt - yr) * v
        s = spec['s'](v)
        rz = np.where(np.cos(phi) > 0, rzf, rzb)
        return np.stack([AX + rx * s * np.sin(phi), y, AZ + spec.get('oz', 0.0) + rz * s * np.cos(phi)], -1)
    return f


def fit_crown(spec):
    """Smallest side/front/back radii and top height so that the inner surface clears the head points by CLEAR."""
    oz = spec.get('oz', 0.0)
    q = HEAD
    phi = np.arctan2(q[:, 0] - AX, q[:, 2] - AZ - oz)
    yr = spec['rim_mid'] + spec['rim_tilt'] * np.cos(phi)
    yt = SKULL_TOP + CLEAR + spec.get('top_air', 0.0)
    v = (q[:, 1] - yr) / (yt - yr)
    inside = (v >= -0.02) & (v < 0.995)
    vv = np.clip(v, 0, 0.995)
    s = spec['s'](vv)
    rho_x = np.abs(q[:, 0] - AX) + CLEAR * np.abs(np.sin(phi))
    rho_z = np.abs(q[:, 2] - AZ - oz) + CLEAR * np.abs(np.cos(phi))
    # a point is inside the elliptic section of radii (rx s, rz s) when (x/rx)^2 + (z/rz)^2 <= s^2; grow uniformly
    rx, rzf, rzb = spec['r0']
    for _ in range(60):
        rz = np.where(np.cos(phi) > 0, rzf, rzb)
        e = np.sqrt((rho_x / rx) ** 2 + (rho_z / rz) ** 2) / s
        bad = inside & (e > 1)
        if not bad.any():
            break
        side = bad & (np.abs(np.sin(phi)) > 0.6)
        front = bad & (np.cos(phi) > 0.6)
        back = bad & (np.cos(phi) < -0.6)
        g = 1.01
        rx *= g if side.any() or not (front.any() or back.any()) else 1.0
        rzf *= g if front.any() else 1.0
        rzb *= g if back.any() else 1.0
    rz = np.where(np.cos(phi) > 0, rzf, rzb)
    e = np.sqrt(((np.abs(q[:, 0] - AX)) / rx) ** 2 + ((np.abs(q[:, 2] - AZ - oz)) / rz) ** 2) / s
    # clearance estimate: radial gap at the point's height and angle
    gap = (1 - e) * np.hypot(rx * np.sin(phi), rz * np.cos(phi)) * s
    return rx, rzf, rzb, yt, float(gap[inside].min()) if inside.any() else None


def crown(m, spec, group, nu=10, nv=40):
    rx, rzf, rzb, yt, gap = fit_crown(spec)
    f = crown_fn(spec)
    v = np.linspace(0, 1, nu)
    phi = np.linspace(0, 2 * np.pi, nv, endpoint=False)
    V, PH = np.meshgrid(v, phi, indexing='ij')
    G = f(V, PH, rx, rzf, rzb, yt)
    O = shell_from_grid(m, G, THK, group, rim_group=group + '_rim')
    return {'rx': rx, 'rzf': rzf, 'rzb': rzb, 'yt': yt, 'min_gap_m': gap, 'G': G, 'O': O, 'f': f}


def rim_loop(spec, c, phi, out=0.0, dy=0.0):
    """Point on the crown's outer surface at the rim (v = 0) pushed outward by `out` and up by dy."""
    yr = spec['rim_mid'] + spec['rim_tilt'] * np.cos(phi)
    rz = c['rzf'] if np.cos(phi) > 0 else c['rzb']
    oz = spec.get('oz', 0.0)
    ex, ez = np.sin(phi) * (c['rx'] + THK + out), np.cos(phi) * (rz + THK + out)
    return np.array([AX + ex, yr + dy, AZ + oz + ez])


def band(m, spec, c, group, h0, h1, proud, nv=40):
    """A raised band on the crown between rim height offsets h0..h1 (m above the rim), `proud` out of the crown."""
    def loop(j):
        phi = 2 * np.pi * j / nv
        pts = []
        for (dy, out) in ((h0, -0.002), (h0, proud), (h1, proud), (h1, -0.002)):
            # follow the crown's slope: the crown's outer radius at the height fraction of dy
            v = dy / (c['yt'] - (spec['rim_mid'] + spec['rim_tilt'] * np.cos(phi)))
            p = c['f'](np.array(v), np.array(phi), c['rx'] + THK + out, c['rzf'] + THK + out, c['rzb'] + THK + out,
                       c['yt'])
            pts.append(p)
        return np.array(pts)
    ring_solid(m, loop, nv, group)


fit = {'axis': [AX, AZ], 'skull_top': SKULL_TOP, 'clear': CLEAR, 'thickness': THK}

# ---------------------------------------------------------------- A: kettle hat
spec_a = {'rim_mid': 1.502, 'rim_tilt': 0.004, 'r0': (0.075, 0.09, 0.09), 'top_air': 0.022,
          's': lambda v: np.power(np.clip(1 - np.power(v, 2.4), 0, 1), 0.5)}
m = Mesh()
ca = crown(m, spec_a, 'crown')
NV = 48
BRIM_W, BRIM_DROP = 0.052, 0.016


def brim_loop(j):
    phi = 2 * np.pi * j / NV
    r0 = rim_loop(spec_a, ca, phi, out=-0.002, dy=0.002)
    r1 = rim_loop(spec_a, ca, phi, out=BRIM_W, dy=-BRIM_DROP)
    up = np.array([0, 0.0016, 0])
    return np.array([r0 + up, r1 + up, r1 - up, r0 - up])


ring_solid(m, brim_loop, NV, 'brim')


def roll_loop(j, k=6, rr=0.0045):
    phi = 2 * np.pi * j / NV
    c0 = rim_loop(spec_a, ca, phi, out=BRIM_W + 0.002, dy=-BRIM_DROP - 0.0005)
    radial = np.array([np.sin(phi), 0, np.cos(phi)])
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    return np.array([c0 + rr * (np.cos(t) * radial + np.sin(t) * np.array([0, 1, 0])) for t in a])


ring_solid(m, roll_loop, NV, 'brim_roll')
band(m, spec_a, ca, 'band', 0.0, 0.012, 0.0025)
# a low comb from the brow to the nape: a thin fin along the crown's centre line (x = AX)
comb = []
for t in np.linspace(0.08, 0.92, 15):
    phi = 0.0 if t < 0.5 else np.pi
    v = 1 - abs(t - 0.5) * 2
    p = ca['f'](np.array(v * 0.999), np.array(phi), ca['rx'] + THK, ca['rzf'] + THK, ca['rzb'] + THK, ca['yt'])
    comb.append(p)
comb = np.array(comb)
for i in range(len(comb) - 1):
    a, b = comb[i], comb[i + 1]
    h = 0.006 * np.sin(np.pi * (i + 0.5) / (len(comb) - 1)) + 0.002
    nrm_a = np.array([0, 1, 0]) if abs(a[2] - AZ) < 0.02 else np.array([0, 0.6, np.sign(a[2] - AZ) * 0.8])
    nrm_b = np.array([0, 1, 0]) if abs(b[2] - AZ) < 0.02 else np.array([0, 0.6, np.sign(b[2] - AZ) * 0.8])
    w = np.array([0.0018, 0, 0])
    box_solid(m, [a - w - nrm_a * 0.002, b - w - nrm_b * 0.002, b + w - nrm_b * 0.002, a + w - nrm_a * 0.002,
                  a - w + nrm_a * h, b - w + nrm_b * h, b + w + nrm_b * h, a + w + nrm_a * h], 'comb')
pos, t, g = m.arrays()
np.savez(OUT / 'helm_a.npz', pos=pos, tri=t, grp=g, joint='B_Head')
fit['helm_a'] = {k: ca[k] for k in ('rx', 'rzf', 'rzb', 'yt', 'min_gap_m')} | {'tris': len(t), 'brim_w': BRIM_W}

# ---------------------------------------------------------------- B: skull cap
spec_b = {'rim_mid': 1.483, 'rim_tilt': 0.012, 'r0': (0.075, 0.09, 0.09), 'top_air': 0.006,
          's': lambda v: np.power(np.clip(1 - np.power(v, 2.0), 0, 1), 0.5)}
m = Mesh()
cb = crown(m, spec_b, 'crown')
band(m, spec_b, cb, 'band', -0.001, 0.014, 0.003)
# a low raised ridge front to back
rid = []
for t in np.linspace(0.12, 0.88, 13):
    phi = 0.0 if t < 0.5 else np.pi
    v = 1 - abs(t - 0.5) * 2
    rid.append(cb['f'](np.array(v * 0.999), np.array(phi), cb['rx'] + THK, cb['rzf'] + THK, cb['rzb'] + THK, cb['yt']))
rid = np.array(rid)
for i in range(len(rid) - 1):
    a, b = rid[i], rid[i + 1]
    na = (a - np.array([AX, cb['yt'] - 0.09, AZ])); na /= np.linalg.norm(na)
    nb = (b - np.array([AX, cb['yt'] - 0.09, AZ])); nb /= np.linalg.norm(nb)
    w = np.array([0.003, 0, 0])
    box_solid(m, [a - w - na * 0.002, b - w - nb * 0.002, b + w - nb * 0.002, a + w - na * 0.002,
                  a - w + na * 0.003, b - w + nb * 0.003, b + w + nb * 0.003, a + w + na * 0.003], 'ridge')
pos, t, g = m.arrays()
np.savez(OUT / 'helm_b.npz', pos=pos, tri=t, grp=g, joint='B_Head')
fit['helm_b'] = {k: cb[k] for k in ('rx', 'rzf', 'rzb', 'yt', 'min_gap_m')} | {'tris': len(t)}

# ---------------------------------------------------------------- C: nasal helmet + finial
spec_c = {'rim_mid': 1.488, 'rim_tilt': 0.008, 'r0': (0.075, 0.09, 0.09), 'top_air': 0.040,
          's': lambda v: np.power(np.clip(1 - np.power(np.clip(v, 0, 1), 1.45), 0, 1), 0.62)}
m = Mesh()
cc = crown(m, spec_c, 'crown')
band(m, spec_c, cc, 'band', -0.001, 0.016, 0.003)
# nasal: from the brow band down over the nose bridge, clear of the face by 8 mm
face = sample([10], 10)
cl = face[np.abs(face[:, 0] - AX) < 0.012]
y_top = spec_c['rim_mid'] + spec_c['rim_tilt'] + 0.012
y_bot = 1.437
ys = np.linspace(y_bot, y_top, 6)
zf = [cl[np.abs(cl[:, 1] - y) < 0.006][:, 2].max() + 0.008 for y in ys]
zr = rim_loop(spec_c, cc, 0.0, out=0.002)[2]
zf = np.maximum(zf, zr - 0.004)
half = np.array([0.008, 0, 0])
for i in range(len(ys) - 1):
    a = np.array([AX, ys[i], zf[i]])
    b = np.array([AX, ys[i + 1], zf[i + 1]])
    wa = half * (0.75 if i == 0 else 1.0)
    dz = np.array([0, 0, 0.0035])
    box_solid(m, [a - wa, a + wa, b + half, b - half, a - wa + dz, a + wa + dz, b + half + dz, b - half + dz], 'nasal')
# finial: a short cone on the point
tip = np.array([AX, cc['yt'] + THK, AZ + spec_c.get('oz', 0.0)])
k = 10
ang = np.linspace(0, 2 * np.pi, k, endpoint=False)
ringp = tip + np.stack([0.0085 * np.sin(ang), np.full(k, -0.012), 0.0085 * np.cos(ang)], 1)
fin = np.vstack([ringp, tip + [0, 0.026, 0], tip + [0, -0.012, 0]])
ft = [[i, (i + 1) % k, k] for i in range(k)] + [[(i + 1) % k, i, k + 1] for i in range(k)]
m.add(fin, ft, 'finial')
pos, t, g = m.arrays()
np.savez(OUT / 'helm_c.npz', pos=pos, tri=t, grp=g, joint='B_Head')
fit['helm_c'] = {k: cc[k] for k in ('rx', 'rzf', 'rzb', 'yt', 'min_gap_m')} | {'tris': len(t),
                                                                                'nasal_bottom_y': float(y_bot)}

# ---------------------------------------------------------------- C: shoulder plates (xb_plates.py)
# Maestro xm1006: broad, flat, flared pauldrons with a pointed outer edge sweeping out and slightly up; two
# lames per shoulder, rigid on B_<s>_Clavicle (the earlier dome on the upper arm read blobby, review 2026-12-11).
import xb_plates  # noqa: E402

xb_plates.build(Mesh, sample, np.unique(pid).tolist(), OUT, fit)
for stale in ('pldr_l', 'pldr_r'):
    (OUT / f'{stale}.npz').unlink(missing_ok=True)
    fit.pop(stale, None)

for k, v in fit.items():
    print(k, v if not isinstance(v, dict) else {a: (round(b, 4) if isinstance(b, float) else b) for a, b in v.items()})
json.dump(fit, open(OUT / 'fit.json', 'w'), indent=1, default=float)
