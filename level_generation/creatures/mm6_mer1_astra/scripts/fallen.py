"""Final review 1, the clip Death: lower legs flat on the floor with the feet turned out, the skirt spread on the floor round the kneeling man and lying on his calves when he is down, the club in its ring until the belly goes down. Used by fixclips.py."""
import math
from motion import *
ix = {k: i for i, k in enumerate(names)}; nrm = lambda a: np.asarray(a, float) / np.linalg.norm(a); LT = {b: np.linalg.norm(pos[b + 'Calf'] - pos[b + 'Thigh']) for b in ('L_', 'R_')}; LC = {b: np.linalg.norm(pos[b + 'Foot'] - pos[b + 'Calf']) for b in ('L_', 'R_')}
KNEEL, LIE = (11, 20), (26, 35)
def frame_foot(s, flat):                                   # sole up, toes back and out; local -y = toes, -z = sole
    T = nrm([s * .46, .86, -.24]); n = np.array([-s * .42, -.10, .90]); n = nrm(n - T * (n @ T)); y, z = -T, -n; return np.stack([np.cross(y, z), y, z], 1)
def legs(D):
    for i, m in enumerate(D):
        f = float(i); wl = float(fade(f, *LIE))
        for s, b, t0 in ((-1, 'R_', 12), (1, 'L_', 16)):
            wk = float(fade(f, t0, t0 + 6))
            if wk <= 0: continue
            t, c, a, toe = (ix[b + k] for k in ('Thigh', 'Calf', 'Foot', 'Toe0')); hip, kn, an = (m[j, :3, 3].copy() for j in (t, c, a)); z = blend(112., 93., wl); dx = s * 26 + (0 - (hip[0] - s * 124)) * .0; dy = math.sqrt(max(1., LT[b] ** 2 - (hip[2] - z) ** 2 - dx ** 2)); k2 = blend(kn, np.array([hip[0] + dx, hip[1] + dy, z]), wl)
            d = np.array([s * blend(.05, .14, wl), 1., 0]); h = blend(104., 78., wl) - k2[2]; d = d / np.linalg.norm(d) * math.sqrt(LC[b] ** 2 - h * h) + [0, 0, h]; a2 = blend(an, k2 + d, wk)
            m[t, :3, :3] = axis(kn - hip, k2 - hip) @ m[t, :3, :3]; m[c, :3, :3] = axis(an - kn, a2 - k2) @ m[c, :3, :3]; R = turn(m[a, :3, :3], frame_foot(s, wl), wk); m[c, :3, 3] = k2; m[a, :3, 3] = a2; m[a, :3, :3] = R; m[toe, :3, :3] = R; m[toe, :3, 3] = a2 + R @ (pos[b + 'Toe0'] - pos[b + 'Foot'])
