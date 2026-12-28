"""The shot of the Claude round. Kept from Codex: length 54 frames, release on frame 33, the way of the arrow out of the quiver to the string, bow and anchor. New: the way of the
hand to the quiver and its pinch on the shaft, hips and knees, the living hold, the string arm that flies back and the kick of the bow after the release (sprite frame ag2).
attack.py -> 'Attack' in work/cr/clips.npz (the other clips are carried over from clips0.npz)."""
import json, sys
from reik import *
sys.path.insert(0, str(P / 'scripts')); import motion as m
from motion import keys, ss, rv, turn, fk, fingers, slerpR
from scipy.spatial.transform import Rotation as Ro, Slerp
HOOK = np.array([[18, 12, 20], [22, 62, 30], [20, 66, 30], [24, 64, 30], [46, 60, 30]], float); EASE = np.array([[4, 6, 8], [8, 14, 8], [12, 18, 10], [16, 22, 12], [20, 26, 14]], float); OPEN = np.array([[-6, 0, -4], [2, 6, 2], [0, 8, 4], [4, 10, 6], [8, 12, 6]], float); FLY = np.array([[2, 2, 0], [6, 16, 8], [10, 22, 12], [14, 26, 14], [18, 28, 14]], float)
HR, HL, BO, AR, NO = (ix[n] for n in ('B_R_Hand', 'B_L_Hand', 'Bow', 'Arrow', 'BowNock')); REL = 33; Q = json.load(open(P / 'work/cr/pinch.json')); PC, PB, PP = np.array(Q['curl']), np.array(Q['base']), np.array(Q['point']); D = np.radians
def hand(F, Pn): F = unit(np.array(F, float)); Pn = np.array(Pn, float); Pn = unit(Pn - (Pn @ F) * F); T = np.cross(F, Pn); return np.stack([-F, T, Pn], -1)
def slerpk(f, ks): t = np.array([k[0] for k in ks], float); return Slerp(t, Ro.from_matrix(np.array([k[1] for k in ks])))(np.clip(f, t[0], t[-1])).as_matrix()
HINGE = [(0, (.920, .280, -.290)), (1, (.945, .060, -.262)), (2, (0.954, -0.229, -0.195)), (3, (0.938, -0.297, -0.178)), (4, (0.916, -0.372, -0.153)), (5, (0.893, -0.439, -0.101)), (6, (0.857, -0.511, -0.066)), (7, (0.774, -0.629, -0.071)), (8, (0.556, -0.827, -0.077)), (9, (0.300, -0.953, -0.033)), (10, (-0.007, -0.998, 0.067)), (11, (-0.079, -0.996, 0.039)), (12, (-0.102, -0.994, -0.047)), (13, (-0.031, -0.973, -0.230)), (14, (0.037, -0.905, -0.423)), (15, (0.078, -0.794, -0.602)), (16, (0.095, -0.659, -0.746)), (17, (0.092, -0.517, -0.851)), (18, (0.160, -0.307, -0.938)), (19, (0.379, 0.034, -0.925)), (20, (0.518, 0.335, -0.787)), (21, (0.463, 0.381, -0.800)), (22, (0.313, 0.262, -0.913)), (23, (0.164, 0.135, -0.977)), (24, (0.042, 0.031, -0.999))]      # solved: least spin of the shoulder with the elbow kept near its natural side
def hinge(R, p, R0, sd, f):
    """the elbow is a hinge: the roll of both arm bones follows the plane of the arm (limb() alone keeps the roll of the old pose, up to 90 degrees off in a new one).
    The small roll of the stance fades out over the first and last frames"""
    i, j, h = (ix[f'B_{sd}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); w = unit(p[:, h] - p[:, i]); e = p[:, j] - p[:, i]; e = unit(e - (e * w).sum(1)[:, None] * w); n = unit(np.cross(w, e)); k = np.maximum(ss(4, 0, f), ss(48, 53, f))
    for q, c in ((i, j), (j, h)):
        x = unit(p[:, q] - p[:, c]); y = unit(n - (n * x).sum(1)[:, None] * x); z = np.cross(x, y); o = R[:, q][:, :, 1]; a = np.arctan2((o * z).sum(1), (o * y).sum(1)) * k; y = y * np.cos(a)[:, None] + z * np.sin(a)[:, None]; R[:, q] = np.stack([x, y, np.cross(x, y)], -1)
def make(c):
    R, p, s = (c['Attack|' + k].copy() for k in 'Rps'); n = len(R); f = np.arange(n, dtype=float); K = lambda *k: keys(f, k); R0, p0 = R.copy(), p.copy(); z = np.zeros(n)
    # 1. weight: she sinks into the knees, leans back for the arrow, forward into the nocking, sits on the rear leg while she draws, is let go forward
    g = np.c_[z, K((0, 0), (9, .018), (19, -.022), (27, .010), (32, .022), (33, .023), (36, -.016), (40, -.012), (53, 0)), K((0, 0), (5, -.026), (10, -.018), (18, -.046), (23, -.050), (30, -.040), (33, -.044), (35, -.030), (38.5, -.052), (45, -.026), (53, 0))]; root = p0[:, 0] + g
    hip = K((0, 0), (10, 3), (20, 2), (33, -5), (36.5, -10), (42, -5), (53, 0)); turn(R, 'B_Pelvis', rv(np.outer(D(hip), [0, 0, 1.])), False)
    # 2. chest: opens through the hold, breathes in, holds, lets half of it go; springs open at the release
    yaw = K((0, 0), (24, 0), (28, -1), (33, -4.5), (36, -10), (40, -7), (49, 0), (53, 0)); inh = K((0, 0), (22, 0), (28, 1.6), (30.5, 1.7), (33, 1.0), (36, -1.2), (42, 0), (53, 0)); side = unit(np.cross(R[:, ix['B_Spine1']] @ AX[ix['B_Spine1']].T @ [0, -1., 0], [0, 0, 1.])); q = rv(np.outer(D(yaw), [0, 0, 1.])); q = rv(side * D(inh)[:, None]) @ q
    hd = R[:, ix['B_Neck']].copy(), R[:, ix['B_Head']].copy(); turn(R, 'B_Spine1', q); turn(R, 'B_Spine', rv(np.outer(D(.35 * yaw), [0, 0, 1.])), False)
    turn(R, 'B_R_Clavicle', rv(np.outer(D(K((0, 0), (25, 0), (33, -8), (36, -13), (41, -6), (48, 0), (53, 0))), [0, 0, 1.]))); turn(R, 'B_L_Clavicle', rv(np.outer(D(K((0, 0), (24, 0), (33, -3), (36, 1), (42, 0), (53, 0))), [0, 0, 1.])))
    for k, h in zip(('B_Neck', 'B_Head'), hd): R[:, ix[k]] = h                               # the head stays on the target
    # 3. targets of the hands: everything rides on the hips; the string comes back another 11 mm in the hold; tremble of the drawn bow
    creep = K((0, 0), (28, 0), (32.6, .011), (33, .011), (34, 0), (53, 0)) * (f <= REL); amp = ss(25, 31, f) * (f <= REL) + (f > REL) * .0; tr = np.c_[.0007 * np.sin(2 * np.pi * 8.3 * f / 30) + .0004 * np.sin(2 * np.pi * 11.7 * f / 30 + 1), z, .0011 * np.sin(2 * np.pi * 9.1 * f / 30 + .6) + .0005 * np.sin(2 * np.pi * 12.6 * f / 30)] * amp[:, None]
    w = np.interp(f, [0, 34, 36, 39, 42, 46, 50, 53], [0, 34, 34.6, 35.6, 38.5, 44.5, 50, 53])                                       # the bow arm stays up a little longer
    at = lambda a: np.stack([np.interp(w, f, a[:, i]) for i in range(3)], 1); gw = g * (1 - ss(REL, 40, f))[:, None] + g * ss(REL, 40, f)[:, None]; LT = at(p0[:, HL]) + gw + tr + np.c_[z, z, K((0, 0), (33, 0), (37, .022), (42, .008), (47, 0), (53, 0))]; LRo = Slerp(f, Ro.from_matrix(R0[:, HL]))(w).as_matrix()
    kick = K((0, 0), (33, 0), (34, -4), (36.5, -25), (38.5, -29), (42, -4), (44, 11), (46, 15), (49, 6), (53, 0)); LR = rv(np.outer(D(kick), [1., 0, 0])) @ LRo; kids = [i for i in m.KIDS[HL]]; rel = {i: R0[:, HL].transpose(0, 2, 1) @ R0[:, i] for i in kids}; nk = np.einsum('nji,nj->ni', R0[:, BO], p0[:, NO] - p0[:, BO])
    # 4. the hand that takes the arrow
    ax = R0[:, AR][:, :, 2]; tail = p0[:, AR] - ax * (.386 * s)[:, None]; tail[:11] = p0[11, AR] - ax[11] * .386 * .5; ap = p0[:, AR] + g
    G_ = m.g; sh = (G_['parts'][m.part] == 'Arrows') | (G_['parts'][m.part] == 'Fletching'); vv = m.V[sh]; q5 = ix['B_Quiver']; Rq = R[:, q5]; Pq = fk(R, root)[:, q5]; loc5 = (vv - m.Bp[q5]) @ AX[q5]; up5 = AX[q5].T @ unit(np.array([-.55, 0, .83])); near = loc5[np.argsort(-(loc5 @ up5))[:40]]; wn = Pq[10] + near @ Rq[10].T; lead = near[np.argmin(np.linalg.norm(wn - (tail[11] + g[11]), axis=1))]; nockq = Pq + np.einsum('nij,j->ni', Rq, lead); lift = np.interp(f, [10, 11, 12, 13], [1, .72, .25, 0])[:, None]; print('visible nock against the old start of the arrow, mm', ((nockq[11] - tail[11] - g[11]) * 1000).round())
    sft = (nockq - tail - g) * lift; ap = ap + sft; pin = tail + ax * .006 + g + sft
    first = hand((.28, .93, -.10), (.42, -.10, -.90)); up = hand((-.16, .30, .94), (.80, -.52, .20)); S0 = R0[0, HR]
    RR = slerpk(f, [(0, S0), (3, hand((-.25, -.62, -.40), (.80, -.25, -.45))), (6, hand((-.10, .10, .99), (.86, -.50, .10))), (8, hand((.12, .72, .60), (.66, -.60, -.45))), (10, first), (11.5, first), (14, up), (16, slerpR(up[None], R0[16:17, HR], [.55])[0]), (18, R0[18, HR])]); k = f > 18; RR[k] = R0[k, HR]
    pt = np.einsum('nij,j->ni', RR, PP); RT = p0[:, HR] + g; grab = pin - pt; reach = np.c_[K((0, p0[0, HR, 0]), (3, -.365), (6, -.375), (8, -.365), (10, grab[10, 0])), K((0, p0[0, HR, 1]), (3, -.175), (6, -.170), (8, -.050), (10, grab[10, 1])), K((0, p0[0, HR, 2]), (3, 1.090), (6, 1.440), (8, 1.655), (10, grab[10, 2]))]
    RT = np.where((f < 10)[:, None], reach, RT); u = ss(16, 20, f)[:, None]; RT = np.where(((f >= 10) & (f <= 20))[:, None], grab * (1 - u) + (p0[:, HR] + g) * u, RT); RT[f <= REL] += (tr + np.c_[z, creep, z])[f <= REL]
    # 5. after the release: straight back along the line of the shot, over the shoulder's height, down behind the ribs, open palm at the hip
    a = RT[REL].copy(); e = p0[-1, HR]; ks = [(33, a), (34, a + [-.026, .055, -.010]), (35.5, a + [-.062, .125, -.034]), (37.5, a + [-.080, .162, -.100]), (40, a + [-.085, .120, -.245]), (43, [-.392, .082, 1.080]), (47, [-.352, .006, .975]), (53, e)]; fr = f >= REL; RT[fr] = np.c_[[K(*[(t, v[i]) for t, v in ks]) for i in range(3)]].T[fr]
    RR[fr] = slerpk(f, [(33, RR[33]), (34.5, hand((.02, -.94, .34), (.97, .04, .10))), (37, hand((-.22, -.72, .62), (.93, -.02, .25))), (40, hand((-.30, -.93, .06), (.88, -.25, -.40))), (43, hand((-.22, -.90, -.36), (.78, .02, -.62))), (47, hand((-.10, -.76, -.62), (.90, -.10, -.42))), (53, R0[-1, HR])])[fr]
    R[:, HR] = RR; cu = keys(f, [(0, EASE.ravel()), (4, OPEN.ravel()), (8, OPEN.ravel()), (10, PC.ravel()), (17, PC.ravel()), (20, HOOK.ravel()), (33, HOOK.ravel()), (34.6, OPEN.ravel()), (38, FLY.ravel()), (53, EASE.ravel())]).reshape(n, 5, 3); fingers(R, 'R', cu, PB, ss(8, 10, f) * ss(20, 17, f))
    R[:, HL] = LR
    for i in kids: R[:, i] = LR @ rel[i]
    p = fk(R, root)
    for i in (HR, HL): p[:, i] = RT if i == HR else LT
    # 6. elbows and knees
    el = lambda sd: p0[:, ix[f'B_{sd}_Forearm']] - .5 * (p0[:, ix[f'B_{sd}_UpperArm']] + p0[:, ix[f'B_{sd}_Hand']])
    poles = {'R': np.c_[K((0, -.1), (3, -.85), (6, -.85), (8, -.70), (10, -.55), (12, -.65), (15, -.75), (18, -.70), (22, -.80), (33, -.55), (35.5, -.35), (38, -.10), (42, -.10), (47, -.2), (53, -.1)), K((0, .9), (3, .55), (6, -.05), (8, -.45), (10, -.70), (12, -.55), (15, -.15), (18, .05), (22, .30), (33, .75), (35.5, .90), (38, .95), (42, .95), (47, .95), (53, .9)), K((0, .1), (3, .2), (6, -.35), (8, -.20), (10, .25), (12, .20), (15, .05), (18, .10), (22, .05), (33, -.03), (35.5, .10), (38, .05), (42, .2), (47, .15), (53, .1))], 'L': np.stack([np.interp(w, f, el('L')[:, i]) for i in range(3)], 1)}
    pr = unit(el('R')); wr = np.maximum(ss(19, 24, f) * ss(35, 33, f), np.maximum(ss(2, 0, f), ss(48, 53, f)))[:, None]; poles['R'] = unit(poles['R']) * (1 - wr) + pr * wr; over = {}
    # up to the nocking the elbow is led by its hinge: the bent arm swings forward and up in one plane, the shoulder does not spin
    hn = unit(np.c_[[K(*[(t, v[i]) for t, v in HINGE]) for i in range(3)]].T); wa = unit(p[:, HR] - p[:, ix['B_R_UpperArm']]); pn = np.cross(hn, wa); b_ = ss(26, 22, f)[:, None]; poles['R'] = unit(poles['R']) * (1 - b_) + unit(pn) * b_
    for sd in 'RL': i, j, h = (ix[f'B_{sd}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); po = m.steady(p[:, h] - p[:, i], poles[sd], .9); tgt = p[:, h].copy(); R_ = R[:, h].copy(); p[:, j] = p[:, i] + .5 * (tgt - p[:, i]) + po * .2; over[sd] = limb(R, p, sd, 'arm', .995); R[:, h] = R_; hinge(R, p, R0, sd, f)
    for sd in 'RL': c_ = [ix[f'B_{sd}_{x}'] for x in ('Thigh', 'Calf', 'Foot')]; p[:, c_[2]] = p0[:, c_[2]]; kn = p0[:, c_[1]] - .5 * (p0[:, c_[0]] + p0[:, c_[2]]); p[:, c_[1]] = .5 * (p[:, c_[0]] + p[:, c_[2]]) + kn; over['leg' + sd] = limb(R, p, sd, 'leg', .9985)
    r = helpers(R, p); pp = fk(R, root)
    pp[:, AR] = ap + tr + np.c_[z, creep, z]; R[:, AR] = R0[:, AR]; pp[f > REL, AR] = pp[REL, AR]; SR = ix['Socket_Arrow_Release']; pp[:, SR] = p0[:, SR] + (pp[REL, AR] - p0[REL, AR]); R[:, SR] = R0[:, SR]; pp[:, NO] = pp[:, BO] + np.einsum('nij,nj->ni', R[:, BO], nk); on = (f >= 20) & (f <= REL); pp[on, NO] = (p0[:, NO] + g + tr + np.c_[z, creep, z])[on]
    print('Attack out of reach mm', {k: round(1000 * float(v.max()), 1) for k, v in over.items()}, 'rolls', r); 
    # the arrow is as long as those in the quiver, so it comes out at full length instead of growing in the hand; its tail stays where it was
    s2 = np.where((f >= 11) & (f <= REL), 1., s); pp[:, AR] += R[:, AR][:, :, 2] * (.386 * (s2 - s))[:, None]; return {'R': R, 'p': pp, 's': s2}
if __name__ == '__main__':
    c = dict(np.load(P / 'work/cr/clips0.npz')); o = make(c); f0 = P / 'work/cr/clips.npz'; d = dict(c)
    for k, v in o.items(): d['Attack|' + k] = v
    np.savez(f0, **d); print('first and last frame against Standing, mm', [round(1000 * float(np.abs(o['p'][i] - c['Standing|p'][0])[[j for j in range(68) if j not in (AR, ix['Socket_Arrow_Release'])]].max()), 2) for i in (0, -1)])
