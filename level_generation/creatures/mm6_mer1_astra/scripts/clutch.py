"""Final review 2, point 1: the gesture of Death as in the sprite. Hands meet at the belly (mer1deb0), lie on the chest one above the other, chin up (mer1dec0), open while the knees touch down, face still up (mer1ded0),
the right palm is held out (mer1dee0), then he folds into the old landing. Only frames 0 to 30 of trunk, head and arms; the way of the pelvis, the legs and all from frame 31 on stay. Used by fixclips.py before the legs and the skirt are solved."""
from motion import *
from near import Tree
import newbones
ix = {k: i for i, k in enumerate(names)}; nrm = lambda a: np.asarray(a, float) / np.linalg.norm(a); BP = np.array(list(pos.values())); OUT = (24.5, 30.5)
def posed(m): h = m.copy(); h[:, :3, 3] -= np.einsum('iab,ib->ia', h[:, :3, :3], BP); return skin(h)
# chest: turn to his left (+), tilt to his left side (+), bow forward (+)
CHEST = [(0, 0, 0, 0), (3, 1, 0, 5), (6, 2, 1, 7), (9, 3, 2, 4), (12, 1, 3, 0), (15, -2, 3, -3), (18, -4, 0, -5), (20, -5, -3, -4), (23, -4, -5, 1), (26, -3, -3, 8), (31, 0, 0, 14)]
HEAD = [(0, 0, 0, 0), (3, 2, 0, 5), (6, 3, 2, 1), (9, 1, 5, -9), (12, -4, 8, -15), (15, -6, 7, -15), (18, -8, -2, -15), (20, -9, -7, -13), (23, -5, -5, -7), (26, 0, -2, -1), (31, 0, 0, 12)]
PELV = [(0, 1.), (4, .7), (10, .35), (20, .35), (24, .6), (28, 1.), (60, 1.)]
eul = lambda y, r, p: Z(y) @ Y(r) @ X(p)
def hand_local(side, i, j, curl, fan): s = 1 if side == 'L' else -1; return newbones.rv((i - 1.5) * fan if j == 0 else 0, [1, 0, 0]) @ newbones.rv(s * curl[j], [0, 1, 0])
def rot_of(d, n, side):                                    # fingers along d, palm facing n
    z = -nrm(d); x = nrm(n) * (1 if side == 'R' else -1); x = nrm(x - z * (x @ z)); return np.stack([x, np.cross(z, x), z], 1)
def trunk(D):
    J0 = D.copy()
    for i, m in enumerate(D):
        f = float(i); w = 1 - float(fade(f, *OUT))
        if w <= 0 or i == 0: continue
        o = J0[i]; pel = o[ix['Pelvis'], :3, 3]; pR0 = o[ix['Pelvis'], :3, :3]; pR = turn(I, pR0, float(curve(f, *PELV)[0])); T = pR @ pR0.T
        for k in ['Satchel', 'BeltEnd', 'Club', 'Loop'] + [k for k in names if k.startswith('Skirt')]: j = ix[k]; m[j, :3, 3] = pel + T @ (o[j, :3, 3] - pel); m[j, :3, :3] = T @ o[j, :3, :3]
        m[ix['Pelvis'], :3, :3] = pR; r = turn(o[ix['Spine2'], :3, :3], eul(*curve(f, *CHEST)), w)
        for k, a in (('Spine', .28), ('Spine1', .81), ('Spine2', 1.)): q = ix[par[k]]; m[ix[k], :3, 3] = m[q, :3, 3] + m[q, :3, :3] @ (pos[k] - pos[par[k]]); m[ix[k], :3, :3] = turn(pR, r, a)
        hd = turn(o[ix['Head'], :3, :3], eul(*curve(f, *HEAD)), w); nk = turn(r, hd, .5); m[ix['Neck'], :3, 3] = m[ix['Spine2'], :3, 3] + r @ (pos['Neck'] - pos['Spine2']); m[ix['Neck'], :3, :3] = nk; p = m[ix['Neck'], :3, 3] + nk @ (pos['Head'] - pos['Neck']); m[ix['Head'], :3, 3] = p; m[ix['Head'], :3, :3] = hd; m[ix['Cheeks'], :3, 3] = p + hd @ (pos['Cheeks'] - pos['Head']); m[ix['Cheeks'], :3, :3] = hd
        b = ix['Belly']; off = pos['Belly'] - pos['Pelvis']; jig = o[b, :3, 3] - pel - o[b, :3, :3] @ off; br = turn(turn(pR, r, .5), o[b, :3, :3], 1 - w); m[b, :3, 3] = pel + br @ off + jig; m[b, :3, :3] = br
        for s in ('L_', 'R_'):                             # the hips turned a little: legs on the same feet
            t, c, ft = (ix[s + k] for k in ('Thigh', 'Calf', 'Foot')); h0, k0, a0 = (o[j, :3, 3] for j in (t, c, ft)); h1 = pel + T @ (h0 - pel); a_, c_ = np.linalg.norm(k0 - h0), np.linalg.norm(a0 - k0); L = np.linalg.norm(a0 - h1); h2 = a0 + (h1 - a0) * min(1, (a_ + c_ - .5) / L); k1 = hinge(h2, a_, c_, a0, nrm(k0 - (h0 + a0) / 2)); m[t, :3, 3] = h2; m[t, :3, :3] = axis(k0 - h0, k1 - h2) @ o[t, :3, :3]; m[c, :3, 3] = k1; m[c, :3, :3] = axis(a0 - k0, a0 - k1) @ o[c, :3, :3]
    return J0
