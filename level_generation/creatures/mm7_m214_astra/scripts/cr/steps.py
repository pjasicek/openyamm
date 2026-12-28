"""Steps of shot.py per clip. Attack: the hand lies on the string (hook.json), the arrow is held by its nock between open pads (pinch2.json) and turns over the shoulder in one even swing that runs out on the
string. Death: the right foot carries her through the dip and leaves the floor only when she is thrown back."""
import json, sys
from refit import *
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.interpolate import PchipInterpolator
unit = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True); rv = lambda v: Ro.from_rotvec(np.asarray(v, float).reshape(-1, 3)).as_matrix()
WAY = [(12, None), (13, (.62, .58, -.53)), (14, (.62, .78, -.05)), (15, (.50, .72, .48)), (16, (.34, .30, .89)), (17, (.22, -.28, .93)), (18, (.14, -.68, .72)), (19, (.08, -.90, .43)), (20, (.0, -.985, .17)), (21.5, None)]      # direction of the arrow in the world
def ik(r, R, p, s, kind, tgt, f, reach=.9990):
    """two bones to a new end point, the middle joint stays on its side; the end keeps its turn"""
    a, b, c = (r.ix[f'B_{s}_{x}'] for x in (('UpperArm', 'Forearm', 'Hand') if kind == 'arm' else ('Thigh', 'Calf', 'Foot'))); l1, l2 = np.linalg.norm(r.pos[b] - r.pos[a]), np.linalg.norm(r.pos[c] - r.pos[b]); A = p[f, a]; w = tgt - A; d = np.linalg.norm(w); D = min(d, (l1 + l2) * reach); w = w / d; e = p[f, b] - A; e = unit(e - (e @ w) * w); q = np.clip((l1 ** 2 + D ** 2 - l2 ** 2) / (2 * l1 * D), -1, 1); M = A + l1 * (w * q + e * np.sqrt(1 - q * q)); E = A + w * D
    for i, u, v in ((a, A, M), (b, M, E)):
        x = unit(u - v); o = R[f, i][:, 0]; k = np.cross(o, x); n = o @ x; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); R[f, i] = (np.eye(3) + K + K @ K / (1 + n)) @ R[f, i]
    p[f, b] = M; p[f, c] = E; return d - D
def move(r, R, p, f, j, Rj, pj):
    """joint j to a new place with everything below it"""
    Q = Rj @ R[f, j].T; o = p[f, j].copy()
    for i in r.kids[j]: R[f, i] = Q @ R[f, i]; p[f, i] = pj + Q @ (p[f, i] - o)
    R[f, j], p[f, j] = Rj, pj
def smooth(ks, f):
    """keys (frame, values) with a smooth curve through them, held outside"""
    t = np.array([k[0] for k in ks], float); return PchipInterpolator(t, np.array([k[1] for k in ks], float))(np.clip(f, t[0], t[-1]))
