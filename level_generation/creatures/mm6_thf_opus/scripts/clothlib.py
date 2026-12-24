"""The cloak's pattern, the collision body (round cones on the joints) and the call of the solver (cloth.cpp). Pattern coordinates: u runs once round the
body from the middle of the chest over his left side (0..1), v is the length of cloth below the collar in metres."""
import json, struct, subprocess
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}
NU, NV, VMAX = 160, 92, 1.50; DV = VMAX / NV
NZ = J['neck01'][0][2]
# length of the collar's ring, over the shoulders, round both elbows, then hanging free
WV = np.array([[0, .52], [.08, .64], [.16, .96], [.28, 1.56], [.40, 1.86], [.52, 1.96], [.80, 1.98], [1.50, 2.12]])
def TOP(i, j):                                             # the cloth is cut shorter over chest and nape than over the shoulders, so it does not bag there
    c = np.cos(4 * np.pi * np.asarray(i) / NU); f = np.cos(2 * np.pi * np.asarray(i) / NU); return 1 - np.clip(c, 0, 1) * (.40 + .06 * f + .05 * np.sin(2 * np.pi * np.asarray(i) / NU + .6)) * np.clip(1.6 - np.asarray(j) * DV / .13, 0, 1)
def W(v): return np.interp(v, WV[:, 0], WV[:, 1])
# the cut: below the chest the front edge runs outwards over the elbow, then down; (u, v), mirrored
CUT = {1: np.array([[0, .372], [.03, .386], [.07, .432], [.115, .532], [.155, .610], [.185, .700], [.203, .80], [.212, 1.0], [.205, 1.6]]), -1: np.array([[0, .372], [.03, .381], [.07, .422], [.112, .518], [.150, .592], [.180, .680], [.198, .78], [.208, 1.0], [.212, 1.6]])}
# an old, worn hem: the edge itself goes up and down in long uneven waves (place along the hem 0..1, metres longer)
WAVE = np.array([(-.02, -.012), (.0, .002), (.05, .034), (.115, -.004), (.165, -.044), (.215, -.026), (.275, .026), (.345, .012), (.405, -.040), (.455, -.018), (.520, .030), (.580, -.010), (.620, -.030), (.680, .018), (.745, .036), (.810, -.012), (.860, -.046), (.905, -.020), (.955, .028), (1.0, .010), (1.02, .000)])
def hem(u):
    u = np.asarray(u, float) % 1; a = 2 * np.pi * u; t = np.clip((u - .212) / (.792 - .212), 0, 1); return 1.385 + .012 * np.clip(-np.cos(a), 0, 1) ** 2 + _wave(t)
def _wave(t):                                              # eased from point to point: round crests and troughs
    i = np.clip(np.searchsorted(WAVE[:, 0], t, 'right') - 1, 0, len(WAVE) - 2); a, b = WAVE[i], WAVE[i + 1]; f = (t - a[..., 0]) / (b[..., 0] - a[..., 0]); return a[..., 1] + (b[..., 1] - a[..., 1]) * f * f * (3 - 2 * f)
def side(u): u = np.asarray(u, float) % 1; return np.where(u <= .5, 1, -1), np.minimum(u, 1 - u)
def inside(u, v, grow=0.0):
    s, d = side(u); lim = np.where(s > 0, np.interp(v, CUT[1][:, 1], CUT[1][:, 0], left=0), np.interp(v, CUT[-1][:, 1], CUT[-1][:, 0], left=0)); return ((v <= .372 + grow) | (d >= lim - grow / W(v))) & (v <= hem(u) + grow)
def ring(u):                                               # where the cloak sits round the neck, under the hood's collar
    a = 2 * np.pi * np.asarray(u) - np.pi / 2; back = (np.sin(a) + 1) / 2; return np.stack([.083 * np.cos(a), -.012 + .086 * np.sin(a), NZ - .022 + .026 * back + .010 * np.abs(np.cos(a))], -1)