FLAT, LOOSE, OPEN = (5, 7, 4), (10, 15, 9), (3, 4, 3)
# arms, all in the frame of the chest (origin Spine2). ('on', x, z, fingers, turn of the fingers down the front, lift): palm on the coat. ('at', wrist, fingers, palm): free
KEYS = {'R': [(4.8, 'at', (-215, -325, -170), (.62, -.45, -.64), (.55, .80, .0), LOOSE), (8.3, 'on', (-20, -150), (1, 0, .10), FLAT), (11., 'on', (48, -72), (1, 0, .20), FLAT), (15.2, 'on', (42, -78), (1, 0, .16), FLAT), (17.6, 'at', (-215, -345, -130), (.42, -.80, -.25), (.35, .15, -.92), LOOSE), (20.2, 'at', (-330, -330, -70), (.18, -.96, -.02), (.25, -.12, -.96), LOOSE), (22.8, 'at', (-285, -375, 75), (.12, -.25, .96), (.10, -.99, -.10), OPEN), (25.6, 'at', (-270, -420, 95), (.10, -.42, .90), (.05, -.95, -.32), OPEN), (30.5, 'at', (-300, -480, 40), (.10, -.80, .55), (.0, -.75, -.66), OPEN)],
        'L': [(4.8, 'at', (235, -325, -180), (-.62, -.45, -.64), (-.55, .80, .0), LOOSE), (8.6, 'on', (0, -60), (-1, 0, -.04), FLAT), (11.4, 'on', (-34, 30), (-1, 0, -.02), FLAT), (15.6, 'on', (-26, 24), (-1, 0, -.02), FLAT), (18.6, 'at', (130, -330, -190), (-.86, -.36, -.36), (-.30, .92, -.22), LOOSE), (21., 'at', (225, -350, -240), (-.60, -.42, -.68), (-.55, .72, -.40), LOOSE), (25., 'at', (310, -315, -350), (-.22, -.42, -.88), (-.80, .58, -.10), LOOSE), (30.5, 'at', (320, -270, -400), (-.1, -.42, -.9), (-.9, .4, .0), LOOSE)]}
POLE = {'R': [(0, -.95, .62, .10), (7, -1, -.10, -.30), (12, -1, -.18, -.22), (16, -1, -.10, -.35), (20, -.9, .15, -.55), (24, -.75, .0, -.70), (31, -.8, .1, -.6)], 'L': [(0, .95, .62, .10), (7, 1, -.10, -.30), (12, 1, -.18, -.12), (16, 1, -.10, -.35), (20, 1, .20, -.30), (31, 1, .3, -.1)]}
tf = F[np.isin(lab[F[:, 0]], ['Doublet', 'Belt', 'Robe', 'Binding'])]; OWN = {s: np.flatnonzero(lab == s + '_Palm') for s in 'RL'}
wn = np.array(names)[J[np.arange(len(V)), W.argmax(1)]]
def hand_pts(s, H, R, curl, fan, skel):                    # points of one hand for wrist H, rotation R
    m = skel.copy(); set_hand(m, s, H, R, curl, fan); return m