EASE = [21, 25, 31, 36, 38, 37, 32, 25, 16, 7]      # share of the arrow's way per frame 13 .. 22: it slows down before it lies on the bow
OPEN = {19: (10, .4), 20: (30, 1.)}               # degrees, share: the fingers give way while the arrow turns between them
GRIP = {15: (-1.6, -.4, -1.1), 16: (2.2, 3.0, -1.6), 17: (1.2, 6.9, -3.9), 18: (.8, -3.4, 1.9)}      # mm: the shaft slips in the grip, off the palm
def attack(r, R, p, s):
    hk, pn = P / 'work/cr/hook.json', P / 'work/cr/pinch2.json'; n = len(R); fr = np.arange(n); H, Ar, NO = (r.ix[x] for x in ('B_R_Hand', 'Arrow', 'BowNock')); R0, p0 = R.copy(), p.copy()
    if not hk.exists(): return
    import hook as K
    X = {int(k): np.array(v) for k, v in json.loads(hk.read_text()).items()}; ks = sorted(X); xs = smooth([(k, X[k]) for k in ks], fr); on = ss(17.0, 20., fr) * (fr <= 33) + (fr > 33) * ss(36., 33., fr); PX = np.array(json.loads(pn.read_text())) if pn.exists() else None
    FG = [q for k in K.FG for q in k]
    sw = json.loads((P / 'work/cr/swing.json').read_text()); BUMP = {int(k): np.array(v) for k, v in sw['shift'].items()}      # swing.py
    for f in range(9, 37):
        x = xs[f]; w = on[f]; old = {j: R0[f, H].T @ R0[f, j] for j in FG}; far = 0
        if w > 0 or f in BUMP: move(r, R, p, f, H, R[f, H] @ rv(x[3:6] * w)[0], p[f, H] + R0[f, H] @ x[:3] * w + BUMP.get(f, np.zeros(3))); tg = p[f, H].copy(); kid = [i for i in r.kids[H]]; sv = p[f, kid] - tg; far = ik(r, R, p, 'R', 'arm', tg, f); p[f, kid] = p[f, H] + sv
        # fingers: old ones -> pinch (10..17) -> hook (21..33) -> old ones
        rel = {j: Ro.from_matrix(old[j]) for j in FG}
        def blend(cu, b, h):
            Q, q = R[f].copy(), p[f].copy(); K.fing(Q, q, cu, b)
            for j in FG: d = (rel[j].inv() * Ro.from_matrix(Q[H].T @ Q[j])).as_rotvec(); rel[j] = rel[j] * Ro.from_rotvec(d * h)
        if PX is not None and f < 21: blend(*K.pinch(PX), float(ss(8.5, 10.5, f)))
        if w > 0: blend(*K.full(x), float(ss(17., 20, f)) if f < 25 else w)
        if f in OPEN and w >= 0: y = x.copy(); y[6:12] -= OPEN[f][0]; y[14:17] -= .5 * OPEN[f][0]; blend(*K.full(y), OPEN[f][1])      # the fingers give way while the arrow turns between them
        for j in FG: q = r.par[j]; R[f, j] = R[f, H] @ rel[j].as_matrix()
        for j in FG: q = r.par[j]; p[f, j] = p[f, q] + R[f, q] @ r.A[q].T @ (r.pos[j] - r.pos[q])
    # the arrow's way
    TL = .386; tail = p0[:, Ar] - TL * R0[:, Ar][:, :, 2]; kn = [(t, unit(np.array(v, float)) if v is not None else (R0[int(t), Ar][:, 2] if t < 15 else unit((R0[21, Ar][:, 2] + R0[22, Ar][:, 2])))) for t, v in ([(12, None)] + [(int(k), v) for k, v in sw['way'].items()] + [(21.5, None)] if sw['way'] else WAY)]; tf = np.linspace(12, 21.5, 400); cv = unit(smooth(kn, tf)); cu_ = np.r_[0, np.cumsum(np.arccos(np.clip((cv[1:] * cv[:-1]).sum(1), -1, 1)))]; D = unit(smooth(kn, fr)); at = np.cumsum(np.r_[0, EASE]) / sum(EASE) * cu_[-1]; D[12:23] = unit(np.stack([np.interp(at, cu_, cv[:, i]) for i in range(3)], 1)); prev = R0[12, Ar]
    for f in range(12, 23):
        if f > 12:
            z = D[f] if f < 22 else R0[f, Ar][:, 2]; o = prev[:, 2]; k = np.cross(o, z); c = o @ z; M = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); prev = (np.eye(3) + M + M @ M / (1 + c)) @ prev; R[f, Ar] = prev
    # roll about its own axis comes out on the string as before
    a, b = R[22, Ar], R0[22, Ar]; ro = np.arctan2((a[:, 1] @ b[:, 0]) * 1., a[:, 0] @ b[:, 0]); 
    for f in range(13, 23): R[f, Ar] = R[f, Ar] @ rv([0, 0, ro * (f - 12) / 10.])[0]
    hold = np.array([p[f, H] + R[f, H] @ np.array(K.PP) for f in range(n)]) if PX is not None else tail; u = ss(17., 20.5, fr)[:, None]; st = np.where((fr >= 12)[:, None], hold - R[:, Ar][:, :, 2] * .006, tail); lead = ss(11.0, 13.0, fr)[:, None]; T2 = tail * (1 - lead) + st * lead; T2 = T2 * (1 - u) + tail * u
    k = (fr >= 11) & (fr < 22); p[k, Ar] = T2[k] + TL * R[k, Ar][:, :, 2]
    for f, o in GRIP.items(): p[f, Ar] += np.array(o) / 1000
    q = R.copy(), p.copy(); import reik; reik.pos = r.pos; reik.helpers(*q)
    for nm in ('B_R_UpperArmTwist', 'B_R_ForearmTwist', 'B_R_Elbow', 'B_R_Radius'): j = r.ix[nm]; R[9:37, j], p[9:37, j] = q[0][9:37, j], q[1][9:37, j]
    st = np.degrees(np.arccos(np.clip((R[1:, Ar][:, :, 2] * R[:-1, Ar][:, :, 2]).sum(1), -1, 1))); print('   arrow turns per frame 11..23, degrees', st[11:23].round(0).astype(int).tolist(), 'hand moved mm at 33', (1000 * (p[33, H] - p0[33, H])).round(1), 'elbow', (1000 * (p[33, r.ix['B_R_Forearm']] - p0[33, r.ix['B_R_Forearm']])).round(1))
def death(r, R, p, s):
    """the native bitmaps step back with the left foot; the right one stays where it stood until frame 7 and is then swept up off the floor by the throw"""
    F, T = r.ix['B_R_Foot'], r.ix['B_R_Toe0']; R0, p0 = R.copy(), p.copy(); st = p0[0, F]; Rs = R0[0, F]; land = 13; ks = [(7, st), (8.5, st + [-.008, -.050, .050]), (10, st + [-.030, -.215, .125]), (11.5, st + [-.050, -.390, .130]), (land, p0[land, F]), (land + 1, p0[land + 1, F])]
    for f in range(1, land):
        q = st if f <= 7 else smooth(ks, f); t = float(ss(7, land, f)); tip = float(np.interp(f, [6, 8, 9, 11, 13], [0, 16, 24, 6, 0])); Rq = rv([0, 0, 0])[0]; a = Ro.from_matrix(Rs); b = Ro.from_matrix(R0[f, F] if f > 7 else Rs); Rf = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * t)).as_matrix(); Rf = rv([np.radians(tip), 0, 0])[0] @ Rf
        if f <= 7: Rf = Rs
        rel = R[f, F].T @ (p[f, T] - p[f, F]); relR = R[f, F].T @ R[f, T]; far = ik(r, R, p, 'R', 'leg', np.asarray(q, float), f); R[f, F] = Rf; p[f, T] = p[f, F] + Rf @ R0[0, F].T @ (p0[0, T] - p0[0, F]) if f <= 7 else p[f, F] + Rf @ rel; R[f, T] = Rf @ (R0[0, F].T @ R0[0, T] if f <= 7 else relR)
        if far > 1e-4: print('   Death leg short mm', f, round(1000 * float(far), 1))
    print('   Death right ankle y 0..14', (1000 * p[:15, F, 1]).round(0).astype(int).tolist(), 'z', (1000 * p[:15, F, 2]).round(0).astype(int).tolist())
def run(r, k, R, p, s):
    if k == 'Attack': attack(r, R, p, s)
    if k == 'Death': death(r, R, p, s)