def lean(dv, a): ax = np.cross([0, 0, -1.], dv); return Rot.from_rotvec(np.radians(a) * nrm(ax)).as_matrix()      # turns the cloth's 'down' outwards by a
def cloth_down(D):
    P0 = D[22, ix['Pelvis'], :3, 3].copy()
    for i, m in enumerate(D):
        f = float(i); w, wl = float(fade(f, *KNEEL)), float(fade(f, *LIE)); p = m[ix['Pelvis'], :3, 3]
        if w <= 0: continue
        for k in range(12):
            dl = 2.2 * math.exp(-min(abs(k - 1), 12 - abs(k - 1)) ** 2 / 4.); w = float(fade(f, KNEEL[0] + dl, KNEEL[1] + dl)); up_ = float(fade(f, 13, 16.5) * fade(f, 24, 19.5)) * math.exp(-(k - 4.2) ** 2 / 2.2)      # the front left panels wait for the left knee
            a = k * pi / 6; sx, cb = sin(a), -cos(a); dv = np.array([sx, cb, 0]); back = float(smooth((cb + .1) / .9)); fr = float(smooth(-cb)); out = [[], []]
            calf = float(np.exp(-((abs(sx) - .5) / .26) ** 2)) * (cb > 0)      # the two panels that lie on the calves
            # on his knees
            r = [np.array([sx * 262, cb * 196 - 6, 0]) + [p[0], p[1], p[2] - 92], np.array([sx * 316, cb * (205 + 45 * back) - 4 + 14 * back, 178 + 62 * back]) + [p[0] * .5, 0, 0], np.array([sx * 372, cb * (258 + 62 * back) + 70 * calf - 8, 26 + 140 * calf + 74 * back * (1 - calf)])]; r[1] = r[1] + [22 * up_, 0, 120 * up_]; r[2] = r[2] + [40 * up_, 0, 225 * up_]; ro = [lean(dv, 12), lean(dv, 30 + 4 * back), lean(dv, 56 - 16 * back + 14 * calf)]
            # lying: front of the skirt below, back of it above
            top = (cb + 1) / 2; yy = [p[1] + 206, p[1] + 398, p[1] + 588]; q = [np.array([p[0] + sx * 268, yy[0], 22 + (p[2] + 120 - 22) * top]), np.array([p[0] * .6 + sx * 288, yy[1], 14 + 236 * top]), np.array([sx * 296 * (1 - .12 * back), yy[2] + 8 * cb, 12 + 150 * top * (.74 + .34 * calf) + 10 * calf])]; rl = [X(90 - 20 * top), X(90 - 24 * top), X(90 - 22 * top)]
            for l in range(3): j = ix[f'Skirt{k}_{l}']; m[j, :3, 3] = blend(m[j, :3, 3], blend(r[l], q[l], wl), w); m[j, :3, :3] = turn(m[j, :3, :3], turn(ro[l], rl[l], wl), w)
def knee(D):                                               # the left knee presses the cloth forward for a moment: the clearance step moves only the lower two joints of each panel
    for i, m in enumerate(D):
        q = float(fade(i, 10, 13.5) * fade(i, 20, 16.5))
        if q > 0:
            for k in range(12):
                g_ = q * math.exp(-min(abs(k - 1.2), 12 - abs(k - 1.2)) ** 2 / 1.4)
                for l, a in ((0, 34.), (1, 24.)): m[ix[f'Skirt{k}_{l}'], :3, 3] += np.array([.55, -.83, 0]) * a * g_
def belly(D, posed):
    """Stop C2: lying down the belly kept its bend forward while the chest bent back: 180 mm of cloth between them stood in 20 mm and hung out as a corner under the arm. It turns with the spine and is pushed up by the floor. The neck lies 52 mm higher, the collar closes over the nape."""
    n = len(D); wl = np.array([float(fade(i, 25, 34)) for i in range(n)]); b, s = ix['Belly'], ix['Spine']; tr = np.flatnonzero(lab == 'Doublet'); up = np.zeros(n)
    for i, m in enumerate(D):
        if wl[i] <= 0: continue
        R = turn(m[s, :3, :3], m[ix['Pelvis'], :3, :3], .3); m[b, :3, 3] = blend(m[b, :3, 3], m[s, :3, 3] + R @ (pos['Belly'] - pos['Spine']), wl[i]); m[b, :3, :3] = turn(m[b, :3, :3], R, wl[i]); up[i] = max(0, 2. - posed(m)[tr, 2].min())
    u2 = np.maximum(np.convolve(np.pad(up, 2, 'edge'), [.1, .2, .4, .2, .1], 'valid'), up); D[:, b, 2, 3] += u2; D[:, ix['Neck'], 2, 3] += 52 * np.array([float(fade(i, 29, 37)) for i in range(n)]); print('Death, belly pushed up by the floor at most mm', u2.max().round(1), 'at the end', u2[-1].round(1), 'lowest tunic', min(posed(m)[tr, 2].min() for m in D[30:]).round(1))