def set_hand(m, s, H, R, curl, fan, thumb=None):
    h = ix[s + '_Hand']; m[h, :3, 3] = H; m[h, :3, :3] = R
    for a in range(4):
        pk = s + '_Hand'
        for j in range(3): k = f'{s}_Finger{a}{j}'; q = m[ix[pk]]; m[ix[k], :3, 3] = q[:3, 3] + q[:3, :3] @ (pos[k] - pos[pk]); m[ix[k], :3, :3] = q[:3, :3] @ hand_local(s, a, j, curl, fan); pk = k
    pk = s + '_Hand'
    for j in range(3): k = f'{s}_Thumb{j}'; q = m[ix[pk]]; m[ix[k], :3, 3] = q[:3, 3] + q[:3, :3] @ (pos[k] - pos[pk]); m[ix[k], :3, :3] = q[:3, :3] @ thumb[j]; pk = k
def arms(D, J0, stand):
    n = 31; lenU = {s: np.linalg.norm(pos[s + '_Forearm'] - pos[s + '_UpperArm']) for s in 'RL'}; lenF = {s: np.linalg.norm(pos[s + '_Hand'] - pos[s + '_Forearm']) for s in 'RL'}; rep = {}
    TH = {s: [stand[ix[f'{s}_Hand' if j == 0 else f'{s}_Thumb{j - 1}'], :3, :3].T @ stand[ix[f'{s}_Thumb{j}'], :3, :3] for j in range(3)] for s in 'RL'}
    ch = ix['Spine2']
    for s in 'RL':
        T_, PW, RQ, CU = [0.], [], [], [np.array(LOOSE, float) * .9]; m = D[0]; C0 = m[ch]; PW.append(C0[:3, :3].T @ (m[ix[s + '_Hand'], :3, 3] - C0[:3, 3])); RQ.append(C0[:3, :3].T @ m[ix[s + '_Hand'], :3, :3]); tr_ = {}
        for key in KEYS[s]:
            f = key[0]; i = int(round(f)); m = D[min(i, 30)]; C0 = m[ch]; cR, cp = C0[:3, :3], C0[:3, 3]
            if key[1] == 'at': PW.append(np.array(key[2], float)); RQ.append(rot_of(key[3], key[4], s)); T_.append(f); CU.append(np.array(key[5], float)); continue
            if i not in tr_: tr_[i] = Tree(posed(m) * .001, tf)
            t = tr_[i]; x, z = key[2]; g = np.array([(x + a, z + b) for a in (-40, -20, 0, 20, 40) for b in (-30, 0, 30)], float); o = cp + (cR @ np.c_[g[:, 0], np.full(len(g), -500), g[:, 1]].T).T; dist, fi, _ = t.ray(o * .001, cR @ np.array([0, 1., 0])); hit = o + dist[:, None] * 1000 * (cR @ np.array([0, 1., 0])); ok = np.isfinite(dist); nn = nrm(t.fn[fi[ok]].mean(0)); c = hit[ok].mean(0); d = cR @ np.array(key[3], float); d = nrm(d - nn * (d @ nn)); axd = np.cross(nn, d); best = None
            for tilt in range(0, 40, 2):                   # fingers lean into the coat: the thick cuff needs room at the wrist
                dv = Rot.from_rotvec(np.radians(-tilt) * nrm(np.cross(d, nn)) * 1.).as_matrix() @ d; dv = dv if dv @ nn <= 1e-9 else Rot.from_rotvec(np.radians(tilt) * nrm(np.cross(d, nn))).as_matrix() @ d; R = rot_of(dv, -nrm(nn - dv * (nn @ dv)), s); H = c - dv * 92 + nn * 60
                for _ in range(5): q = m.copy(); set_hand(q, s, H, R, key[4], 1.5, TH[s]); w = posed(q)[OWN[s]] * .001; hp = np.char.startswith(wn[OWN[s]], s + '_Finger') | np.char.startswith(wn[OWN[s]], s + '_Hand'); sd = t.signed(w[hp]) * 1000; H = H - nn * (sd.min() - 1.5)
                room = float(t.signed(H[None] * .001)[0] * 1000); best = (tilt, H, R, room)
                if room > 50: break
            PW.append(cR.T @ (best[1] - cp)); RQ.append(cR.T @ best[2]); T_.append(f); CU.append(np.array(key[4], float)); print(f'   {s} hand on the coat at {f}: tilt {best[0]}, wrist off the coat {best[3]:.0f} mm')
        T_ = np.array(T_); fr = np.arange(n, dtype=float); PP = PchipInterpolator(T_, np.array(PW))(np.clip(fr, 0, T_[-1])); q = Rot.from_matrix(np.array(RQ)).as_quat(); [q.__setitem__(a, -q[a]) for a in range(1, len(q)) if q[a] @ q[a - 1] < 0]; QQ = PchipInterpolator(T_, q)(np.clip(fr, 0, T_[-1])); RR = Rot.from_quat(QQ / np.linalg.norm(QQ, axis=1)[:, None]).as_matrix(); CC = PchipInterpolator(T_, np.array(CU))(np.clip(fr, 0, T_[-1])); push = np.zeros((n, 3)); need = np.zeros(n)
        def put(i, extra):
            f = float(i); m = D[i]; o = J0[i]; w = (1 - float(fade(f, *OUT))) * float(fade(f, 0, 2.5)); C0 = m[ch]; cR, cp = C0[:3, :3], C0[:3, 3]; S = cp + cR @ (pos[s + '_UpperArm'] - pos['Spine2']); H = cp + cR @ PP[i] + extra; R = cR @ RR[i]; po = cR @ nrm(curve(f, *POLE[s])); oS, oE, oH = (o[ix[f'{s}_{k}'], :3, 3] for k in ('UpperArm', 'Forearm', 'Hand')); u = nrm(oH - oS); op = nrm((oE - oS) - u * ((oE - oS) @ u)); fw = 1 - float(fade(f, *OUT)); S2 = blend(oS, S, fw); H2 = blend(oH, H, w); po = nrm(blend(op, po, w)); L = np.linalg.norm(H2 - S2); H2 = S2 + (H2 - S2) * min(1, (lenU[s] + lenF[s] - 4) / L); E = hinge(S2, lenU[s], lenF[s], H2, po)
            um = axis(oE - oS, E - S2) @ o[ix[s + '_UpperArm'], :3, :3]; fm = axis(um @ (pos[s + '_Hand'] - pos[s + '_Forearm']), H2 - E) @ um; hm = turn(o[ix[s + '_Hand'], :3, :3], R, w); d = nrm(H2 - E); tw = Rot.from_matrix(hm @ fm.T).as_rotvec(); q = m.copy()
            for k in ('UpperArmRoll', 'Elbow', 'ForearmRoll', 'ForearmMid'): q[ix[f'{s}_{k}'], :3, 3] = E; q[ix[f'{s}_{k}'], :3, :3] = fm
            q[ix[s + '_UpperArm'], :3, 3] = S2; q[ix[s + '_UpperArm'], :3, :3] = um; q[ix[s + '_Forearm'], :3, 3] = E; q[ix[s + '_Forearm'], :3, :3] = fm; q[ix[s + '_ForearmTwist'], :3, 3] = (E + H2) / 2; q[ix[s + '_ForearmTwist'], :3, :3] = Rot.from_rotvec(d * (d @ tw) * .78).as_matrix() @ fm
            ol = [o[ix[f'{s}_Hand' if j == 0 else f'{s}_Thumb{j - 1}'], :3, :3].T @ o[ix[f'{s}_Thumb{j}'], :3, :3] for j in range(3)]; set_hand(q, s, H2, hm, CC[i], 1.5, [turn(a, b, w) for a, b in zip(ol, TH[s])])
            if w < 1:
                for a in range(4):
                    pk = s + '_Hand'
                    for j in range(3): k = f'{s}_Finger{a}{j}'; lo = o[ix[pk], :3, :3].T @ o[ix[k], :3, :3]; ln = q[ix[pk], :3, :3].T @ q[ix[k], :3, :3]; q[ix[k], :3, 3] = q[ix[pk], :3, 3] + q[ix[pk], :3, :3] @ (pos[k] - pos[pk]); q[ix[k], :3, :3] = q[ix[pk], :3, :3] @ turn(lo, ln, w); pk = k
            c = ix[s + '_Clavicle']; q[c, :3, :3] = cR; q[c, :3, 3] = cp + cR @ (pos[s + '_Clavicle'] - pos['Spine2']); return q
        pal = OWN[s]
        for it in range(6):                                # hand and cuff out of the coat, smoothed over time
            add = np.zeros((n, 3))
            for i in range(1, n):
                q = put(i, push[i]); w = posed(q) * .001; t = Tree(w, tf); d, _, _, _, nv = t.near(w[pal]); sd = t.signed(w[pal]) * 1000; sd = np.where(np.abs(sd) > 70, 70, sd); a = int(sd.argmin()); need[i] = sd[a]
                if sd[a] < 1.5: add[i] = nrm(nv[a]) * (1.5 - sd[a])
            if need[1:].min() > 1.: break
            push += np.where(np.linalg.norm(add, axis=1)[:, None] > 0, add, 0) + .5 * (gaussian_filter1d(add, 1., axis=0) - add) * (np.linalg.norm(add, axis=1)[:, None] == 0)
        for i in range(1, n):
            D[i] = put(i, push[i])
        rep[s] = need.round(1).tolist()
    rolled = D[:32].copy(); sleeve_roll(rolled)
    for i in range(1, 31):
        w = 1 - float(fade(float(i), *OUT))
        for s in ('L_', 'R_'):
            for k in ('UpperArmRoll', 'Elbow', 'ForearmRoll', 'ForearmMid'): D[i, ix[s + k], :3, :3] = turn(J0[i, ix[s + k], :3, :3] if w < .02 else rolled[i, ix[s + k], :3, :3], rolled[i, ix[s + k], :3, :3], 1.)
    return rep
