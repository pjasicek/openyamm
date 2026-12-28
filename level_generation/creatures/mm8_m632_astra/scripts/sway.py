"""Beard, side strands and braid swing: points on springs, dragged by chin and nape, kept off breast, arms and stock. Solved once per clip at 240 steps a second and read back as
joint turns. Loops run until they repeat; the other clips start and end exactly in the standing pose."""
import numpy as np
from functools import lru_cache
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation
import pose as Q
def step_of(clip): n = 2 * round(Q.lengths[clip] * 120); return n, Q.lengths[clip] / n      # an even number of steps that ends exactly on the clip's end
GAITS = ('Walking', 'Walk2', 'Running', 'Sprint'); FLOOR = 0.
# chain: joints, tip (bind), side it must stay on in the axes of the breast (+1 before, -1 behind), springs in Hz per point, damping, share of the head in the rest direction
CHAINS = dict(beard=(('Lock1', 'Lock2', 'Lock3'), (0, 232, 668), 1, (3.6, 2.7, 2.1), .32, .5), braid=(('Braid1', 'Braid2'), (0, -196, 610), -1, (3.0, 1.9), .26, .3),
              strandR=(('WhiskerR',), None, 1, (2.6,), .24, .5), strandL=(('WhiskerL',), None, 1, (2.6,), .24, .5))
def half(a, b, k): return Rotation.from_rotvec(Rotation.from_matrix(a.T @ b).as_rotvec() * k)
def frame(m, k): R = m['B_Spine2'][:3, :3]; return R @ half(R, m['B_Head'][:3, :3], k).as_matrix()
def push(p, a, b, r):
    d = b - a; u = np.clip((p - a) @ d / (d @ d), 0, 1); v = p - a - d * u; n = np.linalg.norm(v); return p if n >= r or n < 1e-6 else p + v / n * (r - n)
# Gravity in the clips that throw him about: largest angle of each link from straight down while nothing carries it, and how far it may stand off the breast it lies on
CAP = dict(beard=((48, 38, 34), (33, 9, 5)), strandR=((44,), (22,)), strandL=((44,), (22,)))
def hang(d, name, k, C, clip):
    """Unit direction of a link, bent back towards straight down where it would float."""
    d = d / np.linalg.norm(d)
    if clip not in ('Hit', 'Death', 'Dead') or name not in CAP: return d
    a = np.arccos(np.clip(-d[2], -1, 1)); lie = np.arccos(np.clip(C[2, 2], -1, 1)) if C[2, 1] > 0 else 0.; free, off = CAP[name]; c = max(np.radians(free[k]), lie + np.radians(off[k])); w = np.radians(9 + 7 * (clip == 'Hit')); lo = c - w
    if a <= lo: return d
    a = lo + w * np.tanh((a - lo) / w); h = d[:2] / max(np.linalg.norm(d[:2]), 1e-6); return np.r_[h * np.sin(a), -np.cos(a)]
TUCK = 30.      # degrees
def ground(d, z, L, k, name, up, clip, C):
    """The braid of a falling or lying man slides onto the floor instead of through it, towards his feet the more the floor lifts it."""
    if name != 'braid' or clip not in ('Death', 'Dead'): return d
    low = FLOOR + 48 + 24 * k * min(1, up / .5)
    if z + d[2] * L >= low: return d
    d = d.copy(); new = np.clip((low - z) / L, -1, 1); b = -C[:2, 2]; d[:2] += 3 * (new - d[2]) * b / max(np.linalg.norm(b), .2); d[2] = new; h = np.linalg.norm(d[:2]); d[:2] *= np.sqrt(max(0, 1 - d[2] ** 2)) / max(h, 1e-6); return d