def build():
    ui, vj = np.arange(NU) / NU, np.arange(NV + 1) * DV; U, V = np.meshgrid(ui, vj, indexing='ij'); keep = inside(U + .5 / NU, V + .5 * DV, DV * 1.01); keep[:, -1] = False
    use = np.zeros((NU, NV + 1), bool)
    for a in (0, 1):
        for b in (0, 1): use |= np.roll(np.roll(keep, a, 0), b, 1)
    ix = -np.ones((NU, NV + 1), int); ix[use] = np.arange(use.sum()); i, j = np.nonzero(use); C = np.argwhere(keep); q = np.stack([ix[C[:, 0], C[:, 1]], ix[(C[:, 0] + 1) % NU, C[:, 1]], ix[(C[:, 0] + 1) % NU, C[:, 1] + 1], ix[C[:, 0], C[:, 1] + 1]], 1)
    tri = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; e, r, c, k = [], [], [], []
    kc = keep.copy()
    def add(a, b, rest, comp, kind=0): m = (a >= 0) & (b >= 0); e.append(np.stack([a[m], b[m]], 1)); r.append(np.broadcast_to(rest, a.shape)[m]); c.append(np.full(m.sum(), comp)); k.append(np.full(m.sum(), kind))
    I, J_ = np.meshgrid(np.arange(NU), np.arange(NV + 1), indexing='ij'); sh = lambda di, dj: np.where(J_ + dj <= NV, ix[(I + di) % NU, np.minimum(J_ + dj, NV)], -1); has = lambda di, dj: kc[(I + di) % NU, np.clip(J_ + dj, 0, NV)] & (J_ + dj >= 0)
    dx = lambda j: W(np.minimum(j, NV) * DV) / NU
    hor = (has(0, 0) | has(0, -1)); ver = (has(0, 0) | has(-1, 0)); A = lambda m: np.where(m, sh(0, 0), -1)
    return dict(ix=ix, i=i, j=j, tri=tri, quads=q, keep=keep, add=add, e=e, r=r, c=c, k=k, sh=sh, has=has, hor=hor, ver=ver, A=A, J_=J_, dx=dx)
def edges(B, bend=6e-7, flat=0.):
    """flat > 0: along the hem the cloth cannot roll up: points 6 and 10 nodes apart keep most of their distance (folds round the body stay possible)."""
    add, sh, has, A, J_, dx = (B[k] for k in ('add', 'sh', 'has', 'A', 'J_', 'dx')); f = lambda x: x.ravel(); w0 = dx(J_); wm = (dx(J_) + dx(J_ + 1)) / 2
    add(f(A(B['hor'])), f(sh(1, 0)), f(w0), 1e-9); I_ = np.broadcast_to(np.arange(NU)[:, None], J_.shape); dv = DV * TOP(I_, J_); add(f(A(B['ver'])), f(sh(0, 1)), f(dv), 1e-9); d = np.hypot(wm, dv); add(f(A(has(0, 0))), f(sh(1, 1)), f(d), 2e-7); m = has(0, 0); add(f(np.where(m, sh(1, 0), -1)), f(sh(0, 1)), f(d), 2e-7)
    add(f(A(B['hor'] & (has(1, 0) | has(1, -1)))), f(sh(2, 0)), f(2 * w0), bend); add(f(A(B['ver'] & (has(0, 1) | has(-1, 1)))), f(sh(0, 2)), f(2 * dv), bend)
    add(f(A(B['hor'] & (has(3, 0) | has(3, -1)) & (has(2, 0) | has(2, -1)))), f(sh(4, 0)), f(4 * w0), bend * 3); add(f(A(B['ver'] & (has(0, 3) | has(-1, 3)))), f(sh(0, 4)), f(4 * dv), bend * 3)
    if flat:
        low = J_ * DV > .85
        for m_, s_ in ((6, .92), (10, .88)): add(f(np.where(low & (sh(0, -m_) >= 0) & (J_ >= m_), sh(0, 0), -1)), f(np.where(J_ >= m_, sh(0, -m_), -1)), m_ * DV * s_, flat, 2); add(f(np.where(low, sh(0, 0), -1)), f(sh(m_, 0)), f(m_ * w0 * (s_ - .10)), flat, 2)
        for d_ in (-6, 6): add(f(np.where(low & (J_ >= 6), sh(0, 0), -1)), f(np.where(J_ >= 6, sh(d_, -6), -1)), f(np.hypot(6 * w0, 6 * DV) * .85), flat, 2)
    n = len(B['i']); top = B['ix'][B['i'], 0]; m = B['j'] > 1; B['e'].append(np.stack([np.arange(n)[m], top[m]], 1)); B['r'].append(B['j'][m] * DV * 1.01); B['c'].append(np.full(m.sum(), 1e-8)); B['k'].append(np.ones(m.sum(), int))
    return np.concatenate(B['e']), np.concatenate(B['r']), np.concatenate(B['c']), np.concatenate(B['k'])