def hand_turn(M, s, R, keep=False):                        # hand of side s with its fingers turned to R (frames x 3 x 3) about the wrist; the twist of the forearm and the sleeve follow
    h = ix[s + '_Hand']; own = [h] + [ix[k] for k in names if k.startswith((s + '_Finger', s + '_Thumb'))]; old = M.copy(); ch_ = np.degrees(np.linalg.norm(Rot.from_matrix(np.einsum('fab,fcb->fac', R, M[:, h, :3, :3])).as_rotvec(), axis=1))
    for i, m in enumerate(M):
        q = R[i] @ m[h, :3, :3].T; p = m[h, :3, 3].copy()
        for j in own: m[j, :3, 3] = p + q @ (m[j, :3, 3] - p); m[j, :3, :3] = q @ m[j, :3, :3]
        e = m[ix[s + '_Forearm'], :3, 3]; fm = m[ix[s + '_Forearm'], :3, :3]; d = nrm(p - e); tw = Rot.from_matrix(m[h, :3, :3] @ fm.T).as_rotvec(); m[ix[s + '_ForearmTwist'], :3, :3] = Rot.from_rotvec(d * (d @ tw) * .78).as_matrix() @ fm
    r = M.copy(); sleeve_roll(r); r0 = old.copy(); sleeve_roll(r0); w = np.clip(ch_ / 6, 0, 1)
    for k in ('UpperArmRoll', 'Elbow', 'ForearmRoll', 'ForearmMid'):
        j = ix[f'{s}_{k}']
        for i in range(len(M)): M[i, j, :3, :3] = (r[i, j, :3, :3] @ r0[i, j, :3, :3].T) @ old[i, j, :3, :3] if w[i] < 1e-9 else turn(old[i, j, :3, :3], r[i, j, :3, :3], w[i])
    return round(float(ch_.max()), 1)