@lru_cache(None)
def solve(clip, code):
    T = Q.lengths[clip]; loop = clip in GAITS or clip == 'Standing'; n, DT = step_of(clip); grid = np.arange(0, n + 1, 2) * DT; M = [Q.raw(clip, min(t, T), code) for t in grid]; keys = ('B_Spine2', 'B_Head', 'Crossbow', 'B_R_Forearm', 'B_R_Hand', 'B_L_Forearm', 'B_L_Hand')
    sm = {k: CubicSpline(np.r_[grid, T + 1] if False else grid, np.array([x[k][:3, 3] for x in M]), bc_type='periodic' if False else 'not-a-knot') for k in keys}; rot = {k: np.array([x[k][:3, :3] for x in M]) for k in keys}
    def at_(k, i): j, r = divmod(i, 2); a = rot[k][min(j, len(grid) - 1)]; b = rot[k][min(j + 1, len(grid) - 1)]; return a if r == 0 else a @ half(a, b, .5).as_matrix()
    out = {}; laps = max(3, int(np.ceil(4 / T))) if loop else 1; pre = 0 if loop else 60
    B = Q.bind
    for name, (js, tip, side, hz, dr, share) in CHAINS.items():
        tip = Q.TIPS[name] if name in Q.TIPS else np.array(tip, float); pts = np.array([B[j] for j in js] + [tip]); seg = np.diff(pts, axis=0); L = np.linalg.norm(seg, axis=1); q = None; v = np.zeros((len(js), 3)); rec = []
        w = 2 * np.pi * np.array(hz)
        for step in range(pre + laps * n + 1):
            i = 0 if step < pre else (step - pre) % n if loop and step < pre + laps * n else (n if step == pre + laps * n else step - pre); t = i * DT
            C, Hh = at_('B_Spine2', i), at_('B_Head', i); pc, ph = sm['B_Spine2'](t), sm['B_Head'](t); root = ph + Hh @ (pts[0] - B['B_Head']) if name != 'braid' else ph + Hh @ (pts[0] - B['B_Head']) * .5 + (pc + C @ (pts[0] - B['B_Spine2']) - ph) * .5
            F = C @ half(C, Hh, share).as_matrix(); up = max(0., C[2, 2]); goal = [root]
            yaw = np.arctan2(F[1, 0] - F[0, 1], F[0, 0] + F[1, 1]); Z = np.array([[np.cos(yaw), -np.sin(yaw), 0], [np.sin(yaw), np.cos(yaw), 0], [0, 0, 1]])
            for k, s in enumerate(seg): d = ground(hang(F @ s * .45 + (Z @ s) * .55 * up + np.array([0, 0, -1.]) * L[k] * .55 * (1 - up), name, k, C, clip), goal[-1][2], L[k], k, name, up, clip, C); goal.append(goal[-1] + d * L[k])
            goal = np.array(goal[1:])
            if q is None: q = goal.copy()
            rub = 1 + 6 * (1 - up) * (name == 'braid') * (clip == 'Death') + 1.4 * (name != 'braid') * (clip == 'Hit'); acc = -w[:, None] ** 2 * (q - goal) - 2 * dr * rub * w[:, None] * v; v0 = q.copy(); v = v + acc * DT; q = q + v * DT
            for _ in range(3):
                a = root
                for k in range(len(q)):
                    lo = C.T @ (q[k] - pc); ref = pts[k + 1] - B['B_Spine2']; lim = ref[1] - side * (6 + (1 - max(0., C[2, 2])) * (4, 34, 62)[k] * (name == 'beard') + (1 - max(0., C[2, 2])) * 60 * name.startswith('strand'))                                    # not into breast or back
                    if side * (lo[1] - lim) < 0 and (side > 0 or C[2, 2] > .3): lo[1] = lim; q[k] = pc + C @ lo      # under a lying back only the floor counts
                    if name != 'braid':
                        G = at_('Crossbow', i); o = sm['Crossbow'](t); r_ = 62 if name == 'beard' else 40; q[k] = push(q[k], o + G @ [0, -200, 0], o + G @ [0, 380, 0], r_)
                        for sd in 'RL': q[k] = push(q[k], sm[f'B_{sd}_Forearm'](t), sm[f'B_{sd}_Hand'](t), r_ + 28)
                    if q[k][2] < 45 - 87 + 87: q[k][2] = 45
                    d = ground(hang(q[k] - a, name, k, C, clip), a[2], L[k], k, name, up, clip, C); q[k] = a + d * L[k]; a = q[k]
            v = (q - v0) / DT
            if (loop and step >= pre + (laps - 1) * n) or (not loop and step >= pre): rec.append((root.copy(), F.copy(), q.copy(), goal.copy()))
        rec = rec[:n + 1]; ts = np.arange(len(rec)) * DT; k_ = np.exp(-.5 * (np.arange(-9, 10) / 4) ** 2); k_ /= k_.sum(); D = np.array([x[2] for x in rec]) - np.array([x[3] for x in rec])      # swing against the hanging pose, smoothed
        pad = np.concatenate([D[-10:-1], D, D[1:10]]) if loop else np.concatenate([np.repeat(D[:1], 9, 0), D, np.repeat(D[-1:], 9, 0)]); D = np.stack([[np.convolve(pad[:, a, b], k_, 'valid') for b in range(3)] for a in range(D.shape[1])]).transpose(2, 0, 1)
        if clip not in GAITS and clip != 'Standing':                 # every clip begins and ends in the hang of the standing pose
            r0 = solve('Standing', code)[name][1][0]; win = np.clip(ts / .14, 0, 1); win = win * win * (3 - 2 * win); we = np.clip((T - ts) / .20, 0, 1) if clip != 'Death' else 1; we = we * we * (3 - 2 * we); k = (win * we)[:, None, None] if clip != 'Death' else win[:, None, None]; D = D * k + r0 * (1 - k)
        if clip == 'Death' and name == 'braid': e = np.clip((ts - .55) / .35, 0, 1); D = D * (1 - e * e * (3 - 2 * e))[:, None, None]      # pinned under him
        out[name] = ts, D, L
    return out
