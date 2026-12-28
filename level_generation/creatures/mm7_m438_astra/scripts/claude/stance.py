"""stance.py <in.glb> <out.glb>: last step of the clips (review pass 1, points 13 to 15 and 9, 14).
Stance: the feet of every clip that starts in the stand go back, so the shins lean back as on the sprite; the left arm hangs closer to the body. Walk2: the hips give a little at the change of step. Death: the arm flings the club away, the left
knee stays up with the sole on the floor, the club lands and tips at once, nothing under the floor. Rope ends: clear of the thighs in the runs, laid on the cloth of the corpse. Only these joints change; lengths and all other clips stay."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import *
import motion as mo
from blow import patch, rx, ry, rz, ease, names, J, offset, cap_pose, unit, gf, Ro
from bvh import Tree
from scipy.ndimage import maximum_filter1d
src, dst = sys.argv[1:3]; BACK, ARM = .075, 6.5; TH, CA = .410, .429; body, club = mo.body, mo.club; par = mo.bind['parent']; cur = src
def load(c):
    g = G('', cur); t, m = g.world(c); M = np.stack([m[g.n[k]['name']] for k in g.j['skins'][0]['joints']], 1); r = C @ M[:, :, :3, :3] @ C.T; return M[:, :, :3, 3] @ C.T, r / np.linalg.norm(r, axis=2, keepdims=True)
def save(c, p, r):
    global cur
    for n in ('R_Calf', 'L_Calf', 'R_Foot', 'L_Foot', 'L_Hand'):
        j = J(n); e = np.linalg.norm(np.einsum('iba,ib->ia', r[:, par[j]], p[:, j] - p[:, par[j]]) - offset[j], axis=1)
        if e.max() > 1e-3: print('  joint off', c, n, 'frame', e.argmax(), 'mm', round(1000 * float(e.max()), 2))
    patch(cur, dst, c, p, r); cur = dst
def swing(a, b):
    a, b = unit(a), unit(b); x = np.cross(a, b); s = np.linalg.norm(x); return np.eye(3) if s < 1e-9 else Ro.from_rotvec(x / s * np.arctan2(s, a @ b)).as_matrix()
def two(o, t, a, b, pole):
    d = t - o; L = np.linalg.norm(d); L = min(L, a + b - .0025); u = unit(d); k = (a * a - b * b + L * L) / (2 * L); g = unit(pole - u * (pole @ u)); return o + u * k + g * np.sqrt(max(a * a - k * k, 0)), o + u * L
def set_leg(p, r, i, s, ft, foot=None, pole=None, keep=1.):
    """Foot to ft, the knee stays in its plane (or turns to pole). Rotations change by the smallest swing, so no twist comes in."""
    h, k, f, t = (J(s + '_' + n) for n in ('Thigh', 'Calf', 'Foot', 'Toe0')); a = p[i, h].copy(); b = a + r[i, h] @ offset[k]; c = b + r[i, k] @ offset[f]; u = unit(c - a); q = (b - a) - u * ((b - a) @ u) if pole is None else pole; q = q + .02 * (r[i, h] @ mo.bind['r'][h].T @ np.array([0, -1., 0])); kn, ft = two(a, ft, TH, CA, q)
    A = swing(b - a, kn - a) @ r[i, h]; B_ = swing(c - b, ft - kn) @ r[i, k]
    if pole is not None:                # carry the plane of the knee into both segments
        for n, (old, new) in enumerate((((b - a), (kn - a)), ((c - b), (ft - kn)))): pass
    r[i, h], r[i, k] = A, B_
    if foot is not None: r[i, f] = r[i, t] = foot
    kn = a + A @ (A.T @ (kn - a)); p[i, k], p[i, f] = kn, ft; p[i, t] = ft + r[i, f] @ offset[t]
def set_arm(p, r, i, hand):
    """Left hand to a place, elbow in its plane; hand, fingers and club turn with the forearm."""
    u, e, w, h = (J('L_' + n) for n in ('UpperArm', 'Forearm', 'ForearmTwist', 'Hand')); a, b, c = p[i, u].copy(), p[i, e].copy(), p[i, h].copy(); d = unit(c - a); q = (b - a) - d * ((b - a) @ d); el, ha = two(a, hand, np.linalg.norm(b - a), np.linalg.norm(c - b), q); A, B_ = swing(b - a, el - a), swing(c - b, ha - el)
    r[i, u] = A @ r[i, u]; r[i, e], r[i, w] = B_ @ r[i, e], B_ @ r[i, w]
    for j in [h] + ([J('Sword')] if i <= REL else []) + [k for k, n in enumerate(names) if n.startswith('L_Finger')]: r[i, j] = B_ @ r[i, j]; p[i, j] = ha + B_ @ (p[i, j] - c)
    p[i, e] = el; p[i, w] = el + B_ @ (p[i, w] - b)
REL = 9999
def caps(p, r, i): s, e = 'L', 1; r[i, J('L_Cap')], r[i, J('L_Deltoid')] = cap_pose(r[i, J('Spine2')], r[i, J('L_Clavicle')], r[i, J('L_UpperArm')], e); p[i, J('L_Cap')] = p[i, J('L_Deltoid')] = p[i, J('L_UpperArm')]
def closer(p, r, w, deg):
    """The whole left arm swings towards the hip about the shoulder (front view)."""
    ch = [J(n) for n in ('L_UpperArm', 'L_Forearm', 'L_ForearmTwist', 'L_Hand', 'Sword')] + [j for j, n in enumerate(names) if n.startswith('L_Finger')]
    for i in range(len(p)):
        if w[i] < 1e-6: continue
        a = p[i, J('L_UpperArm')].copy(); R = ry(deg * w[i]); R = R if (R @ np.array([.3, 0, -1.]))[0] < .3 else R.T; p[i, ch] = (p[i, ch] - a) @ R.T + a; r[i, ch] = R @ r[i, ch]; caps(p, r, i)
def closer_right(p, r, w, deg):
    """The torn arm as well: a little closer to the ribs, as on the sprite."""
    ch = [J(n) for n in names if n in ('R_UpperArm', 'R_Forearm', 'R_ForearmTwist', 'R_Hand') or n.startswith('R_Finger')]
    for i in range(len(p)):
        if w[i] < 1e-6: continue
        a = p[i, J('R_UpperArm')].copy(); R = ry(deg * w[i]); R = R if (R @ np.array([-.3, 0, -1.]))[0] > -.3 else R.T; p[i, ch] = (p[i, ch] - a) @ R.T + a; r[i, ch] = R @ r[i, ch]; r[i, J('R_Cap')], r[i, J('R_Deltoid')] = cap_pose(r[i, J('Spine2')], r[i, J('R_Clavicle')], r[i, J('R_UpperArm')], -1); p[i, J('R_Cap')] = p[i, J('R_Deltoid')] = p[i, J('R_UpperArm')]
def hang(p, r, w):
    """After the blow the torn arm swung up to shoulder height behind him; on the sprite it hangs. It goes most of the way back to the stand (relative to the chest)."""
    c, u = J('Spine2'), J('R_UpperArm'); ch = [J(n) for n in names if n in ('R_UpperArm', 'R_Forearm', 'R_ForearmTwist', 'R_Hand')]; q = r[0, c].T @ r[0, u]
    for i in range(len(p)):
        if w[i] < 1e-6: continue
        d = Ro.from_matrix(r[i, u].T @ r[i, c] @ q).as_rotvec() * w[i]; R = r[i, u] @ Ro.from_rotvec(d).as_matrix() @ r[i, u].T; a = p[i, u].copy(); p[i, ch] = (p[i, ch] - a) @ R.T + a; r[i, ch] = R @ r[i, ch]; r[i, J('R_Cap')], r[i, J('R_Deltoid')] = cap_pose(r[i, c], r[i, J('R_Clavicle')], r[i, u], -1)
CORD = {s: [J(f'Cord{s}_{i}') for i in range(3)] for s in (-1, 1)}
pt = body['part']; F_ = body['f'].astype(int); cloth_f = F_[np.isin(pt[F_], ['Seat', 'L trouser', 'R trouser', 'Rope']).all(1)]; Wd = np.zeros((len(body['v']), len(names))); [np.add.at(Wd, (np.arange(len(Wd)), body['j'][:, b].astype(int)), body['w'][:, b]) for b in range(4)]
def bend_cord(p, r, i, s, k, R):
    c = CORD[s]; o = p[i, c[k]].copy()
    for j in c[k:]: p[i, j] = o + R @ (p[i, j] - o); r[i, j] = R @ r[i, j]
def cord_v(p, r, i, s, k):
    ix = np.flatnonzero((pt == 'Knot') & (Wd[:, CORD[s]].argmax(1) == k) & (Wd[:, CORD[s]].sum(1) > .5)); m = r[i] @ mo.bind['r'].transpose(0, 2, 1); t = p[i] - np.einsum('ijk,ik->ij', m, mo.bind['p']); return np.einsum('nj,njk->nk', Wd[ix], np.einsum('jkl,nl->njk', m, body['v'][ix]) + t)
# ---- the stand and the clips that start in it
n_ = lambda f, n: 1 + 0. * f
W8 = dict(Standing=n_, Fidget=n_, Attack=lambda f, n: 1 - ease(f, 0, 5) * ease(f, n, n - 9), Hit=lambda f, n: 1 - ease(f, 0, 4) * ease(f, n, n - 6), Death=lambda f, n: 1 - ease(f, 0, 6))
def fk(p, r):
    for j in range(1, len(names)): p[:, j] = p[:, par[j]] + np.einsum('iab,b->ia', r[:, par[j]], offset[j])
    for s, e in (('L', 1), ('R', -1)):
        a, b, u = J(s + '_Cap'), J(s + '_Deltoid'), J(s + '_UpperArm'); p[:, a] = p[:, b] = p[:, u]
        for i in range(len(p)): r[i, a], r[i, b] = cap_pose(r[i, J('Spine2')], r[i, J(s + '_Clavicle')], r[i, u], e)
def soften(p, r, k, kh, kp, kz):
    """Hit: the depth of the backward bend, one number for trunk, neck, and for the way of the hips back and down (first pass .60, second review: as deep as nb0). The turn of hips, trunk and head away from the stand is scaled, the arms keep their place at the chest, the hips stay over the feet; the feet stay where they were."""
    ft = {s: p[:, J(s + '_Foot')].copy() for s in 'LR'}; o = r.copy(); T = [J(n) for n in ('Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head')]
    def anc(j):
        while j not in T and j != par[j] and j: j = par[j]
        return j
    legs = [j for j, n in enumerate(names) if n[2:] in ('Thigh', 'Calf', 'Foot', 'Toe0')]
    for j in T: d = Ro.from_matrix(o[:, j] @ o[0, j].T).as_rotvec() * (kh if names[j] == 'Head' else (k + kh) / 2 if names[j] == 'Neck' else k); r[:, j] = Ro.from_rotvec(d).as_matrix() @ o[0, j]
    for j in range(len(names)):
        if j not in T and j not in legs: a = anc(j); r[:, j] = r[:, a] @ o[:, a].transpose(0, 2, 1) @ o[:, j]
    d = p[:, 0] - p[0, 0]; p[:, 0] = p[0, 0] + d * [k, kp, kz]; fk(p, r)
    for i in range(len(p)):
        for s in 'LR': set_leg(p, r, i, s, ft[s][i])
    y = r[:, J('Head')] @ r[0, J('Head')].T @ np.array([0, -1., 0]); print('Hit: face up at most', round(float(np.degrees(np.arcsin(y[:, 2])).max()), 1), 'deg; chest back', round(float(np.degrees(np.arccos(np.clip((r[:, J('Spine2')] @ r[0, J('Spine2')].T)[:, 2, 2], -1, 1))).max()), 1), 'deg; hips to ankles', round(1000 * float((p[:, 0, 1] - (ft['L'] + ft['R'])[:, 1] / 2).min())), 'mm')
for c, wf in W8.items():
    p, r = load(c); f = np.arange(len(p), dtype=float)
    if c == 'Hit': soften(p, r, 1.10, 1.02, 1.05, 1.45)
    if c == 'Attack':       # wind-up as on the sprite (ab): knees a little straighter, below also the hand higher and less far behind him
        up = [j for j, n in enumerate(names) if n[2:] not in ('Calf', 'Foot', 'Toe0')]; ft = {s_: p[:, J(s_ + '_Foot')].copy() for s_ in 'LR'}; dz = .030 * ease(f, 2, 7) * ease(f, 16, 12); p[:, up, 2] += dz[:, None]
        for i in range(len(p)):
            for q in 'LR': set_leg(p, r, i, q, ft[q][i])
    s = np.ones(len(p)) if c != 'Death' else 1 - ease(f, 15, 26); kn0 = p[:, [J('L_Calf'), J('R_Calf')]].copy()
    for i in range(len(p)):
        for q in 'LR': set_leg(p, r, i, q, p[i, J(q + '_Foot')] + [0, BACK * s[i], 0])
    closer(p, r, wf(f, len(p) - 1), ARM); closer_right(p, r, wf(f, len(p) - 1), 5.)
    if c == 'Attack':
        for i in range(len(p)):
            b_ = np.exp(-((i - 8.8) / 2.5) ** 2)
            if b_ > .01: set_arm(p, r, i, p[i, J('L_Hand')] + b_ * np.array([0, -.15, .20])); caps(p, r, i)
        hang(p, r, .75 * ease(f, 17, 24))
    if c == 'Death':
        REL = 11; i_ = np.arange(len(p)); old = p[:, J('L_Hand')].copy(); fl = np.interp(f, [0, 7, 8, 9, 10, 11, 12, 13, 14, 16, 20, 60], [0, 0, .02, .015, -.03, -.08, -.145, -.185, -.19, -.14, 0, 0]); fl = gf(fl, .6)
        for i in range(8, 21): set_arm(p, r, i, old[i] + [0, fl[i], -.55 * fl[i]]); caps(p, r, i)
        # left leg: from frame 26 on the knee stays up, the foot is set down flat and carries it
        q0, r0 = p[28].copy(), r[28].copy(); ti = J('L_Thigh')
        sole = body['v'][np.isin(pt, ['L heel', 'L foot', 'L toes'])] - mo.bind['p'][J('L_Foot')]; flat = rz(16.); tz = -(sole @ flat.T)[:, 2].min() + .001
        for i in range(25, len(p)):
            k = min(i, 28); w = ease(i, 25, 33); lg = [J('L_' + n) for n in ('Thigh', 'Calf', 'Foot', 'Toe0')]
            if i > 28: p[i, lg] = q0[lg] + (p[i, 0] - q0[0]); r[i, lg] = r0[lg]
            a, b, d = p[i, lg[0]], p[i, lg[1]], p[i, lg[2]]; tg = d * (1 - w) + np.array([.235, -.165, tz + max(0, .0)]) * w; u = unit(d - a); po = unit((b - a) - u * ((b - a) @ u)); po = unit(po * (1 - w) + unit(np.array([.22, -.10, 1.])) * w); fr = r[i, lg[2]]; fr = fr @ Ro.from_rotvec(Ro.from_matrix(fr.T @ flat).as_rotvec() * w).as_matrix(); set_leg(p, r, i, 'L', tg, fr, po)
        # right leg: the heel is drawn in as he comes to rest, the knee leans outward and up
        rl = [J('R_' + n) for n in ('Thigh', 'Calf', 'Foot', 'Toe0')]; hp = p[-1, rl[0]].copy(); an0 = p[-1, rl[2]].copy(); dr = unit((an0 - hp) * [1, 1, 0]); heel_ = np.isin(pt, ['R heel', 'R foot', 'R toes']); hv = body['v'][heel_] - mo.bind['p'][rl[2]]; sd_ = unit(np.cross([0, 0, 1.], dr)); sd_ = sd_ * np.sign(sd_[0]) * -1
        ft0 = r[-1, rl[2]].copy(); u0 = unit(p[-1, rl[2]] - p[-1, rl[1]]); po1 = unit(np.array([0, 0, 1.]) + 1.25 * sd_); tg1 = hp + dr * .695 + sd_ * .01; kn1, _ = two(hp, np.r_[tg1[:2], .075], TH, CA, po1); u1 = unit(np.r_[tg1[:2], .075] - kn1); fr1 = swing(u0, u1) @ ft0; toe = fr1 @ mo.bind['r'][rl[2]].T @ np.array([0, -1., 0]); ax_ = unit(np.cross(toe, [0, 0, 1.])); best_ = min(np.arange(-60, 61, 2.), key=lambda a: abs(np.degrees(np.arcsin(np.clip((Ro.from_rotvec(ax_ * np.radians(a)).as_matrix() @ toe)[2], -1, 1))) - 34) + .01 * abs(a)); fr1 = Ro.from_rotvec(ax_ * np.radians(best_)).as_matrix() @ fr1; fz = -(hv @ fr1.T)[:, 2].min() + .001; tg1 = np.r_[tg1[:2], fz]
        for i in range(20, len(p)):
            w = ease(i, 21, 33); a, b, d = p[i, rl[0]].copy(), p[i, rl[1]].copy(), p[i, rl[2]].copy(); u = unit(d - a); po = unit((b - a) - u * ((b - a) @ u) + 1e-4 * po1); po = unit(po * (1 - w) + po1 * w); fr = r[i, rl[2]]; fr = fr @ Ro.from_rotvec(Ro.from_matrix(fr.T @ fr1).as_rotvec() * w).as_matrix(); set_leg(p, r, i, 'R', d * (1 - w) + (tg1 + (a - hp) * [1, 1, 0]) * w, fr, po)
        # club: thrown, tumbles, lands and tips over at once
        j = J('Sword'); o = r[REL, j].copy(); cm = np.array([0, -.072, 0.]); org = p[REL, j] + o @ cm; held = lambda i: p[i, j] + r[i, j] @ cm; vh = (held(REL) - held(REL - 2)) * 15; wh = Ro.from_matrix(r[REL, j] @ r[REL - 2, j].T).as_rotvec() * 15; print('held club before the release: speed (m/s)', vh.round(2), 'turn (deg/s)', np.degrees(wh).round()); sp_ = np.array([np.clip(vh[0], .12, .55), np.clip(vh[1], -.9, -.35), np.clip(vh[2], .55, 1.7)]); end = rz(-103.) @ rx(180.); V_ = club['v']; lowz = lambda R: (V_ @ R.T)[:, 2]
        best = min(np.arange(-14, 14.1, .25), key=lambda a: abs(np.ptp([lowz(end @ rx(a))[V_[:, 1] < -.12].min(), lowz(end @ rx(a))[V_[:, 1] > .06].min()]))); end = end @ rx(best); hit = None
        def spin(t):          # starts with the turn it had in the hand and goes over into the tumble in 0.15 s
            R = np.eye(3); n = max(int(round(t * 240)), 1); wt = np.radians([-250., 0, -130.])
            for q in range(n): u = ease(q / 240., 0, .15); R = Ro.from_rotvec((wh * (1 - u) + wt * u) * t / n).as_matrix() @ R
            return R
        for i in range(REL + 1, len(p)):
            t = (i - REL) / 30
            if hit is None:
                R = spin(t) @ o; q = org + sp_ * t - 4.905 * t * t * np.array([0, 0, 1.]) - R @ cm; lo = lowz(R).min() + q[2]
                if lo < 0: hit = i; land = R; q[2] -= lo; at = q + R @ cm
            if hit is not None: t = (i - hit) / 30; u = 1 - max(0, 1 - t / .20) ** 2.2; R = land @ Ro.from_rotvec(Ro.from_matrix(land.T @ end).as_rotvec() * u).as_matrix(); q = at + np.array([.05, -.05, 0]) * (1 - np.exp(-6 * t)) - R @ cm; q[2] = -lowz(R).min() + .001
            p[i, j], r[i, j] = q, R
        print('club released at', org.round(2), 'at rest', p[-1, j].round(2), 'left foot', p[-1, J('L_Foot')].round(2), 'lands on frame', hit, 'rest tilt', best)
        # nothing under the floor, and every heavy part rests on it: seat first, then trunk, head and both arms settle down on their own joints (one lift for all left him floating on the stump)
        low = lambda i, sel: mo.skin(p[i], r[i])[sel, 2].min(); has = lambda *n: np.isin(pt, n); LEGS = has('Seat', 'R trouser', 'L trouser', 'R heel', 'Knee', 'Shreds', 'Ankle', 'Shins'); nz = [k for k in range(len(names)) if k != j]; kids = lambda n: [k for k in range(len(names)) if k != j and any(x == J(n) for x in line(k))]
        def line(k):
            while k >= 0 and k != par[k]: yield k; k = par[k]
            yield k
        lz = np.array([low(i, LEGS) for i in range(len(p))]); up = np.where(i_ >= 30, .001 - lz, np.maximum(0, .0005 - lz)); up = np.where(i_ >= 34, up, np.maximum(gf(up, 1., mode='nearest'), up)); p[:, nz, 2] += up[:, None]
        def turn(i, ks, a, d, g): ax = unit(np.cross(d, [0, 0, 1.])); R = Ro.from_rotvec(ax * np.radians(g)).as_matrix(); p[i, ks] = (p[i, ks] - a) @ R.T + a; r[i, ks] = R @ r[i, ks]
        def settle(i, ks, piv, end, sel, lo, hi):
            """Angle about a level axis through the joint that brings the lowest point of sel to 1 mm; positive = up."""
            p0, r0_ = p[i].copy(), r[i].copy(); x, y = lo, hi
            for _ in range(11):
                m = (x + y) / 2; p[i], r[i] = p0, r0_; turn(i, ks, p0[J(piv)], p0[J(end)] - p0[J(piv)], m)
                if low(i, sel) > .001: y = m
                else: x = m
            p[i], r[i] = p0, r0_; return y
        for nm, piv, end, sel, lo, hi in (('trunk', 'Spine', 'Neck', has('Torso'), -7, 7), ('head', 'Neck', 'Head', has('Skull', 'Band'), -22, 22), ('R', 'R_UpperArm', 'R_Forearm', has('R arm', 'Stump'), -25, 25), ('L', 'L_UpperArm', 'L_Hand', has('L arm', 'Palm', 'Thumb', 'Digit1', 'Digit2', 'Digit3', 'Digit4'), -25, 25), ('L forearm', 'L_Forearm', 'L_Hand', has('Palm', 'Thumb', 'Digit1', 'Digit2', 'Digit3', 'Digit4'), -35, 35), ('L hand', 'L_Hand', 'L_Finger2', has('Digit1', 'Digit2', 'Digit3', 'Digit4'), -40, 40)):
            if nm == 'L forearm':        # the hand turns about the forearm until the knuckles lie level
                k_ = len(p) - 1; h_ = J('L_Hand'); ks_ = kids('L_Hand'); u_ = unit(p[k_, h_] - p[k_, J('L_Forearm')]); v_ = p[k_, J('L_Finger4')] - p[k_, J('L_Finger1')]; best = min(range(-90, 91), key=lambda a: abs((Ro.from_rotvec(u_ * np.radians(a)).as_matrix() @ v_)[2]) + 1e-5 * abs(a)); print('  corpse: hand rolls', best, 'deg')
                for i in range(17, len(p)):
                    w = ease(i, 19, 31); u_ = unit(p[i, h_] - p[i, J('L_Forearm')]); R = Ro.from_rotvec(u_ * np.radians(best * w)).as_matrix(); R2 = Ro.from_rotvec(u_ * np.radians(best * w * .5)).as_matrix(); a = p[i, h_].copy(); r[i, J('L_ForearmTwist')] = R2 @ r[i, J('L_ForearmTwist')]; p[i, ks_] = (p[i, ks_] - a) @ R.T + a; r[i, ks_] = R @ r[i, ks_]
            ks = kids(piv) if nm != 'head' else kids('Neck'); g_ = np.zeros(len(p)); last = settle(len(p) - 1, ks, piv, end, sel, lo, hi)
            for i in range(17, len(p)): need = settle(i, ks, piv, end, sel, lo, hi); w = ease(i, 19, 31); g_[i] = last if i >= 34 else max(w * last, need) if low(i, sel) < .02 else w * last
            g_[17:34] = gf(g_, 1.2, mode='nearest')[17:34]
            for i in range(17, len(p)):
                turn(i, ks, p[i, J(piv)].copy(), p[i, J(end)] - p[i, J(piv)], g_[i])
                for sd, e_ in (('L', 1), ('R', -1)): r[i, J(sd + '_Cap')], r[i, J(sd + '_Deltoid')] = cap_pose(r[i, J('Spine2')], r[i, J(sd + '_Clavicle')], r[i, J(sd + '_UpperArm')], e_); p[i, J(sd + '_Cap')] = p[i, J(sd + '_Deltoid')] = p[i, J(sd + '_UpperArm')]
            print('  corpse:', nm, 'settles by', round(float(last), 1), 'deg')
        for i in range(33, len(p)): set_leg(p, r, i, 'L', np.r_[p[i, J('L_Foot'), :2], tz], flat); set_leg(p, r, i, 'R', np.r_[p[i, rl[2], :2], fz], fr1)
        lz = np.array([mo.skin(p[i], r[i])[:, 2].min() for i in range(len(p))]); print('lowest point (mm)', (1000 * lz).round(1).tolist())
        # rope ends lie down on the cloth
        k_ = len(p) - 1; ang = {}; A_ = mo.skin(p[k_], r[k_]); T_ = Tree(A_, cloth_f); p2, r2 = p.copy(), r.copy(); ax = r[k_, 0][:, 0]
        def lay(p2, r2, i, s_, k, T_, need, grid):
            """Best small turn of one link: near the cloth, not in it. grid = [(pitch, yaw)] in degrees."""
            b_ = None; n_ = r2[i, 0][:, 1]
            for a, y_ in grid:
                R = Ro.from_rotvec(r2[i, 0][:, 0] * np.radians(a)).as_matrix() @ Ro.from_rotvec(n_ * np.radians(y_)).as_matrix(); c = CORD[s_]; o_ = p2[i, c[k]]; dd = T_.signed(o_ + (cv0[k] - o_) @ R.T, .3); sc = need(dd, a, y_); b_ = min(b_ or (1e9, 0, 0, 0), (sc, a, y_, float(dd.min())))
            bend_cord(p2, r2, i, s_, k, Ro.from_rotvec(r2[i, 0][:, 0] * np.radians(b_[1])).as_matrix() @ Ro.from_rotvec(n_ * np.radians(b_[2])).as_matrix()); return b_
        for s_ in (-1, 1):
            rel = []
            for k in range(3): cv0 = {k: cord_v(p2, r2, k_, s_, k)}; b_ = lay(p2, r2, k_, s_, k, T_, lambda dd, a, y_: np.abs(dd - .003).mean() + 8 * max(0, .001 - dd.min()) + 2e-5 * abs(a) + 6e-5 * abs(y_), [(a, y_) for a in np.arange(-110, 111, 5.) for y_ in (-40, -25, -12, 0, 12, 25, 40)]); rel.append((round(b_[1]), b_[2], round(1000 * b_[3], 1), round(1000 * float(np.median(T_.signed(cord_v(p2, r2, k_, s_, k), .3))), 1)))
            print('rope end', s_, 'turn, yaw (deg), least and middle gap (mm)', rel); fin = [r[k_, 0].T @ r2[k_, c_] for c_ in CORD[s_]]
            for i in range(18, len(p)):
                w = ease(i, 18, 32)
                for k, c_ in enumerate(CORD[s_]): cu = r[i, 0].T @ r[i, c_]; r[i, c_] = r[i, 0] @ cu @ Ro.from_rotvec(Ro.from_matrix(cu.T @ fin[k]).as_rotvec() * w).as_matrix(); p[i, c_] = p[i, par[c_]] + r[i, par[c_]] @ offset[c_]
        FALL = range(13, 34); gap0 = None
        for turn_ in range(8):          # some rounds: lift, smooth over the frames, look again
            lift = np.zeros((len(p), 2, 3)); gaps = np.full(len(p), .1)
            for i in FALL:
                T_ = Tree(mo.skin(p[i], r[i]), cloth_f); p3, r3 = p.copy(), r.copy(); gaps[i] = min(T_.signed(cord_v(p, r, i, s_, k), .3).min() for s_ in (-1, 1) for k in (1, 2))
                if gaps[i] > .0015: continue
                for b, s_ in enumerate((-1, 1)):
                    for k in range(3): cv0 = {k: cord_v(p3, r3, i, s_, k)}; lift[i, b, k] = lay(p3, r3, i, s_, k, T_, lambda dd, a, y_: 9 * max(0, (.005 if k else -.004) - dd.min()) + 1e-4 * abs(a), [(-a, 0.) for a in np.arange(-60, 151, 5.)])[1]
            gap0 = gaps.copy() if gap0 is None else gap0
            if gaps[13:34].min() > -.002: break
            lift[33:] = 0; big = np.where(np.abs(np.roll(lift, 1, 0)) > np.abs(lift), np.roll(lift, 1, 0), lift); big = np.where(np.abs(np.roll(lift, -1, 0)) > np.abs(big), np.roll(lift, -1, 0), big); lift = gf(big, .8 if turn_ < 2 else .45, axis=0, mode="nearest") if turn_ < 5 else lift; lift[32:] = 0
            for i in FALL:
                for b, s_ in enumerate((-1, 1)):
                    for k in range(3): bend_cord(p, r, i, s_, k, Ro.from_rotvec(r[i, 0][:, 0] * np.radians(lift[i, b, k])).as_matrix())
        print('rope ends in the fall, least gap to the cloth (mm), frames 13 to 33: before', (1000 * gap0[13:34]).round().astype(int).tolist(), 'after', (1000 * gaps[13:34]).round().astype(int).tolist())
        dead = (np.repeat(p[-1:], 31, 0), np.repeat(r[-1:], 31, 0))
    k = p[0]; print(f'{c:9s} ankle behind hip {1000 * (k[J("L_Foot"), 1] - k[0, 1]):.0f} mm, knee moved {1000 * np.linalg.norm(p[0, J("L_Calf")] - kn0[0, 0]):.0f} mm, hand out {1000 * k[J("L_Hand"), 0]:.0f} mm'); save(c, p, r)
save('Dead', *dead)
# ---- step change of the walk
def per(a, s): return gf(a, s, mode='wrap')
REL = 9999
for c in ('Walk2', 'Walking'):
    p, r = load(c); n = len(p) - 1; T = 1.2; t = np.arange(n + 1) / n * T; dip = .011 * sum(np.exp(-((np.mod(t - q + T / 2, T) - T / 2) / .042) ** 2) for q in (.305, .905)); ft = {s: p[:, J(s + '_Foot')].copy() for s in 'LR'}; ka = lambda: [np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i', unit(p[:, J(s + '_Thigh')] - p[:, J(s + '_Calf')]), unit(p[:, J(s + '_Foot')] - p[:, J(s + '_Calf')])), -1, 1))) for s in 'LR']; k0 = ka(); skip = [J(s + '_' + q) for s in 'LR' for q in ('Foot', 'Toe0')]; mv = [k for k in range(len(names)) if k not in skip]; p[:, mv, 2] -= dip[:, None]
    for i in range(n + 1):
        for s in 'LR': set_leg(p, r, i, s, ft[s][i])
    k1 = ka(); print(c, 'fastest knee, deg per 1/120 s: before', [round(float(np.abs(np.diff(a)).max()), 1) for a in k0], 'after', [round(float(np.abs(np.diff(a)).max()), 1) for a in k1]); save(c, p, r)
# ---- the arm with the club rises later and stays up while the torn leg takes the weight (we2, wf2)
ARMCH = [J(n) for n in ('L_UpperArm', 'L_Forearm', 'L_ForearmTwist', 'L_Hand', 'Sword')] + [j for j, n in enumerate(names) if n.startswith('L_Finger')]; tip_ = club['v'][club['v'][:, 1] < -.24].mean(0)
REL = 9999
for c in ('Walk2', 'Walking'):
    p, r = load(c); n = len(p) - 1; t = np.arange(n + 1) / n * 1.2; tipz = lambda: (p[:, J('Sword')] + r[:, J('Sword')] @ tip_)[:, 2]; z0 = tipz(); jaw = J('Spine2'); loc = {k: r[0, par[k]].T @ (p[0, k] - p[0, par[k]]) for k in ARMCH}
    KN = np.array([[0, 1.02], [.15, 1.16], [.30, 1.30], [.45, 1.42], [.60, 1.49], [.75, 1.66], [.87, 1.84], [.98, 1.885], [1.08, 1.915], [1.2, 2.22]]); from scipy.interpolate import PchipInterpolator as Pch; tt = np.r_[KN[:-1, 0] - 1.2, KN[:-1, 0], KN[:-1, 0] + 1.2]; ss_ = np.r_[KN[:-1, 1] - 1.2, KN[:-1, 1], KN[:-1, 1] + 1.2]; src_t = np.mod(gf(Pch(tt, ss_)(t[:-1]) - t[:-1], 3, mode='wrap') + t[:-1], 1.2); x = src_t / 1.2 * n; i0 = np.floor(x).astype(int) % n; a = x - np.floor(x); rel = r[:, [jaw]].transpose(0, 1, 3, 2) @ r[:, ARMCH]; new = np.zeros_like(rel)
    for q in range(len(ARMCH)): A_, B_ = rel[i0, q], rel[(i0 + 1) % n, q]; new[:-1, q] = A_ @ Ro.from_rotvec(Ro.from_matrix(A_.transpose(0, 2, 1) @ B_).as_rotvec() * a[:, None]).as_matrix()
    new[-1] = new[0]; r[:, ARMCH] = r[:, [jaw]] @ new; sw = p[:, J('Sword')] - 0; ks = sorted(ARMCH)
    for k in ks: p[:, k] = p[:, par[k]] + np.einsum('iab,b->ia', r[:, par[k]], loc[k])
    up_ = np.where(t < 1.2, np.exp(-((np.mod(t - .97 + .6, 1.2) - .6) / .17) ** 4), 0)
    up_[-1] = up_[0]
    for i in range(n + 1): set_arm(p, r, i, p[i, J('L_Hand')] + up_[i] * np.array([0, -.03, .09])); caps(p, r, i)
    for i in range(n + 1):          # and the wrist lifts the club a little
        h_ = J('L_Hand'); g_ = J('Sword'); ks_ = [h_, g_] + [j for j, q in enumerate(names) if q.startswith('L_Finger')]; d_ = r[i, g_] @ tip_; ax_ = unit(np.cross(d_, [0, 0, 1.])); R = Ro.from_rotvec(ax_ * np.radians(16 * up_[i])).as_matrix(); o_ = p[i, h_].copy(); p[i, ks_] = (p[i, ks_] - o_) @ R.T + o_; r[i, ks_] = R @ r[i, ks_]
    p[-1], r[-1] = p[0], r[0]; z1 = tipz(); pick = [int(q / 1.2 * n) for q in (0, .15, .30, .45, .60, .683, .75, .9, 1.033, 1.1)]; print(c, 'tip of the club (m) at 0 .15 .30 .45 .60 .683 .75 .90 1.033 1.10: before', z0[pick].round(2).tolist(), 'after', z1[pick].round(2).tolist(), 'fastest', round(float(np.linalg.norm(np.diff(p[:, J('L_Hand')], axis=0), axis=1).max() * n / 1.2), 2), 'm/s'); save(c, p, r)
# ---- rope ends out of the thighs
for c in ('Walk2', 'Walking', 'Jog', 'Running', 'Sprint'):
    p, r = load(c); n = len(p) - 1; need = np.zeros((n, 2)); was = np.zeros((n, 2))
    for i in range(0, n, 2):
        T_ = Tree(mo.skin(p[i], r[i]), cloth_f); ax = r[i, 0][:, 0]
        for b, s in enumerate((-1, 1)):
            low = lambda q: min(T_.signed(cord_v(*q, i, s, k), .2).min() for k in (1, 2)); was[i, b] = low((p, r))
            for a in np.arange(0, 131, 5.):
                p3, r3 = p.copy()[:], r.copy(); R = Ro.from_rotvec(-ax * np.radians(a)).as_matrix(); bend_cord(p3, r3, i, s, 0, R)
                if low((p3, r3)) > .004: break
            need[i, b] = a
    need[1::2] = np.maximum(need[0::2], np.roll(need[0::2], -1, 0)); m = np.stack([per(maximum_filter1d(need[:, b], 11, mode='wrap'), 2.4) for b in (0, 1)], 1); m = np.vstack([m, m[:1]]); after = []
    for i in range(n + 1):
        ax = r[i, 0][:, 0]
        for b, s in enumerate((-1, 1)): bend_cord(p, r, i, s, 0, Ro.from_rotvec(-ax * np.radians(m[i, b])).as_matrix())
        if i % 4 == 0: T_ = Tree(mo.skin(p[i], r[i]), cloth_f); after.append(min(T_.signed(cord_v(p, r, i, s, k), .2).min() for s in (-1, 1) for k in (1, 2)))
    p[-1], r[-1] = p[0], r[0]; print(c, 'rope end to cloth, least (mm): before', round(1000 * was[::2].min(), 1), 'after', round(1000 * min(after), 1), 'largest turn', round(m.max())); save(c, p, r)
