"""Feet that stay where they stand (2026-12-23). A contact is a footprint: place and direction on the floor, fixed in a one-shot, moving back at the ground's even speed in a gait. While it
lasts the donor only gives the roll of the foot: toe up turns about the heel, heel up about the ball with the toe flat. Between contacts the donor's own foot path is kept and the correction runs from
one contact to the next, with matching speed at both ends, so nothing jerks. The leg follows by two-bone IK in the donor's knee plane; where it is too short the pelvis sinks, smoothly.
With knee= the knees do not follow the donor's hips but point where their feet point, plus a few degrees outwards (own keys): for clips whose hips have keys of their own.
apply(): called by clips.py before the hanging cloth is simulated."""
import math
import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial.transform import Rotation as Ro
REACH = .992                                               # share of the leg's length that may be used: a knee never locks
SOFT = .010                                                # metres over which a swinging leg eases into its full length instead of hitting it
FADE = 6                                                   # frames in which a swing sheds the ground's speed; over the whole swing it would drag the leg behind the body (seen in Running)
near = lambda t, w, f: t * np.clip(1 - t / min(w, f), 0, 1) ** 2
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)
rx = lambda a: Ro.from_rotvec(np.outer(np.atleast_1d(a), (1, 0, 0))).as_matrix()
rz = lambda a: Ro.from_rotvec(np.outer(np.atleast_1d(a), (0, 0, 1))).as_matrix()
class Planter:
    def __init__(s, g, fk, sole_heel=.062):
        s.N = [str(x) for x in g['names']]; s.ix = {n: i for i, n in enumerate(s.N)}; s.Bp, s.BR, s.par, s.fk = g['pos'], g['R'], g['parent'], fk
        PT = np.array([str(x) for x in g['parts']])[g['part']]; s.log = {}
        s.sole = {k: np.isin(PT, ('Foot.' + k,)) & (g['w'][:, s.ix[f'B_{k}_Foot']] + g['w'][:, s.ix[f'B_{k}_Toe0']] > .9) for k in 'LR'}; s.V, s.W = g['v'], g['w']; s.heel = sole_heel; s.back = 0.; s.kick = (); s.cap = None; s.y0 = {}; s.fw = {}; s.hl = {}
        for k in 'LR': d = s.Bp[s.ix[f'B_{k}_Toe0']] - s.Bp[s.ix[f'B_{k}_Foot']]; s.y0[k] = math.atan2(d[0], -d[1]); s.fw[k] = np.array([math.sin(s.y0[k]), -math.cos(s.y0[k]), 0.]); s.hl[k] = (s.Bp[s.ix[f'B_{k}_Foot']] - s.fw[k] * sole_heel) * [1, 1, 0]
    def rx(s, k, a): return Ro.from_rotvec(np.outer(np.atleast_1d(a), rz(s.y0[k])[0] @ [1., 0, 0])).as_matrix()
    def side(s, R, root, k): p = s.fk(R, root); h, c, f = (p[:, s.ix[f'B_{k}_{x}']] for x in ('Thigh', 'Calf', 'Foot')); u = unit(f - h); d = c - h; d = d - (d * u).sum(1)[:, None] * u; return np.arctan2(d[:, 0], -d[:, 1])
    def foot(s, R, k):
        """Roll (heel up positive, radians) and direction of the foot, against its rest pose."""
        i = s.ix[f'B_{k}_Foot']; Q = R[:, i] @ s.BR[i].T; f = Q @ s.fw[k]; return np.arcsin(np.clip(-f[:, 2], -1, 1)), (np.arctan2(f[:, 0], -f[:, 1]) - s.y0[k] + math.pi) % (2 * math.pi) - math.pi
    def stand(s, k, roll, yaw, xy):
        """Ankle, foot and toe rotation (as turns from rest) of a foot on footprint xy (place of the ball), with the given roll."""
        a0, t0 = s.Bp[s.ix[f'B_{k}_Foot']], s.Bp[s.ix[f'B_{k}_Toe0']]; h0 = s.hl[k]; Y = rz(yaw); up = np.maximum(roll, 0); dn = np.minimum(roll, 0)
        QF = Y @ s.rx(k, up + dn); base = np.c_[xy, np.full(len(roll), t0[2])]; ball = base + np.einsum('nij,nj->ni', Y @ s.rx(k, up), np.tile(a0 - t0, (len(roll), 1)))
        hp = np.c_[xy, np.zeros(len(roll))] + np.einsum('nij,j->ni', Y, (h0 - t0) * [1, 1, 0]); heel = hp + np.einsum('nij,j->ni', Y @ s.rx(k, dn), a0 - h0); return np.where((roll >= 0)[:, None], ball, heel), QF, np.where((roll >= 0)[:, None, None], Y, QF)
    def ik(s, R, root, k, A, QF, QT, air=0., side=None):          # side: where the knee points seen from above (radians, + = his left)
        T, C, F, O = (s.ix[f'B_{k}_{x}'] for x in ('Thigh', 'Calf', 'Foot', 'Toe0')); p = s.fk(R, root); a, b = np.linalg.norm(s.Bp[C] - s.Bp[T]), np.linalg.norm(s.Bp[F] - s.Bp[C]); H = p[:, T]
        def frame(u, n): n = unit(n - (n * u).sum(1)[:, None] * u); return np.stack([u, n, np.cross(u, n)], -1)
        def plane(D, K):                                   # the knee's side: where it is, or the hinge's own side while the leg is almost straight
            q = K - H - ((K - H) * D).sum(1)[:, None] * D; h = np.cross(s.hinge(R, k), D); return unit(q + .03 * unit(h) * np.sign((h * s.front(R, k)).sum(1))[:, None])
        D0 = unit(p[:, F] - H); e0 = plane(D0, p[:, C]); d = np.linalg.norm(A - H, axis=1); over = d - (REACH + .001) * (a + b); d = np.minimum(d, np.maximum((REACH + .001) * (a + b), np.linalg.norm(p[:, F] - H, axis=1))); lim = REACH * (a + b); d = d + air * (lim - SOFT * np.logaddexp(0, (lim - d) / SOFT) - d); D = unit(A - H)      # air: share of the soft limit, for a swinging leg
        ax = np.cross(D0, D); l = np.linalg.norm(ax, axis=1); turn = Ro.from_rotvec(ax * np.where(l > 1e-9, np.arctan2(l, (D0 * D).sum(1)) / np.maximum(l, 1e-9), 0)[:, None]).as_matrix(); e = np.einsum('nij,nj->ni', turn, e0); e = unit(e - (e * D).sum(1)[:, None] * D)
        if side is not None: h = np.stack([np.sin(side), -np.cos(side), 0 * side], 1); h[:, 2] = -(h * D).sum(1) / D[:, 2]; e = unit(h)      # square to the leg, and exactly this way from above
        c = np.clip((a * a + d * d - b * b) / (2 * a * d), -1, 1); K = H + D * (a * c)[:, None] + e * (a * np.sqrt(1 - c * c))[:, None]; n0, n1 = np.cross(D0, e0), np.cross(D, e); R = R.copy()
        for i, u0, u1 in ((T, unit(p[:, C] - H), unit(K - H)), (C, unit(p[:, F] - p[:, C]), unit(H + D * d[:, None] - K))): R[:, i] = frame(u1, n1) @ frame(u0, n0).transpose(0, 2, 1) @ R[:, i]
        R[:, F] = QF @ s.BR[F]; R[:, O] = QT @ s.BR[O]; return R, over
    def hinge(s, R, k): i = s.ix[f'B_{k}_Thigh']; return R[:, i][:, :, 1]
    def front(s, R, k): i = s.ix[f'B_{k}_Thigh']; return (R[:, i] @ s.BR[i].T) @ [0, -1., 0]
    def low(s, R, p, k): A = R @ s.BR.transpose(0, 2, 1); t = p - np.einsum('njab,jb->nja', A, s.Bp); m = s.sole[k]; return (np.einsum('vj,njc,vc->nv', s.W[m], A[:, :, 2], s.V[m], optimize=True) + np.einsum('vj,nj->nv', s.W[m], t[..., 2])).min(1)
    def apply(s, name, R, root, plan, speed=0., dead=math.radians(2.5), sig=.8, push=(0., 6), fade=FADE, knee=None):
        """plan: {'L': [(first, last, place), ...]}: place None = where the donor's foot is on average, a number = that frame of the donor, (x, y, yaw) = there; a fourth value: the swing that follows is a
        step of our own, so many metres high; place 'free' = the donor's own foot from first to last. knee: {'L': degrees outwards per frame, ...}, on top of how the knee stands to its foot at both ends of the clip. speed: metres a frame the ground runs back (gaits; the frames are then a loop, last = first)."""
        n = len(R); loop = speed != 0; m = n - 1 if loop else n; p = s.fk(R, root); want = {}
        sm = lambda x: gaussian_filter1d(x[:m], sig, axis=0, mode='wrap')[np.arange(n) % m] if loop else gaussian_filter1d(x, sig, axis=0, mode='nearest')
        for k, L in plan.items():
            F, O = s.ix[f'B_{k}_Foot'], s.ix[f'B_{k}_Toe0']; roll, yaw = s.foot(R, k); r0 = sm(roll); r0 = np.sign(r0) * (np.sqrt(r0 ** 2 + dead ** 2) - dead)      # a foot that is almost flat is flat
            for c in L if push[0] else ():                 # push-off: the heel comes up over the last frames, so the knee is bent before the foot leaves
                for o_ in range(-push[1], push[1] + 1): r0[(c[1] + o_) % m] += math.radians(push[0]) * (.5 + .5 * math.cos(math.pi * o_ / (push[1] + 1)))
            if s.cap:
                w_ = math.radians(6); cap = np.full(n, s.cap)
                for c in L:
                    for o_, d_ in enumerate(s.kick): cap[(c[1] - o_) % m] += math.radians(d_)      # kick: degrees on top for the last contact frame, the one before, ...: the heel goes on rising until the foot leaves
                r0 = cap - w_ * np.logaddexp(0, (cap - r0) / w_)      # the heel rises only so far while the toes stand: beyond that they would fold
            if loop: r0[-1] = r0[0]
            QF0, QT0 = R[:, F] @ s.BR[F].T, R[:, O] @ s.BR[O].T; a0, t0 = s.Bp[F], s.Bp[O]; heel = s.hl[k]; dA, dF, dT, hold, pin = np.zeros((n, 3)), np.zeros((n, 3)), np.zeros((n, 3)), np.zeros(n, bool), np.zeros(n, bool); seg = []      # hold: leave the path alone; pin: a real footprint
            for c in L:
                f0, f1, at = c[:3]; ids = np.arange(f0, f1 + 1); i = ids % m if loop else ids; t = ids.astype(float)
                if isinstance(at, str): hold[i] = True; seg.append((f0, f1, 0., i)); continue
                y = np.median(np.unwrap(yaw[i])) if not isinstance(at, tuple) else at[2]; Y = rz(y)[0]
                here = np.where((r0[i] >= 0)[:, None], p[i, O] - (Y @ (t0 * [0, 0, 1])), p[i, F] - np.einsum('nij,j->ni', Y @ s.rx(k, np.minimum(r0[i], 0)), a0 - heel) - Y @ ((heel - t0) * [1, 1, 0]))[:, :2] + [0, s.back]      # the donor's footprint in each frame
                g = np.c_[np.zeros(len(t)), speed * (t - t[0])]; xy = here - g; xy = np.array(at[:2]) if isinstance(at, tuple) else here[at - f0] if at is not None else np.median(xy, 0) * .5 + xy.mean(0) * .5
                A, QF, QT = s.stand(k, r0[i], np.full(len(i), y), xy + g); s.log[name, k, f0] = (round(float(xy[0]), 3), round(float(xy[1]), 3), round(math.degrees(y), 1)); dA[i] = A - p[i, F]; dF[i] = Ro.from_matrix(QF @ QF0[i].transpose(0, 2, 1)).as_rotvec(); dT[i] = Ro.from_matrix((QF.transpose(0, 2, 1) @ QT) @ (QF0[i].transpose(0, 2, 1) @ QT0[i]).transpose(0, 2, 1)).as_rotvec(); hold[i] = pin[i] = True; seg.append((f0, f1, c[3] if len(c) > 3 else 0., i))
            pair = [(seg[j], seg[(j + 1) % len(seg)]) for j in range(len(seg) if loop else len(seg) - 1)]
            for (f0, f1, h, i), (g0, g1, _, j) in pair:
                e = g0 + (m if loop and g0 <= f0 else 0); w = e - f1
                if w < 2: continue
                q = np.arange(f1 + 1, e); u = (q - f1) / w; x = q % m if loop else q; h00, h01 = 2 * u ** 3 - 3 * u ** 2 + 1, 3 * u ** 2 - 2 * u ** 3
                if loop and w > 14: h00, h01 = (1 - z_ * z_ * (3 - 2 * z_) for z_ in (np.clip((q - f1) / 12, 0, 1), np.clip((e - q) / 12, 0, 1)))      # a gait's corrections die out, the middle of the swing is the donor's
                if h:                                      # a step of our own: up, over and down, the heel leaves first; the donor's foot only slid here
                    v = np.clip((u - .12) / .76, 0, 1); v = v ** 3 * (10 - 15 * v + 6 * v * v); a_, b_ = (p[r[z_], F] + dA[r[z_]] for r, z_ in ((i, -1), (j, 0))); qa, qb = (Ro.from_rotvec(dF[r[z_]]).as_matrix() @ QF0[r[z_]] for r, z_ in ((i, -1), (j, 0)))
                    tip = math.radians(13) * np.sin(np.pi * np.clip(u / .8, 0, 1)) ** 2; ro = (Ro.from_rotvec(np.outer(v, Ro.from_matrix(qb @ qa.T).as_rotvec())).as_matrix() @ qa) @ s.rx(k, tip); b0 = np.clip(u / .35, 0, 1); b1 = np.clip((1 - u) / .35, 0, 1); lift = h * np.sin(np.pi * u) * np.sqrt(b0 * b0 * (3 - 2 * b0) * b1 * b1 * (3 - 2 * b1)); dA[x] = a_ + np.outer(v, b_ - a_) + np.outer(lift + .152 * np.sin(tip), [0, 0, 1.]) - p[x, F]; dF[x] = Ro.from_matrix(ro @ QF0[x].transpose(0, 2, 1)).as_rotvec(); rel = [Ro.from_matrix(Ro.from_rotvec(dT[r[z_]]).as_matrix() @ QF0[r[z_]].T @ QT0[r[z_]]).as_rotvec() for r, z_ in ((i, -1), (j, 0))]; toe = np.outer(1 - b0 * b0 * (3 - 2 * b0), rel[0]) + np.outer(1 - b1 * b1 * (3 - 2 * b1), rel[1]); dT[x] = Ro.from_matrix(Ro.from_rotvec(toe).as_matrix() @ (QF0[x].transpose(0, 2, 1) @ QT0[x]).transpose(0, 2, 1)).as_rotvec(); continue
                for d_ in (dA, dF, dT):
                    s0 = d_[i[-1]] - d_[i[-2]] if len(i) > 1 else 0 * d_[0]; s1 = d_[j[1]] - d_[j[0]] if len(j) > 1 else 0 * d_[0]; 
                    if d_ is dA: s0, s1 = s0 * [1, 1, 0], s1 * [1, 1, 0]      # it may land with some speed downwards, and must not be pulled below its path
                    d_[x] = np.outer(h00, d_[i[-1]]) + np.outer(h01, d_[j[0]]) + np.outer(near(q - f1, w, fade), s0) - np.outer(near(e - q, w, fade), s1)
            if loop:
                for d_ in (dA, dF, dT): d_[-1] = d_[0]
            if knee: a_ = s.side(R, root, k)[[0, -1]]
            A = p[:, F] + dA; QF = Ro.from_rotvec(dF).as_matrix() @ QF0; QT = QF @ Ro.from_rotvec(dT).as_matrix() @ (QF0.transpose(0, 2, 1) @ QT0); want[k] = [A, QF, QT, hold, pin, None]
            if knee: f_ = QF @ [0, -1., 0]; f_ = np.unwrap(np.arctan2(f_[:, 0], -f_[:, 1])); o_ = a_ - f_[[0, -1]]; want[k][5] = f_ + o_[0] + (o_[1] - o_[0]) * np.linspace(0, 1, n) + np.radians(knee[k]) * (1 if k == 'L' else -1)
        for _ in range(3):                                 # the pelvis sinks where a planted leg is too short
            need = np.zeros(n)
            for k, (A, QF, QT, hold, pin, side) in want.items():
                H = s.fk(R, root)[:, s.ix[f'B_{k}_Thigh']]; a = REACH * (np.linalg.norm(s.Bp[s.ix[f'B_{k}_Calf']] - s.Bp[s.ix[f'B_{k}_Thigh']]) + np.linalg.norm(s.Bp[s.ix[f'B_{k}_Foot']] - s.Bp[s.ix[f'B_{k}_Calf']])); flat = np.linalg.norm((A - H)[:, :2], axis=1); z = np.sqrt(np.maximum(a * a - flat ** 2, 0)); need = np.maximum(need, np.where(pin, H[:, 2] - A[:, 2] - z, 0))
            if need.max() < 1e-4: break
            q = maximum_filter1d(need[:m], 5, mode='wrap' if loop else 'nearest'); q = gaussian_filter1d(q, 1.2, mode='wrap' if loop else 'nearest'); root = root.copy(); root[:, 2] -= q[np.arange(n) % m] if loop else q; s.log[name, 'pelvis down mm'] = max(s.log.get((name, 'pelvis down mm'), 0), round(1000 * float(q.max()), 1))
        for _ in range(3):                                 # a swinging foot never dips into the floor
            Q = R
            for k, (A, QF, QT, hold, pin, side) in want.items():
                far = np.where(hold, 0., 1.); far = np.minimum(far, (np.minimum.reduce([np.where(np.roll(hold, z_) if loop else np.r_[np.repeat(hold[:1], max(z_, 0)), hold[max(-z_, 0):n - max(z_, 0)], np.repeat(hold[-1:], max(-z_, 0))], abs(z_) / 4, 1.) for z_ in range(-3, 4)]))); far = far * far * (3 - 2 * far)
                Q, over = s.ik(Q, root, k, A, QF, QT, far, side); s.log[name, k, 'too short mm'] = round(1000 * float(np.maximum(over, 0)[pin].max()), 1) if pin.any() else 0
            p = s.fk(Q, root); bad = 0
            for k, w_ in want.items():
                z = np.where(w_[3], 0, np.maximum(0, .003 - s.low(Q, p, k))); bad = max(bad, z.max())
                if z.max() > 5e-4: up = gaussian_filter1d(maximum_filter1d(z[:m], 3, mode='wrap' if loop else 'nearest'), 1., mode='wrap' if loop else 'nearest')[np.arange(n) % m]; w_[0][:, 2] += np.where(w_[3], 0, up)
            if bad < 5e-4: break
        if loop: Q[-1], root[-1] = Q[0], root[0]
        return Q, root