@lru_cache(None)
def hem(clip, code):
    """The skirt trails the hips: one damped spring per panel, read as an offset in the axes of the pelvis."""
    T = Q.lengths[clip]; loop = clip in GAITS or clip == 'Standing'; n, DT = step_of(clip); grid = np.arange(0, n + 1, 2) * DT; M = [Q.raw(clip, min(t, T), code)['B_Pelvis'] for t in grid]; pts = np.array([[222 * x, 172 * y + 17, -190.] for _, x, y in Q.panels])
    G_ = CubicSpline(grid, np.array([pts @ m[:3, :3].T + m[:3, 3] for m in M]), axis=0); laps = max(3, int(np.ceil(3 / T))) if loop else 1; w = 2 * np.pi * np.array([2.7 + .5 * abs(np.sin(2.1 * i)) for i in range(len(pts))])[:, None]; q = G_(0.); v = q * 0; rec = []
    for step in range(laps * n + 1):
        i = step % n if loop and step < laps * n else min(step, n) if not loop else n; g = G_(i * DT); v = v + (-w ** 2 * (q - g) - 2 * .30 * w * v) * DT; q = q + v * DT
        if step >= (laps - 1) * n: m = M[min(i // 2, len(M) - 1)]; rec.append((q - g) @ m[:3, :3])
        # a loop carries the point on from the end of one lap to the start of the next: the clips stay in place
    D = np.array(rec); out = np.array([[x, y, 0] for _, x, y in Q.panels]); out = out / np.linalg.norm(out, axis=1)[:, None]; r = (D * out).sum(2); D = D + out * (np.maximum(r, -9 + 0 * r) - r)[..., None] ; k = np.linalg.norm(D, axis=2, keepdims=True); D = D * 62 * np.tanh(k / 62) / np.maximum(k, 1e-6); D[..., 2] *= .35
    k_ = np.exp(-.5 * (np.arange(-9, 10) / 4) ** 2); k_ /= k_.sum(); pad = np.concatenate([D[-10:-1], D, D[1:10]]) if loop else np.concatenate([np.repeat(D[:1], 9, 0), D, np.repeat(D[-1:], 9, 0)]); D = sum(pad[j:j + len(D)] * k_[j] for j in range(19)); ts = np.arange(len(D)) * DT
    if not loop: e = np.clip(ts / .08, 0, 1); e = (e * e * (3 - 2 * e))[:, None, None]; D0 = hem('Standing', code)[0]; D = D * e + D0 * (1 - e)
    if clip == 'Death': e = np.clip((ts - .45) / .3, 0, 1); D = D * (1 - e * e * (3 - 2 * e))[:, None, None]
    elif not loop: e = np.clip((T - ts) / .2, 0, 1); e = (e * e * (3 - 2 * e))[:, None, None]; D = D * e + D0 * (1 - e)
    return D
FRONT = [(i, k, x, y) for i, (k, x, y) in enumerate(Q.panels) if y > .001]; FRONT = sorted(FRONT, key=lambda q: q[2]); LEN = np.hypot(np.hypot(14, 38), 232)
def reach_(x): s = min(8, round(abs(np.arcsin(np.clip(x, -1, 1))) * 16 / np.pi)); return (580 - Q.HEM[1 if x >= 0 else -1][s]) / 232
def lay(m):
    """For every panel of the front: the smallest angle from straight down at which it clears both thighs and the boot tops, degrees; the cloth lies on the leg or hangs."""
    b = m['B_Pelvis']; inn = lambda p: (p - b[:3, 3]) @ b[:3, :3]; caps = []
    for sd in 'RL':
        h, k, f = (inn(m[f'B_{sd}_{q}'][:3, 3]) for q in ('Thigh', 'Calf', 'Foot')); c = (f - k) / np.linalg.norm(f - k); caps += [(h, k, 80, 72), (k + c * 20, k + c * 106, 100, 102)]
    al = np.radians(np.arange(0, 129)); out = np.zeros(len(FRONT))
    for j, (_, _, x, y) in enumerate(FRONT):
        n = np.array([x * .75, y, 0]); n /= np.linalg.norm(n); A = np.array([211 * x, 6 + 154 * y, 57.]); s = np.linspace(.12, 1, 12) * (reach_(x) + .03) * LEN; d = np.outer(np.cos(al), [0, 0, -1.]) + np.outer(np.sin(al), n); p = A + n * -13 + d[:, None] * s[None, :, None]; ok = np.ones((len(al), 12), bool)
        for a_, b_, r0, r1 in caps:
            v = b_ - a_; u = np.clip((p - a_) @ v / (v @ v), 0, 1); q = np.linalg.norm(p - a_ - u[..., None] * v, axis=2) - (r0 + (r1 - r0) * u); ok &= q > 7
        # a thigh raised above the belt's edge leaves no room at the root: the cloth then comes over it a little farther out
        out[j] = next((np.argmax(o) for o in (ok[:, c:].all(1) for c in range(0, 8)) if o.any()), 128)
    return np.maximum(out, 5)
@lru_cache(None)
def drape(clip, code):
    """Angles of the front panels over the clip: neighbours carry each other, the cloth is lifted at once and falls slower than the leg."""
    T = Q.lengths[clip]; loop = clip in GAITS or clip == 'Standing'; n, DT = step_of(clip); grid = np.arange(0, n + 1, 2) * DT; A = np.array([lay(Q.raw(clip, min(t, T), code)) for t in grid])
    for _ in range(3): B_ = np.pad(A, ((0, 0), (1, 1)), 'edge'); A = np.maximum(A, .5 * B_[:, 1:-1] + .25 * (B_[:, :-2] + B_[:, 2:]))
    N = len(A) - 1 if loop else len(A); A = A[:N]; fall = 330 * 2 * DT
    for r in range(2 * N if loop else N):
        i = r % N; p = i - 1
        if p >= 0 or loop: A[i] = np.maximum(A[i], A[p] - fall)
    ix = lambda k: (np.arange(N) + k) % N if loop else np.clip(np.arange(N) + k, 0, N - 1); M_ = np.max([A[ix(k)] for k in range(-4, 5)], 0); w = np.exp(-.5 * (np.arange(-8, 9) / 3.6) ** 2); w /= w.sum()
    pad = [M_[ix(k)] for k in range(-8, 9)]; A = sum(w_ * p for w_, p in zip(w, pad)); A = np.vstack([A, A[:1]]) if loop else A
    if not loop and clip != 'Dead':
        S = drape('Standing', code)[0]; e = np.clip(grid / .10, 0, 1); e = e * e * (3 - 2 * e); e = e * (1 if clip == 'Death' else np.clip((T - grid) / .12, 0, 1)); A = S + (A - S) * e[:, None]
    return A
def front_delta(x, y, al, D):
    """shift of the full-length hem of a front panel for its angle; D: swing"""
    n = np.array([x * .75, y, 0]); n /= np.linalg.norm(n); al = np.radians(al); rest = np.array([-14 * x, 38 * y, -232.]); e = D @ n; D = D + n * (max(e, 0) - e); return LEN * (np.array([0, 0, -np.cos(al)]) + n * np.sin(al)) - rest + D
def apply(m, clip, t, code):
    if clip != 'Dead':
        D = hem(clip, code); DT = step_of(clip)[1]; i = np.clip(t / DT, 0, len(D) - 1); j = int(i); d_ = D[j] * (1 - i + j) + D[min(j + 1, len(D) - 1)] * (i - j); R = m['B_Pelvis'][:3, :3]
        for (k, x, y), e in zip(Q.panels, d_): m[k] = m[k].copy(); m[k][:3, 3] += R @ e
    else: d_ = np.zeros((len(Q.panels), 3))
    al = drape('Death' if clip == 'Dead' else clip, code); i = np.clip((Q.lengths['Death'] if clip == 'Dead' else t) / Q.lengths['Death' if clip == 'Dead' else clip] * (len(al) - 1), 0, len(al) - 1); j = int(i); al = al[j] * (1 - i + j) + al[min(j + 1, len(al) - 1)] * (i - j); b = m['B_Pelvis']
    for (i, k, x, y), q in zip(FRONT, al): m[k] = Q.tr(b[:3, 3] + b[:3, :3] @ front_delta(x, y, q, d_[i] * .8), b[:3, :3])
    c, tt = ('Death', Q.lengths['Death']) if clip == 'Dead' else (clip, t); S = solve(c, code); DT = step_of(c)[1]
    for name, (js, tip, side, hz, dr, share) in CHAINS.items():
        ts, D, L = S[name]; i = np.clip(tt / DT, 0, len(ts) - 1); j = int(i); u = i - j; d_ = D[j] * (1 - u) + D[min(j + 1, len(ts) - 1)] * u
        tip = Q.TIPS[name] if name in Q.TIPS else np.array(tip, float); pts = np.array([Q.bind[x] for x in js] + [tip]); C, Hh = m['B_Spine2'], m['B_Head']; root = Q.at(Hh, pts[0] - Q.bind['B_Head']); root = root if name != 'braid' else root * .5 + Q.at(C, pts[0] - Q.bind['B_Spine2']) * .5
        F = frame(m, share); up = max(0., C[2, 2]); yaw = np.arctan2(F[1, 0] - F[0, 1], F[0, 0] + F[1, 1]); Z = np.array([[np.cos(yaw), -np.sin(yaw), 0], [np.sin(yaw), np.cos(yaw), 0], [0, 0, 1]]); g = root; a = root
        for k, s in enumerate(np.diff(pts, axis=0)):
            d = ground(hang(F @ s * .45 + (Z @ s) * .55 * up + np.array([0, 0, -1.]) * L[k] * .55 * (1 - up), name, k, C, clip), g[2], L[k], k, name, up, clip, C); g = g + d * L[k]; e = hang(g + d_[k] - a, name, k, C, clip)
            bk = ('B_Spine1', 'B_Spine')[min(k, 1)]; K = m[bk]; lo = K[:3, :3].T @ (a + e * L[k] - K[:3, 3]); lim = pts[k + 1][1] - Q.bind[bk][1] - 4      # the braid never hangs into the back
            if side < 0 and up > .3 and lo[1] > lim: lo[1] = lim; e = K[:3, :3] @ lo + K[:3, 3] - a; e /= np.linalg.norm(e)
            e = ground(e, a[2], L[k], k, name, up, clip, C)
            if name == 'braid' and k and c == 'Death': w = np.clip((tt - .50) / .30, 0, 1); q = np.radians(TUCK) * w * w * (3 - 2 * w); e = np.array([e[0] * np.cos(q) - e[1] * np.sin(q), e[0] * np.sin(q) + e[1] * np.cos(q), e[2]])      # under his back the braid lies aslant: straight, its tip came out between his legs
            m[js[k]] = Q.tr(a, Q.align(F @ s, e) @ F); a = a + e * L[k]
    return m