def upright(D, LP, stand_c):                               # the clip carried the club along with the falling pelvis; it hangs, so it turns back to the plumb line
    for i, m in enumerate(D[:29]):                         # only while it hangs: club() takes the lying pose from the last frame
        piv = (m[ix['Pelvis']] @ np.r_[LP - pos['Pelvis'], 1])[:3]; c = m[ix['Club']]; R = c[:3, :3].copy(); G_ = turn(R, stand_c, float(fade(i, 8, 16))); c[:3, 3] = piv + G_ @ R.T @ (c[:3, 3] - piv); c[:3, :3] = G_
def floor(D, posed, rob, Jr, Wr):                          # no cloth under the floor: the joints of a panel are raised by what their cloth lacks, smooth over the frames
    sk = [ix[f'Skirt{k}_{l}'] for k in range(12) for l in range(3)]; up = np.zeros((len(D), 36))
    for it in range(12):
        add = np.zeros_like(up)
        for i, m in enumerate(D):
            h = m.copy(); h[sk, 2, 3] += up[i]; z = 1.5 - posed(h)[rob, 2]; bad = z > 0
            if not bad.any(): continue
            for a, j in enumerate(sk): w = ((Jr == j) * Wr).sum(1); add[i, a] = max(0, (w * z)[bad].max(initial=0))
        if add.max() < .3: break
        up += np.maximum(add, np.array([np.convolve(np.pad(add[:, a], 2, 'edge'), [.1, .2, .4, .2, .1], 'valid') for a in range(36)]).T)
    for i, m in enumerate(D): m[sk, 2, 3] += up[i]
    print('Death, skirt raised from the floor by at most mm', up.max().round(1), 'left', add.max().round(1))
def club(D, B, LP, off=28, on=37):
    """In its ring until frame off, the head dragging on the floor; then it stays where it is, the grip falls beside him."""
    ci, pi_ = ix['Club'], ix['Pelvis']; end = D[-1, ci].copy(); used = 0; kn = 380.
    for i in range(off + 1):
        m = D[i]; piv = (m[pi_] @ np.r_[LP - pos['Pelvis'], 1])[:3]; R = m[ci, :3, :3].copy(); o = m[ci, :3, 3].copy(); dv = m[pi_, :3, :3] @ np.array([-.80, .60, 0]); dv = nrm(dv * [1, 1, 0]); ax = np.cross([0, 0, -1.], dv); a = 0.
        def put(a): r = Rot.from_rotvec(np.radians(a) * ax).as_matrix(); return r @ R, piv + r @ (o - piv)
        while a < 88:
            r, q = put(a)
            if (B @ r.T + q)[:, 2].min() >= 2.: break
            a += 1.
        D[i, ci, :3, :3], D[i, ci, :3, 3] = put(a); used = max(used, a)
    s, e = D[off, ci].copy(), end; head = s[:3, 3] + s[:3, 2] * kn; h0 = nrm(e[:3, 2] * [1, 1, 0]); want = nrm([-.10, .99, 0]); R1 = axis(h0, want) @ e[:3, :3]; h1 = np.array([min(head[0], -455.), head[1] + 10, 0]); o1 = h1 - R1[:, 2] * kn; o1[2] = e[2, 3]
    for i in range(off + 1, len(D)):
        u = float(np.clip((i - off) / (on - off), 0, 1)); g_ = u * u * (1.6 - .6 * u) if u < 1 else 1.; r = turn(s[:3, :3], R1, g_); hd = blend(head, h1 + [0, 0, o1[2] + R1[2, 2] * kn], float(smooth(min(1, u * 1.6)))); o = hd - r[:, 2] * kn; o[0] -= 112 * math.sin(pi * u) ** .8; lo = (B @ r.T + o)[:, 2].min(); o[2] += max(0, 1. - lo) if u < 1 else 1. * 0; D[i, ci, :3, :3] = r; D[i, ci, :3, 3] = o if u < 1 else o1
    print('Death, club tilted in the ring by at most deg', used, 'lies at', o1.round(), 'lowest', (B @ R1.T + o1)[:, 2].min().round(1))
