"""Pose solver on the goblin's joints: trunk, shaft, feet and elbow side go in, rotations r and places p of every joint come out (Blender axes, world).
r of a joint turns the rest pose into the world; hands and fingers have their own rest axes (X along the shaft to the hook, Y to the knuckles)."""
import math, sys, numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d as gf
import skel
P = skel.P; N, IX, PAR, RR = skel.NAMES, skel.IX, skel.PAR, skel.R0; A = np.array; X, Y, Z = np.eye(3); _c = np.load(P / 'work/claude/handshape.npz')['c']; GRIP, PAD = float(_c[1]), float(-_c[2])      # wood axis from the wrist: along the hand, out of the palm (hand.py)
nrm = lambda a: np.linalg.norm(a, axis=-1, keepdims=True); un = lambda a: a / (nrm(a) + 1e-12); dot = lambda a, b: (a * b).sum(-1, keepdims=True)
def S(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def fr(x, y): x = un(x); z = un(np.cross(x, y)); return np.stack([x, np.cross(z, x), z], -1)
def align(a, b):
    """smallest turn from a to b (arrays)"""
    a, b = un(np.broadcast_to(a, b.shape)), un(b); c = np.cross(a, b); s, d = nrm(c), dot(a, b); return Ro.from_rotvec(c / np.maximum(s, 1e-9) * np.arctan2(s, d)).as_matrix()
def slerp(a, b, u): u = np.broadcast_to(np.asarray(u, float).reshape(-1, 1), (len(a), 1)); return a @ Ro.from_rotvec(Ro.from_matrix(np.swapaxes(a, -1, -2) @ b).as_rotvec() * u).as_matrix()
def smooth_rot(r, s, w=None):
    q = Ro.from_matrix(r).as_quat(); [q.__setitem__(i, q[i] * (1 if q[i] @ q[i - 1] >= 0 else -1)) for i in range(1, len(q))]; o = gf(q, s, axis=0, mode='nearest'); o = Ro.from_quat(o).as_matrix(); return o if w is None else slerp(r, o, w)
def calm_roll(R, u, sig, loop=False):
    """low pass of the turn of a bone about its own axis u, measured in a frame that is carried along with the bone; its direction stays as it is"""
    n = len(R)
    if n < 3 or not sig: return R
    T = [R[0]]; [T.append(align(u[i - 1][None], u[i][None])[0] @ T[-1]) for i in range(1, n)]; T = A(T); th = np.unwrap((Ro.from_matrix(R @ np.swapaxes(T, 1, 2)).as_rotvec() * u).sum(1)); tr = th[0] + (th[-1] - th[0]) * np.arange(n) / (n - 1); d = th - tr
    d = np.r_[gf(d[:-1], sig, mode='wrap'), 0] if loop else gf(np.r_[-d[1:][::-1], d, -d[:-1][::-1]], sig)[n - 1:2 * n - 1]; d[-1] = d[0] if loop else d[-1]; return Ro.from_rotvec(u * (tr + d)[:, None]).as_matrix() @ T
def _ax(v): return lambda d: Ro.from_rotvec(np.radians(np.atleast_1d(d))[:, None] * A(v)).as_matrix()
rx, ry, rz = _ax([1., 0, 0]), _ax([0, 1., 0]), _ax([0, 0, 1.])
def ik(a, c, pole, d, e):
    """elbow or knee of a chain a-c with lengths d, e, on the side of pole; c is pulled in when it is out of reach (returned)"""
    v = c - a; l = nrm(v); m = d + e - .0015; over = l > m; c = np.where(over, a + v / l * m, c); v = c - a; l = np.maximum(nrm(v), abs(d - e) + 1e-4); x = (d * d - e * e + l * l) / (2 * l); u = v / l; h = un(pole - u * dot(pole, u)); return a + u * x + h * np.sqrt(np.maximum(0, d * d - x * x)), c
class Body:
    def __init__(s, n, B=None):
        s.B = skel.rest() if B is None else B; s.n = n; s.r = np.tile(np.eye(3), (n, len(N), 1, 1)); s.p = np.zeros((n, len(N), 3)); s.L = lambda a, b: np.linalg.norm(s.B[IX[a]] - s.B[IX[b]])
    def at(s, j, parent=None):
        i = IX[j]; q = PAR[i] if parent is None else IX[parent]; return s.p[:, q] + (s.r[:, q] @ RR[q].T) @ (s.B[i] - s.B[q])
    def set(s, j, r, p=None): i = IX[j]; s.r[:, i] = r; s.p[:, i] = s.at(j) if p is None else p
    def trunk(s, pel, chest, root, head, neck=.5, spread=(.30, .66)):
        """pelvis and chest turns, the two joints between them on the way; head turn; root = place of the pelvis joint"""
        s.set('B_Pelvis', pel, root); s.set('B_Spine', slerp(pel, chest, spread[0])); s.set('B_Spine1', slerp(pel, chest, spread[1])); s.set('B_Spine2', chest); s.set('B_Neck', slerp(chest, head, neck)); s.set('B_Head', head)
        for j in ('HairRoot',): s.set(j, head)
        for k in 'LR': s.set(f'B_{k}_Clavicle', chest)
    def clavicle(s, k, target, gain=.35, lim=22):
        """the shoulder blade follows a hand that is high or far across: turn of the clavicle towards the grip"""
        i = f'B_{k}_'; s.set(i + 'UpperArm', s.r[:, IX[i + 'Clavicle']]); a = s.p[:, IX[i + 'Clavicle']]; v0 = s.p[:, IX[i + 'UpperArm']] - a; v = target - a; R_ = s.r[:, IX['B_Spine2']]; lv, l0 = np.einsum('nij,ni->nj', R_, v), np.einsum('nij,ni->nj', R_, v0); sg = 1. if k == 'L' else -1.; lv[:, 0] = sg * np.maximum(sg * lv[:, 0], np.abs(l0[:, 0]) / np.maximum(nrm(l0)[:, 0], 1e-9) * nrm(lv)[:, 0] * s.wide); v = np.einsum('nij,nj->ni', R_, lv)      # up and forward, never towards the middle
        q = Ro.from_matrix(align(v0, v)).as_rotvec() * gain; q *= np.minimum(1, np.radians(lim) / np.maximum(nrm(q), 1e-9)); s.set(i + 'Clavicle', Ro.from_rotvec(q).as_matrix() @ s.r[:, IX[i + 'Clavicle']]); s.set(i + 'UpperArm', np.eye(3))
    def arm(s, k, wrist, hand, pole, twist=.65):
        """wrist place and hand turn in, elbow on the side of pole; the crease of the elbow faces the bend"""
        i = f'B_{k}_'; a = s.p[:, IX[i + 'UpperArm']]; e, c = ik(a, wrist, pole, s.L(i + 'UpperArm', i + 'Forearm'), s.L(i + 'Forearm', i + 'Hand')); ch = s.r[:, IX[i + 'Clavicle']]; u0, f0 = un(s.B[IX[i + 'Forearm']] - s.B[IX[i + 'UpperArm']]), un(s.B[IX[i + 'Hand']] - s.B[IX[i + 'Forearm']]); u, f = un(e - a), un(c - e)
        ru = ch @ align(u0, np.einsum('nji,nj->ni', ch, u)); h0 = un(np.cross(u0, f0)); H = np.cross(u, f); bent = S(.17, .6, nrm(H)[:, 0]); full = fr(u, un(H) + 1e-9) @ fr(u0, h0).T; tw = calm_roll(slerp(ru, full, twist * bent), u, s.rollsoft, s.loop); s.r[:, IX[i + 'UpperArm']] = tw; rf = align(np.einsum('nij,j->ni', tw, f0), f) @ tw; s.p[:, IX[i + 'Forearm']] = e; s.r[:, IX[i + 'Forearm']] = rf
        s.p[:, IX[i + 'ForearmHinge']] = e; s.r[:, IX[i + 'ForearmHinge']] = slerp(tw, rf, .5); rt = align(hand[:, :, 1], f) @ hand @ RR[IX[i + 'Hand']].T; s.p[:, IX[i + 'ForearmTwist']] = e; s.r[:, IX[i + 'ForearmTwist']] = rt; s.p[:, IX[i + 'Hand']] = c; s.r[:, IX[i + 'Hand']] = hand; return e, c
    def fingers(s, k, local=None):
        """fingers in the closed rest grip, or local turns {joint: (n,3,3) in hand axes}; a parent carries its children"""
        for m in N:
            if m.startswith(f'B_{k}_Finger'):
                h = s.r[:, IX[f'B_{k}_Hand']]; s.set(m, h if local is None or m not in local else h @ local[m])
    def grips(s, sh, ax, edge, span, poles, first=None, last=None, soft=1.2, slip=11., fixed=None):
        """both hands on the shaft: sh place of the left grip, ax direction to the hook, span place of the right grip along it. The roll of each hand about the wood is the way through
        all frames with the straightest wrist, the least turn of the forearm and the least slip (dynamic programming over 5 degree steps, ends fixed). Returns wrists and hand turns."""
        out = {}; M = 72; al = np.arange(M) * 2 * np.pi / M; D = (al[:, None] - al[None] + np.pi) % (2 * np.pi) - np.pi
        for k, sg in (('L', 1), ('R', -1)):
            i = f'B_{k}_'; g = sh + (0 if k == 'L' else span[:, None]) * ax; (None if s.locked else s.clavicle(k, g)); a = s.p[:, IX[i + 'UpperArm']]; ref = un(np.cross(ax, np.cross(Z, ax) + 1e-6)) if edge is None else edge; c2 = np.cross(ax, ref); cost = np.zeros((s.n, M)); W = np.zeros((s.n, M, 3)); Q = np.zeros((s.n, M, 3, 3))
            for q in range(M):
                y = np.cos(al[q]) * ref + np.sin(al[q]) * c2; h = np.stack([ax, y, np.cross(ax, y)], -1); w = g - h @ A([0, GRIP, -sg * PAD]); e, w2 = ik(a, w, poles[k], s.L(i + 'UpperArm', i + 'Forearm'), s.L(i + 'Forearm', i + 'Hand')); f = un(w2 - e); bend = np.degrees(np.arccos((f * y).sum(1).clip(-1, 1))); miss = np.linalg.norm(w - w2, axis=1); hinge = un(np.cross(e - a, f) + 1e-6); pz = un(hinge - y * dot(hinge, y)); tw = np.degrees(np.arctan2((np.cross(pz, h[:, :, 2]) * y).sum(1), (pz * h[:, :, 2]).sum(1)))      # turn of the palm against the elbow's axis
                Q[:, q] = np.swapaxes(fr(f, hinge), 1, 2) @ h; cost[:, q] = (bend / 38) ** 2 + 4 * np.maximum(0, bend - 50) ** 2 / 400 + (miss / .02) ** 2 + .25 * (np.maximum(0, np.abs(tw * sg - s.pron) - 70) / 25) ** 2
            T = (np.degrees(D) / slip) ** 2
            if first: cost[0] += 1e3 * (((al - first[k] + np.pi) % (2 * np.pi) - np.pi)) ** 2; cost[-1] += 1e3 * (((al - last[k] + np.pi) % (2 * np.pi) - np.pi)) ** 2
            V = cost[0]; bk = []
            for j in range(1, s.n): tr_ = np.einsum('aij,bij->ba', Q[j - 1], Q[j]); wj = np.degrees(np.arccos(((tr_ - 1) / 2).clip(-1, 1))); t = V[None] + T + (np.maximum(0, wj - s.easy) / 9) ** 2; m = t.argmin(1); bk.append(m); V = t[np.arange(M), m] + cost[j]
            q = [int(V.argmin())]; [q.append(int(m[q[-1]])) for m in bk[::-1]]; q = np.unwrap(al[q[::-1]])
            if first: q[0] += (first[k] - q[0] + np.pi) % (2 * np.pi) - np.pi; q[-1] += (last[k] - q[-1] + np.pi) % (2 * np.pi) - np.pi
            e0, e1 = q[0], q[-1]; pad = np.r_[2 * q[0] - q[8:0:-1], q, 2 * q[-1] - q[-2:-10:-1]]; q = gf(pad, soft)[8:-8]; q[0], q[-1] = e0, e1; y = np.cos(q)[:, None] * ref + np.sin(q)[:, None] * c2; h = np.stack([ax, y, np.cross(ax, y)], -1); out[k] = (g - h @ A([0, GRIP, -sg * PAD]), h, q)
        return out
    pron = 0.; settle = True; wide = 1.; locked = False; rollsoft = 1.8; loop = False; easy = 999.      # easy: turn of the wrist per frame that costs nothing
    def leg(s, k, foot, turn, pole):
        i = f'B_{k}_'; s.set(i + 'Thigh', np.eye(3)); a = s.p[:, IX[i + 'Thigh']]; kn, c = ik(a, foot, pole, s.L(i + 'Thigh', i + 'Calf'), s.L(i + 'Calf', i + 'Foot')); u0, f0 = un(s.B[IX[i + 'Calf']] - s.B[IX[i + 'Thigh']]), un(s.B[IX[i + 'Foot']] - s.B[IX[i + 'Calf']]); u, f = un(kn - a), un(c - kn); fw = un(pole - u * dot(pole, u)); r0 = fr(u0, -Y - u0 * (-Y @ u0)); s.set(i + 'Thigh', fr(u, fw) @ r0.T); fw = un(pole - f * dot(pole, f)); s.set(i + 'Calf', fr(f, fw) @ fr(f0, -Y - f0 * (-Y @ f0)).T, kn); s.set(i + 'Foot', turn, c); s.set(i + 'Toe0', turn); return kn, c
    def skirt(s, gait=False):
        """the four panels of the tunic follow the thighs (the numbers of the first round, which kept knees and cloth apart)"""
        pr, pel = s.r[:, IX['B_Pelvis']], None; prT = np.swapaxes(pr, 1, 2); V = {}
        for k, sg in (('L', 1), ('R', -1)):
            v = np.einsum('nij,nj->ni', prT, s.p[:, IX[f'B_{k}_Calf']] - s.p[:, IX[f'B_{k}_Thigh']]); V[k] = v; a = np.degrees(np.arctan2(-v[:, 1], -v[:, 2])); side = np.degrees(np.arctan2(v[:, 0], np.hypot(v[:, 1], v[:, 2])))
            for pn, fc in (('Apron', 1), ('Vent', -1), ('Skirt', 0)):
                b = fc * np.maximum(0, fc * a) * .85 if fc else a * .55; j = pn + k; s.set(j, pr @ ry(-side * .65) @ rx(-b))
                if fc: s.p[:, IX[j]] -= (pr @ Y) * (fc * .012 * S(.146, .33, -v[:, 1] * fc))[:, None]
                else: s.p[:, IX[j]] += (pr @ X) * (sg * .010 * S(.06, .33, np.abs(v[:, 1])))[:, None]
        for j, k in (('Front', 1), ('SkirtBack', -1)):
            an = np.maximum(0, np.maximum(*[np.degrees(np.arctan2(-k * v[:, 1], -v[:, 2])) for v in V.values()])); s.set(j, pr @ rx(-k * np.minimum(65, an * .62))); s.p[:, IX[j]] -= (pr @ Y) * (k * .037 * S(11, 51, an))[:, None]
    def tail(s, damp=6.5, dt=1 / 30, loop=False, floor=.022):
        """the topknot: its arch is stiff at the crown and sags with the head's tilt, the free tail hangs from the arch as a pendulum with weight; it stays out of skull, neck and back,
        lies on the floor, and a one-shot ends in the standing pose. Weight pulls toward the direction the tail has in the stand"""
        iR, iT, iH, iN, iS = (IX[k] for k in ('HairRoot', 'HairTip', 'B_Head', 'B_Neck', 'B_Spine2')); q = s.r[:, iR].copy()
        d0 = s.B[iT] - s.B[iR]; tl = A([0, .054, -.215]); L = float(np.linalg.norm(tl)); g0 = un(tl); root = s.p[:, iR].copy()
        # the arch: a third of the way toward hanging
        a0 = np.einsum('nij,j->ni', q, un(d0)); dn = np.tile(-Z * 1., (s.n, 1)); full = Ro.from_matrix(align(a0, dn)).as_rotvec(); sag = full * .30 * np.clip(nrm(a0 - un(d0)), 0, 1)
        arch = Ro.from_rotvec(sag).as_matrix(); piv = root + np.einsum('nij,njk,k->ni', arch, q, d0)
        # balls that keep the tail out: skull, nape, neck root, upper back (centres move with their bones)
        def ball(i, off, r): return s.p[:, i] + np.einsum('nij,j->ni', s.r[:, i], A(off)), r
        c_ = lambda i, w: (A(w) - s.B[i]); piv[:, 2] = np.maximum(piv[:, 2], .034); balls = [ball(iH, c_(iH, (0, -.004, 1.635)), .104), ball(iH, c_(iH, (0, .010, 1.56)), .085), ball(iN, c_(iN, (0, .012, 1.47)), .078), ball(iS, c_(iS, (0, .030, 1.36)), .118)]
        x = piv[0] + g0 * L; v = np.zeros(3); M = 12
        for rep in range(3 if loop else 1):
            o = []
            for i in range(s.n):
                if i or rep:
                    k0 = i - 1 if i else s.n - 2
                    for m in range(M):
                        u_ = (m + 1) / M; P0 = piv[k0] * (1 - u_) + piv[i] * u_; x = x + (piv[i] - piv[k0]) / M * .72; y = x; v = v + (g0 * 9.81 * 2.2 - damp * v) * dt / M; x = x + v * dt / M
                        for _ in range(2):
                            x = P0 + un(x - P0) * L
                            for cb, rb in balls:
                                cc_ = cb[k0] * (1 - u_) + cb[i] * u_
                                for f_ in (1., .62):
                                    e = P0 + (x - P0) * f_ - cc_; dd = nrm(e)
                                    if dd < rb: x = x + e / max(dd, 1e-6) * (rb - dd) / f_
                            if x[2] < floor: x[2] = floor
                        w_ = un(x - P0); ca = w_ @ g0; lim = np.radians(45); free = P0[2] > L + floor + .02 and ca < math.cos(lim)
                        if not free and P0[2] < .16 and x[2] > max(P0[2] + .008, floor): h_ = float(max(P0[2] + .008, floor) - P0[2]); e = (x - P0) * [1, 1, 0]; x = P0 + un(e) * math.sqrt(max(L * L - h_ * h_, 0)) + [0, 0, h_]      # on the floor it stays down
                        if free: side = un(w_ - g0 * ca); x = P0 + (g0 * math.cos(lim) + side * math.sin(lim)) * L
                        x = P0 + un(x - P0) * L; v = (x - y) / (dt / M); vm = nrm(v); v = v * min(1, 6. / max(vm, 1e-9))
                o.append(un(x - piv[i]))
        o = A(o)
        if not loop and s.settle: w = S(s.n - 9, s.n - 1, np.arange(s.n))[:, None]; o = un(o * (1 - w) + g0 * w)
        b = arch @ q; now = np.einsum('nij,j->ni', b, g0); t = align(now, o) @ b; bul = t @ Y; bul = un(bul - o * dot(bul, o))      # on the floor the bend of the arch lies flat to one side
        low = S(.30, .10, piv[:, 2])[:, None] * (0. if s.settle else 1.); flat = un(np.cross(o, Z)); sg = np.sign((bul[-1] * flat[-1]).sum()) or 1.; goal = un(flat * sg + [0, 0, .10]); goal = un(goal - o * dot(goal, o)); an = np.arctan2(dot(np.cross(bul, goal), o), dot(bul, goal)); t = Ro.from_rotvec(o * an * low).as_matrix() @ t
        s.set('HairRoot', b); s.p[:, iT] = piv; s.set('HairTip', t)