"""Step 1a3: her skin in final size: head, neck and chest as one surface, sculpted after the masters, and the bare torso as a form for the clothes.
The head is twice a MakeHuman head (dwarf), the torso is stretched to the master's outline by height. Writes work/skin.npz: 'Skin' (fine), 'Torso', 'Eye.L/R'."""
import json, sys
from geo import *
SKIN = (.80, .57, .47)
d = np.load(P / 'work/body_rest.npz'); fb = np.load(P / 'work/face_base.npz'); nm = [str(x) for x in fb['names']]; cam = json.loads((P / 'work/face_cam.json').read_text())
TT = fb['T']; r0 = fb['co'].astype(float); co = r0 + sum(TT[nm.index(k)].astype(float) * v for k, v in json.loads((P / 'scripts/face_targets.json').read_text()).items())
K = .53e-3 / cam['sf']; CH = 1.3455; sf, tf, sp, ty, tz = (cam[k] for k in ('sf', 'tf', 'sp', 'ty', 'tz')); zch = tf - sf * 767
kz = np.array([[0, 0], [.6, .55], [.755, .66], [.96, 1.0], [1.04, 1.145], [1.12, 1.235], [1.19, 1.285], [zch, CH], [zch + 1, CH + K]]); kx = np.array([[.6, 1.42], [.80, 1.45], [.96, 1.40], [1.04, 1.32], [1.18, 1.36], [zch + .02, K]]); ky = np.array([[.6, 1.9], [.80, 1.85], [.96, 1.95], [1.04, 1.78], [1.12, 1.62], [1.20, 1.62], [zch + .02, K]])
from scipy.interpolate import PchipInterpolator as PC
def fz(z): return np.where(z > zch, CH + (z - zch) * K, PC(kz[:-1, 0], kz[:-1, 1])(np.clip(z, 0, zch)))
S = json.loads((P / 'scripts/sculpt.json').read_text())
sm = lambda k, z: PC(k[:, 0], k[:, 1])(np.clip(z, k[0, 0], k[-1, 0]))
def lattice(p): z = p[:, 2]; return np.c_[p[:, 0] * sm(kx, z), (p[:, 1] + .04) * sm(ky, z) - S['chest_fwd'] * ss(zch - .005, 1.20, z), fz(z)]
# master pixels in final metres
FX = lambda px: px * .53e-3
FZ = lambda py: CH + (767 - py) * .53e-3
PY = lambda px: (ty - sp * px + .04) * K
PZ = lambda py: CH + (tz - sp * py - zch) * K
W = d['W']; bn = [str(x) for x in d['names']]; arm = W[:, [i for i, n in enumerate(bn) if any(k in n for k in ('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'))]].sum(1)
body = np.zeros(len(co), bool); body[d['g_body']] = 1; F = [list(dict.fromkeys(q)) for q in d['faces'] if body[q].all()]; v = lattice(co)
import marks
EYE = {}
for s_ in 'LR': h_ = v[d[f'g_helper-{s_.lower()}-eye']]; ce_ = (h_.max(0) + h_.min(0)) / 2; r_ = (h_.max(0) - h_.min(0))[0] / 2; k_ = 1 if ce_[0] > 0 else -1; R_ = r_ * S['eye_r']; ce_ = np.array([k_ * FX(S['eye_px'][0]), ce_[1] - r_ + R_ + S['eye_y'], FZ(S['eye_px'][1])]); EYE[s_] = (ce_, R_)
print('eyes', {k: (a.round(4).tolist(), round(b, 4)) for k, (a, b) in EYE.items()}); e_ = next(x for x in EYE.values() if x[0][0] > 0); v = marks.warp(v, FX, FZ, *e_)
c = np.array([v[q].mean(0) for q in F]); af = np.array([arm[q].mean() for q in F])
T = Mesh(); tv, tf_ = compact(v, [q for q, x, a in zip(F, c, af) if x[2] > .55 and a < .75]); tv, tf_ = cc(tv, tf_, 1); T.add('Torso', tv, tf_, SKIN)
sv, sF, sa = compact(v, [q for q, x, a in zip(F, c, af) if x[2] > 1.10 and a < .35], arm); sv, sF, sa = cc(sv, sF, 2, sa[:, None])
ed = edges(sF); sT = tri(sF); TR = [Tree(sv, sT)]
# --- sculpture, all in final metres; amounts along the smooth normal unless a direction is given
def field(at, r, dirs=(0, 1, 0), sym=True):
    """Gaussian around a point, both sides"""
    o = np.zeros(len(sv))
    for s in ((1, -1) if sym else (1,)): q = (sv - np.array(at) * [s, 1, 1]) / np.array(r); o = np.maximum(o, np.exp(-(q ** 2).sum(1)))
    return o