def anchors(B):
    """Loose stitches along the line over shoulder and upper arm, so that the heavy back does not pull the front up: (particles, rest points, joint names)."""
    pi_, pt, jn = [], [], []
    for s, k, u0 in (('L', 1, .25), ('R', -1, .75)):
        sh, el = J[f'upperarm01.{s}'][0], J[f'lowerarm01.{s}'][0]; d = (el - sh) / np.linalg.norm(el - sh); n = np.array([k, 0, 0]) - d * d[0] * k; n /= np.linalg.norm(n); r0 = .083
        line = np.array([ring(u0), [k * .150, -.008, NZ - .006], sh + [k * .012, .002, .083], sh + n * .062 + [0, 0, .052], sh + n * .082 + d * .03, el * .5 + sh * .5 + n * .082, el + n * .082]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
        for j in range(8, int(min(L[-1], .47) / DV), 3):
            q = np.array([np.interp(j * DV, L, line[:, i]) for i in range(3)])
            for di in (-2, 0, 2): pi_.append(B['ix'][int(u0 * NU) + di, j]); pt.append(q + [0, -k * di * W(j * DV) / NU * (1 if k > 0 else 1) * -k, 0]); jn.append('Spine3' if j * DV < .10 else f'{s} Clavicle' if j * DV < L[2] else f'{s} UpperArm')
    for di in (-5, 0, 5):                                  # the front edge lies on the chest instead of standing off like a peak
        for v_ in (.20, .28, .36): i_ = di % NU; pi_.append(B['ix'][i_, int(v_ / DV)]); pt.append([di / NU * W(v_) * .8, -.140 - .006 * (v_ < .3), NZ - .045 - .80 * (v_ - .06)]); jn.append('Spine3')
    return np.array(pi_), np.array(pt), jn
def with_anchors(E, n, ap, slack=.012, comp=2e-6):
    e, r, c, k = E; m = len(ap); return np.r_[e, np.stack([ap, n + np.arange(m)], 1)], np.r_[r, np.full(m, slack)], np.r_[c, np.full(m, comp)], np.r_[k, np.ones(m, int)]
# ------------------------------------------------------------ the body the cloth meets: (joint a, offset, radius, joint b, offset, radius)
def cones(raw=False):
    c = []; fit = {} if raw or not (P / 'scripts/cones.json').exists() else json.loads((P / 'scripts/cones.json').read_text())      # cone_fit.py: his left side, mirrored
    def add(ja, a, ra, jb, b, rb, name):
        if name[:-1] + 'L' in fit and name[-1] in 'LR': q = np.array(fit[name[:-1] + 'L']); m = [-1 if name[-1] == 'R' else 1, 1, 1]; a, ra, b, rb = q[:3] * m, q[3], q[4:7] * m, q[7]
        c.append((ja, np.asarray(a, float), ra, jb, np.asarray(b, float), rb, name))
    add('Neck', [0, -.010, NZ - .02], .060, 'Head', [0, -.030, NZ + .10], .062, 'neck'); add('Head', [0, -.020, 1.715], .098, 'Head', [0, -.052, 1.700], .092, 'head'); add('Head', [0, -.105, 1.612], .046, 'Head', [0, -.060, 1.606], .055, 'chin')
    for s, k in (('L', 1), ('R', -1)):
        sh, el, wr = J[f'upperarm01.{s}'][0], J[f'lowerarm01.{s}'][0], J[f'wrist.{s}'][0]; d = (wr - el) / np.linalg.norm(wr - el); M = np.array([k, 1, 1])
        add('Spine3', [k * .045, .000, NZ - .035], .060, f'{s} Clavicle', sh + [-k * .012, .004, -.004], .068, 'shoulder' + s); add('Spine3', [k * .062, .004, 1.395], .121, 'Spine2', [k * .056, -.004, 1.230], .118, 'chest' + s); add('Spine2', [k * .056, -.004, 1.230], .118, 'Spine', [k * .062, -.004, 1.09], .110, 'waist' + s)
        add(f'{s} UpperArm', sh, .068, f'{s} UpperArm', el, .066, 'upper' + s); add(f'{s} Forearm', el, .066, f'{s} Forearm', el * .35 + wr * .65, .056, 'fore' + s); add(f'{s} Forearm', el * .35 + wr * .65, .056, f'{s} Hand', wr, .036, 'wrist' + s); add(f'{s} Hand', wr, .036, f'{s} Hand', wr + d * .13, .034, 'hand' + s)
        hp, kn, an = J[f'upperleg01.{s}'][0], J[f'lowerleg01.{s}'][0], J[f'foot.{s}'][0]; add('Pelvis', [k * .074, .000, 1.02], .112, f'{s} Thigh', [k * .082, .004, .86], .108, 'skirt' + s); add(f'{s} Thigh', hp * .85 + kn * .15, .092, f'{s} Thigh', kn, .064, 'thigh' + s); m_ = kn * .68 + an * .32 + [0, .012, 0]; add(f'{s} Calf', kn, .064, f'{s} Calf', m_, .072, 'calf' + s); add(f'{s} Calf', m_, .072, f'{s} Foot', an + [0, .005, .03], .052, 'boot' + s); f_ = np.array([k * .29, -.957, 0]); add(f'{s} Foot', an + [0, .03, -.03], .045, f'{s} Foot', an + f_ * .16 + [0, 0, -.035], .038, 'foot' + s)
    add('Pelvis', [-.110, -.150, 1.045], .034, 'Pelvis', [-.110, -.150, .955], .034, 'pouch'); return c
def solve(x0, w, E, tri, pins, targets, cone_frames, wind=None, dt=1 / 60, sub=24, g=-9.81, damp=1.2, mu=.45, thick=.013, aero=(.9, .08), selfR=.010, vmax=9., it=1, mask=None, muf=0., tag='c', wait=True, feel=None):
    F, K = cone_frames.shape[:2]; e, r, c, k = E; a, b = P / f'work/tmp/{tag}.in', P / f'work/tmp/{tag}.out'; wind = np.zeros((F, 3)) if wind is None else wind; mask = np.zeros(len(x0), 'u4') if mask is None else mask
    with open(a, 'wb') as f:
        f.write(struct.pack('8i', len(x0), len(e), len(tri), K, F, sub, len(pins), it)); f.write(struct.pack('12f', dt, damp, mu, thick, g, *aero, selfR, vmax, 0, muf, 0))
        for x, t in ((x0, 'f4'), (w, 'f4'), (mask, 'u4'), (np.ones(len(x0)) if feel is None else feel, 'f4'), (np.c_[e, k], 'i4'), (np.c_[r, c], 'f4'), (tri, 'i4'), (pins, 'i4'), (targets, 'f4'), (cone_frames, 'f4'), (wind, 'f4')): f.write(np.ascontiguousarray(x, dtype=t).tobytes())
    pr = subprocess.Popen([str(P / 'work/cloth'), str(a), str(b)], stdout=subprocess.PIPE, text=True); get = lambda: (pr.wait(), print(tag, pr.stdout.read().strip(), flush=True), np.fromfile(b, 'f4').reshape(F, len(x0), 3), a.unlink(), b.unlink())[2]
    return get() if wait else get
