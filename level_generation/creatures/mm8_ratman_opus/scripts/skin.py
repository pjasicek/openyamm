"""Head, neck, trunk, arms and hands as one skin with fur in tufts -> work/skin_d.npz (detailed) and work/skin_c.npz (coarser, for the game mesh). skin.py [h]"""
import sys
from sdf import *
import body as B, head as H
from nb import W, P, normals, pad
BOX = {}
def boxed(name, f, q, pts, m, margin=.07):
    if name not in BOX: pts = np.asarray(pts, float); BOX[name] = (pts.min(0) - m, pts.max(0) + m)
    return local(f, q, *BOX[name], margin)
HANDPTS = B.hw(np.vstack([B.FING[k] for k in '1240'] + [[[-.02, 0, 0]]]))
def base(p, detail=True):
    q = B.sp(p); d = smin(smax(B.trunk(q), .985 - q[:, 2], .02), boxed('arm', B.arm, q, [B.S_, B.E_, B.H_], .06, .09), .045)
    d = smin(d, boxed('hand', B.hand, q, HANDPTS, .03, .03), .010); d = smin(d, boxed('head', lambda r: H.field(r * [1, -1, 1], detail), q, [[-.13, .25, 1.18], [.13, .66, 1.58]], 0., .06), .040)
    return smin(d, np.linalg.norm(q - [0, .2126, 1.3058], axis=1) - .0205, .008) if detail else d      # closes the narrow pit in the throat where jaw, neck and trunk meet
# regions, all as functions of q = (|x|, forward, z)
def furry(q):
    """0 bare .. 1 full fur"""
    t = (q - B.S_) @ B.ua / np.linalg.norm(B.E_ - B.S_); onarm = ss(.215, .245, q[:, 0]); a = 1 - ss(.70, 1.12, t); fa_ = (q - B.E_) @ B.fa; a = np.where((fa_ > .0) & (q[:, 0] > .30), np.minimum(a, 1 - ss(-.02, .05, fa_)), a)
    h = q[:, 1] + (1.42 - q[:, 2]) * .18; face = 1 - ss(.395, .47, h)                      # the face in front of the ears is short-haired
    return np.where(q[:, 1] > .30, face, 1.) * (1 - onarm + onarm * a)
def flow(q, side):
    """the way the hair lies (world, unit)"""
    ha = ss(.20, .34, q[:, 1])[:, None]; ar = ss(.13, .33, q[:, 0])[:, None]
    v = (1 - ha) * np.array([.10, -.62, -.72]) + ha * np.array([.22, -.95, -.20]); v = v * (1 - ar) + ar * B.ua; v = v * [1, -1, 1]; v[:, 0] *= side; return unit(v)