def face_y(x, z):
    dd = TR[0].ray(np.array([[x + a, -.6, z + b] for a, b in ((0, 0), (1.3e-4, .7e-4), (3e-4, -2e-4), (-2e-4, 3e-4))]), [0, 1, 0])[0]; return -.6 + dd[np.isfinite(dd)][0]        # a ray through an edge can miss
def at(px, py): x, z = FX(px), FZ(py); return (x, face_y(x, z), z)
def push(px, py, r, a, dirn=None):
    global sv
    n = vnorm(sv, sT); w = field(at(px, py), r); D_ = n if dirn is None else un(np.array(dirn)) * np.c_[np.sign(sv[:, 0]), np.ones(len(sv)), np.ones(len(sv))]; sv = sv + D_ * (w * a)[:, None]
S = json.loads((P / 'scripts/sculpt.json').read_text())
# neck and double chin: the outline of the masters, spread round the neck
def outline():
    """Jaw to chest re-laid as one smooth (biharmonic) surface: the midline slides along the master's chin and throat curve, the sides go out to the neck's outline, everything above the jaw line stays."""
    global sv
    import scipy.sparse as sp_; from scipy.sparse.linalg import splu
    J = np.array(S['jaw'], float); jz = np.interp(sv[:, 1], PY(J[:, 0])[np.argsort(PY(J[:, 0]))], PZ(J[:, 1])[np.argsort(PY(J[:, 0]))]); free = (sv[:, 2] < jz) & (sv[:, 2] > S['chest_z']) & (sa[:, 0] < .3) & (np.abs(sv[:, 0]) < .19) & (sv[:, 1] < S['nape_y'])
    q = np.array(S['throat'], float); cur = spline(np.c_[0 * q[:, 0], PY(q[:, 0]), PZ(q[:, 1])], 400); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cur, axis=0), axis=1))]
    mid = np.where((np.abs(sv[:, 0]) < 1e-4) & free & (sv[:, 1] < 0))[0]                          # the midline, walked along the mesh from the chin down
    nb = {i: [] for i in mid}
    for x, y in ed:
        if x in nb and y in nb: nb[x].append(y); nb[y].append(x)
    p = [mid[np.argmin(np.linalg.norm(sv[mid] - cur[0], axis=1))]]; seen = {p[0]}
    while True:
        n = [j for j in nb[p[-1]] if j not in seen and (len(p) > 3 or sv[j, 2] < sv[p[0], 2] + 1e-6 or sv[j, 1] > sv[p[0], 1])]
        if not n: break
        p.append(min(n, key=lambda j: sv[j, 2])); seen.add(p[-1])
    p = np.array(p); p = p[sv[p, 2] > S['handle_z']]; cur = cur[np.searchsorted(-(cur[:, 1] - cur[0, 1]) * 0 + np.arange(len(cur)), int(np.argmin(np.linalg.norm(cur - sv[p[0]], axis=1)))):]; cur = np.vstack([sv[p[0]] + (cur[25] - sv[p[0]]) * t_ for t_ in np.linspace(0, .96, 12)] + [cur[25:]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cur, axis=0), axis=1))]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sv[p], axis=0), axis=1))]; l = l / l[-1]; tgt = np.c_[[np.interp(l * L[-1], L, cur[:, i]) for i in range(3)]].T; print('midline', len(p), 'of', len(mid), 'shift mm', ((tgt - sv[p])[::max(1, len(p) // 8)] * 1000).round(0).tolist())
    dv = np.zeros_like(sv); t = Tree(sv, sT); q = np.array(S['neck_side'], float); side = []
    for py, px in q:
        for s in (1, -1):
            k = np.where(free & (np.abs(sv[:, 2] - FZ(py)) < .004) & (sv[:, 0] * s > .05))[0]
            if len(k): i = k[np.argmax(sv[k, 0] * s)]; side.append(i); dv[i, 0] = s * max(FX(px) - sv[i, 0] * s, 0)
    print('sides mm', (np.abs(dv[side, 0]) * 1000).round(0)); dv[p] = tgt - sv[p]
    N = len(sv); A = sp_.coo_matrix((np.ones(2 * len(ed)), (np.r_[ed[:, 0], ed[:, 1]], np.r_[ed[:, 1], ed[:, 0]])), (N, N)).tocsr(); G = sp_.diags(1 / np.asarray(A.sum(1)).ravel()) @ A - sp_.eye(N); B = (G.T @ G).tocsr()
    for c_ in range(3):
        fx = ~free; fx[p] = 1
        if c_ == 0: fx[side] = 1
        u = np.where(~fx)[0]; k = np.where(fx)[0]; dv[u, c_] = splu(B[u][:, u].tocsc()).solve(-(B[u][:, k] @ dv[k, c_]))
    sv = sv + dv
outline(); TR[0] = Tree(sv, sT)
for p in S['push']: push(*p)
TR[0] = Tree(sv, sT)
def crease(pts, w, depth, bulge=0, side=1):
    """A fold along a curve given in front-master pixels: sinks along the normal, the flesh on its outer side swells."""
    global sv
    c_ = spline(pts, 80); o_ = np.c_[FX(c_[:, 0]), np.full(80, -.6), FZ(c_[:, 1])]; dd_ = TR[0].ray(o_ + [1.3e-4, 0, .7e-4], [0, 1, 0])[0]; ok_ = np.isfinite(dd_); q = o_ + np.outer(np.interp(np.arange(80), np.where(ok_)[0], dd_[ok_]), [0, 1, 0]); g = ss(0, .18, np.linspace(0, 1, 80)) * ss(1, .72, np.linspace(0, 1, 80)); n = vnorm(sv, sT)
    for s in (1, -1):
        Q = q * [s, 1, 1]; dd = np.linalg.norm(sv[:, None, [0, 2]] - Q[None, :, [0, 2]], axis=2); i = dd.argmin(1); m = dd[np.arange(len(sv)), i]; near = (sv[:, 1] < q[:, 1].max() + .03); t = np.gradient(Q, axis=0); t = un(t[:, [0, 2]]); r = sv[:, [0, 2]] - Q[i][:, [0, 2]]; sg = (r[:, 0] * t[i, 1] - r[:, 1] * t[i, 0]) * s * side
        sv = sv - n * (depth * np.exp(-(m / w) ** 2) * g[i] * near)[:, None] + n * (bulge * np.exp(-((sg - 1.9 * w) / (1.6 * w)) ** 2) * np.exp(-((m - np.abs(sg)) / w) ** 2) * g[i] * near * (sg > 0))[:, None]
for c_ in S['crease']: crease(c_['pts'], c_['w'], c_['depth'], c_.get('bulge', 0), c_.get('side', 1))
dg_ = np.maximum(np.bincount(ed.ravel(), minlength=len(sv)), 1)[:, None]
for px, py, r, it in S.get('smooth', []):                  # soft patches: where the warp folded the skin into a line
    w = field(at(px, py), r)[:, None]
    for _ in range(it): a = np.zeros_like(sv); np.add.at(a, ed[:, 0], sv[ed[:, 1]]); np.add.at(a, ed[:, 1], sv[ed[:, 0]]); sv = sv + (a / dg_ - sv) * w * .6
sv = smooth(sv, ed, 2, .3); T.add('Skin', sv, sF, SKIN)
for s in 'LR':                                             # eyeballs from the helper spheres' place and size
    ce, R = EYE[s]; th = np.linspace(.02, math.pi - .02, 20); ph = np.linspace(0, 2 * math.pi, 32, endpoint=False); q = np.array([[[math.sin(t) * math.cos(p), -math.cos(t), math.sin(t) * math.sin(p)] for p in ph] for t in th]) * R; ev, ef = grid(q + ce, cap0=True, cap1=True); T.add(f'Eye.{s}', ev, outward(ev, ef), (.85, .84, .80)); print('eye', s, ce.round(4), round(R, 4))
assert np.isfinite(sv).all(), 'skin has undefined points'; T.save(P / 'work/skin.npz'); print('skin', len(sv), 'z', sv[:, 2].min().round(3), sv[:, 2].max().round(3), 'joints', {n: lattice(d['head'][[bn.index(n)]])[0].round(3).tolist() for n in ('head', 'neck01', 'upperarm01.L', 'upperleg01.L', 'spine03', 'spine01')})
(P / 'work/skin_map.json').write_text(json.dumps(dict(PYa=(ty + .04) * K, PYb=-sp * K, PZa=CH + (tz - zch) * K, PZb=-sp * K)))