def palms_out(M, deg, w=None):                             # point 4: at rest the hands hung edge on to the viewer, four fingers behind one another. The palms turn towards him; a hand that does something keeps its pose
    n = len(M); w = np.ones(n) if w is None else w; H0 = {s: M[0, ix['Spine2'], :3, :3].T @ (M[0, ix[s + '_Hand'], :3, 3] - M[0, ix['Spine2'], :3, 3]) for s in 'RL'}; r = []
    for s in 'RL':
        k = 1 if s == 'R' else -1; h = ix[s + '_Hand']; R = np.stack([m[h, :3, :3] @ Z(-k * deg * float(w[i][s] if isinstance(w[i], dict) else w[i])) for i, m in enumerate(M)]); r.append(hand_turn(M, s, R))
    return r
def warding(M):                                            # point 19: in Hit his left hand showed its back. As in mer1wib0 to wie0: palm down, then palm to the viewer with the wrist bent back, then down again
    s = 'L'; h = ix['L_Hand']; n = len(M); K_ = [(0, None), (2.2, ((.10, -.72, -.55), (-.62, -.10, -.75))), (4.2, ((-.12, -.85, .22), (.05, -.30, -.93))), (6.2, ((-.10, -.50, .86), (.12, -.86, -.50))), (10.5, ((-.08, -.50, .86), (.12, -.86, -.50))), (13., ((-.10, -.88, .30), (.05, -.35, -.90))), (16.5, ((.08, -.72, -.62), (-.60, -.05, -.78))), (21, None), (n - 1, None)]
    q = Rot.from_matrix(np.stack([M[min(int(round(f)), n - 1), h, :3, :3] if a is None else rot_of(np.array(a[0]), np.array(a[1]), s) for f, a in K_])).as_quat(); [q.__setitem__(a, -q[a]) for a in range(1, len(q)) if q[a] @ q[a - 1] < 0]; Q = PchipInterpolator([f for f, _ in K_], q)(np.arange(n)); Q /= np.linalg.norm(Q, axis=1)[:, None]; R = Rot.from_quat(Q).as_matrix(); R[21:] = M[21:, h, :3, :3]; return hand_turn(M, s, R)