def tufts(seed=11):
    V, F = surface(lambda p: base(p, False), [-.62, -.66, .98], [.62, .34, 1.60], .009); N = normals(V, F); rng = np.random.default_rng(seed); T = np.vstack([F[:, :3], F[:, [0, 2, 3]]]); a = V[T]; ar = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1); i = rng.choice(len(T), 60000, p=ar / ar.sum()); u, v = rng.random((2, 60000)); m = u + v > 1; u[m], v[m] = 1 - u[m], 1 - v[m]
    p = a[i, 0] * (1 - u - v)[:, None] + a[i, 1] * u[:, None] + a[i, 2] * v[:, None]; n = unit(N[T[i, 0]] * (1 - u - v)[:, None] + N[T[i, 1]] * u[:, None] + N[T[i, 2]] * v[:, None]); q = B.sp(p); f = furry(q)
    skull = ss(.27, .36, q[:, 1]); nape = ss(-.12, .10, q[:, 1]) * (1 - ss(.24, .33, q[:, 1])) * ss(1.33, 1.42, q[:, 2]); onarm = ss(.21, .27, q[:, 0])
    size = (.040 + .014 * nape * (1 - ss(.10, .22, q[:, 0]))) * (1 - .55 * skull) * (1 - .22 * onarm) * (.45 + .55 * f)
    ear = np.linalg.norm(q - H.to(H.EAR + [0, .0, .03]) * [1, -1, 1], axis=1) < .060; jaw = (q[:, 1] > .40) & (q[:, 2] < 1.31); import cloth_in as CI; k = (f > .16) & ~ear & ~jaw & (q[:, 2] > 1.02) & (CI.vest_in(q) < .002) & (np.linalg.norm(q - H.to(H.EYE) * [1, -1, 1], axis=1) > .036)      # none under the vest
    p, n, q, f, size, skull, nape, onarm = (x[k] for x in (p, n, q, f, size, skull, nape, onarm)); keep = []; from collections import defaultdict; grid = defaultdict(list)
    for i in range(len(p)):                                                                 # no two roots closer than a third of the length
        c = tuple((p[i] // .06).astype(int)); r = size[i] * .33; ok = True
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for j in grid.get((c[0] + dx, c[1] + dy, c[2] + dz), ()):
                        if ((p[i] - p[j]) ** 2).sum() < r * r: ok = False; break
                    if not ok: break
                if not ok: break
            if not ok: break
        if ok: grid[c].append(i); keep.append(i)
    p, n, q, f, size, skull, nape, onarm = (x[keep] for x in (p, n, q, f, size, skull, nape, onarm)); t = flow(q, np.sign(p[:, 0])); t = t - (t * n).sum(1)[:, None] * n; t = unit(unit(t) + rng.normal(size=t.shape) * .17); lift = (.12 + .10 * nape + .07 * rng.random(len(p))) * (1 - .35 * skull) * (1 - .55 * ss(.13, .22, q[:, 0])); t = unit(t - (t * n).sum(1)[:, None] * n + n * lift[:, None])
    L_ = size * rng.uniform(.85, 1.55, len(p)); w = L_ * rng.uniform(.125, .19, len(p)); s = unit(np.cross(t, n)); u = np.cross(s, t); bend = rng.normal(0, .20, len(p)); return dict(p=p - n * (w * .30)[:, None], t=t, s=s, u=u, L=L_, w=w, bend=bend, big=nape * (1 - skull) + .55 * onarm * f)
def clumps(seed=7):
    """a few big clumps that break the outline, in both meshes: over the nape and onto the collar, behind the jaw, on the shoulder, where the fur ends on the arm. Wedges that grow out of the skin, filled down to it"""
    V, F = surface(lambda p: base(p, False), [-.62, -.66, .98], [.62, .34, 1.60], .009); N = normals(V, F); rng = np.random.default_rng(seed); q = B.sp(V); import cloth_in as CI; vi = CI.vest_in(q); ta = (q - B.S_) @ B.ua / np.linalg.norm(B.E_ - B.S_); da = np.abs(B.arm(q)); arm_ = (q[:, 0] > .20) & (da < .02); head_ = q[:, 1] > .36
    eye = np.linalg.norm(q - H.to(H.EYE) * [1, -1, 1], axis=1); ear = np.linalg.norm(q - H.to(H.EAR + [0, .0, .03]) * [1, -1, 1], axis=1); o = {k: [] for k in ('p', 't', 's', 'u', 'L', 'w', 'bend', 'big')}; count = []
    for name, m, gap, L0, L1, lift, wd in (('nape', (q[:, 1] > .13) & (q[:, 1] < .33) & (vi < -.026) & (vi > -.14) & (q[:, 2] > 1.36) & (ear > .062) & ~arm_, .044, .052, .072, .30, .20), ('side', (q[:, 1] > .16) & (q[:, 1] < .33) & (vi < -.024) & (vi > -.12) & (q[:, 2] <= 1.36) & (q[:, 2] > 1.30) & ~arm_, .050, .042, .056, .24, .22),
            ('jaw', (q[:, 1] > .315) & (q[:, 1] < .378) & (q[:, 2] > 1.275) & (q[:, 2] < 1.375) & (np.abs(N[:, 2]) < .45) & (np.abs(N[:, 0]) > .35) & (ear > .05), .036, .036, .050, .19, .27), ('shoulder', arm_ & (vi < -.012) & (ta > .05) & (ta < .42) & (N[:, 2] > -.5), .054, .040, .058, .27, .22), ('arm', arm_ & (ta >= .42) & (ta < .80), .062, .036, .052, .24, .22), ('end', arm_ & (ta >= .80) & (furry(q) > .30), .036, .030, .050, .22, .26)):
        i = np.flatnonzero(m); i = i[rng.permutation(len(i))]; got = []
        for x in i:
            if all(((V[x] - V[y]) ** 2).sum() > gap * gap for y in got): got.append(x)
        g = np.array(got); n = N[g]; p = V[g]; t = flow(q[g], np.sign(p[:, 0])); t = unit(unit(t - (t * n).sum(1)[:, None] * n) + rng.normal(size=t.shape) * .16); L_ = rng.uniform(L0, L1, len(g)); lf = lift * rng.uniform(.75, 1.3, len(g)); t = unit(t - (t * n).sum(1)[:, None] * n + n * lf[:, None]); s_ = unit(np.cross(t, n)); w = L_ * wd * rng.uniform(.85, 1.2, len(g)); count.append((name, len(g)))
        for k, x in dict(p=p - n * (w * .45)[:, None], t=t, s=s_, u=np.cross(s_, t), L=L_, w=w, bend=rng.normal(0, .16, len(g)), big=np.ones(len(g))).items(): o[k].append(x)
    print('clumps', count, flush=True); return {k: np.concatenate(v) for k, v in o.items()}
class Fur:
    def __init__(s, t, least=0., fill=.30, crown=.42):
        s.fill, s.crown = fill, crown; k = t['big'] >= least; s.t = {a: b[k] for a, b in t.items()}; m = s.t['p'] + s.t['t'] * (s.t['L'] * .5)[:, None]; s.k = cKDTree(m); s.r = (s.t['L'] * .5 + s.t['w']).max() + .01
    def __call__(s, p, d, k=.0045, near=11):
        on = np.nonzero(np.abs(d) < .055)[0]
        if not len(on): return d
        x = p[on]; dist, i = s.k.query(x, near, distance_upper_bound=s.r); o = np.full(len(on), 1.); n_ = len(s.t['p'])
        for c in range(near):
            ok = i[:, c] < n_; j = i[ok, c]; v = x[ok] - s.t['p'][j]; L_, w = s.t['L'][j], s.t['w'][j]; a = (v * s.t['t'][j]).sum(1) / L_; b = (v * s.t['s'][j]).sum(1) - s.t['bend'][j] * L_ * a * a; e = (v * s.t['u'][j]).sum(1) + .10 * L_ * a * a     # tips bend down to the skin
            aa = np.clip(a, 0, 1); r = w * (.55 + 1.35 * aa) * (1 - aa) ** .8 / .82 + .0006; e = np.where(e > 0, e / s.crown, e / s.fill); dd = np.sqrt(b * b + e * e + ((a - aa) * L_) ** 2) - r; ridge = .0014 * (1 - np.abs(np.clip(b / np.maximum(r, 1e-4), -1, 1)))
            dd = dd * .42 - ridge * .5; o[ok] = np.where(dd < o[ok], dd, o[ok])
        d = d.copy(); d[on] = smin(d[on], o, k); return d
def lines(p, q, n, d):
    """hair lines and pores: small waves along the lie of the hair (detailed mesh only)"""
    f = np.maximum(furry(q), .55 * ss(.33, .36, q[:, 1]) * (1 - ss(.585, .605, q[:, 1]))); return d
if __name__ == '__main__':
    h = float(sys.argv[1]) if len(sys.argv) > 1 else .0024; t = tufts(); c_ = clumps(); np.savez(W / 'clumps.npz', **c_); fc = Fur(c_, fill=1.5, crown=.62); print('tufts', len(t['p']), 'big', (t['big'] > .35).sum(), flush=True); np.savez(W / 'tufts.npz', **t); fu = Fur(t)
    lo, hi = [-.62, -.67, .78], [.62, .34, 1.60]; import time; t0 = time.time(); V, F = surface(lambda p: fc(p, fu(p, base(p)), .004), lo, hi, h, verbose='skin'); print('seconds', time.time() - t0); V = relax(V, F, 1); np.savez(W / 'skin_d.npz', v=V.astype('f4'), f=F.astype('i4'))
    if 'show' not in sys.argv: raise SystemExit
    import shot; ms = [(V, F, 'fur')]; shot.COL['fur'] = (.30, .24, .18); a = [shot.small(shot.view(ms, d, h=1600)) for d in ((0, -1, 0), (-1, 0, 0), (0, 1, .3))]; shot.save(shot.hcat(a), W / 'tmp/skin.png')
    c = (0, -.25, 1.38); shot.save(shot.hcat([shot.small(shot.view(ms, d, h=1500, center=c, wide=.62)) for d in ((-.8, -.5, .25), (.5, .8, .5))]), W / 'tmp/skin2.png')
