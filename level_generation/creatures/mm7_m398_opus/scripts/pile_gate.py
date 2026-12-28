"""pile_gate.py: Death and Dead as a heap of solid things. Per frame: does an arrow's shaft run through helmet, skull, jaw or an arm; how far feathers lie in the ground; does the loose right boot run through the breeches; how high the sword
arm's cuff and shoulder ball lie at the end; how much of the hilt is inside the sword hand while it leaves."""
import motion; from motion import *
c = np.load(P / 'work/clips.npz'); R, p = c['Death|R'], c['Death|p']; n = len(R); A = skin(R, p); PN = np.array(PARTS)[part]; dom = W.argmax(1); FN = PN[FC[:, 0]]; J = np.array(NM)[dom[FC[:, 0]]]
def cross(o, d, T):                                        # does the piece o -> o+d (m,3) hit the triangles T (k,3,3)
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; h = np.cross(d[:, None], e2[None]); a = (e1[None] * h).sum(2); a = np.where(abs(a) < 1e-14, 1e-14, a); s = o[:, None] - T[None, :, 0]; u = (s * h).sum(2) / a; q = np.cross(s, e1[None]); v = (q * d[:, None]).sum(2) / a; t = (q * e2[None]).sum(2) / a; return ((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < 1))
import json; ar = json.loads((P / 'work/arrows.json').read_text()); S1 = ix['B_Spine1']; GQ = np.load(P / 'work/frozen/geo_Arrows.npz'); pa = np.array([str(x) for x in np.load(P / 'work/frozen/props_Arrows.npz')['parts']])[GQ['part']]; bad = []
SW = np.load(P / 'work/frozen/geo_Sword.npz'); sv = np.c_[SW['v'][:, 0], SW['v'][:, 2], -SW['v'][:, 1]]; hilt = sv[SW['f']][(sv[SW['f']][:, :, 1] < .075).all(1)]
for nm, key, pre, dx in (('Arrows', 'high', 'High.', 0), ('ArrowsFlank', 'flank', 'Flank.', 1.)):
    q = ar[key]; at, dr, l = np.array(q['at']), unit(np.array(q['dir'])), q['length']; v_ = GQ['v'][np.unique(GQ['f'][np.array([x.startswith(pre) for x in pa])])] - [dx, 0, 0]; v_ = np.c_[v_[:, 0], v_[:, 2], -v_[:, 1]]; j = ix[nm]; hit = {}; low = []
    for i in range(n):
        M = R[i, S1] @ BR[S1].T; o = M @ (at + dr * .10 - Bp[S1]) + p[i, S1]; d = M @ dr * (l - .10); low.append((v_ @ R[i, j].T + p[i, j])[:, 2].min() * 1000); T = A[i][FC]; h = cross(o[None], d[None], T)[0]
        for who in ('B_Head', 'B_Jaw', 'B_Helmet', 'B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand', 'B_L_UpperArm', 'B_L_Forearm', 'B_L_Hand', 'B_R_Calf'):
            if (h & (J == who)).any(): hit.setdefault(who, []).append(i)
    low = np.array(low); print(nm, 'runs through', hit or 'nothing', '| lowest mm', low[::4].round().astype(int).tolist()); bad += [nm] * int(bool(hit) or low[9:].min() < -4)
E_ = np.concatenate([FC[:, [0, 1]], FC[:, [1, 2]]]); bk = np.isin(dom, [ix[x] for x in ('B_R_Calf', 'B_R_Foot', 'B_R_Toe0')]); E_ = E_[bk[E_].all(1)]; cl = np.char.startswith(FN.astype(str), 'Breeches') | np.char.startswith(FN.astype(str), 'Cloth'); print('cloth triangles', cl.sum()); b = [i for i in range(9, n) if cross(A[i][E_[:, 0]], A[i][E_[:, 1]] - A[i][E_[:, 0]], A[i][FC[cl]]).any()]; print('right shin or boot through the cloth in frames', b); bad += ['boot'] * int(bool(b))
hv = np.char.startswith(np.array(NM)[dom].astype(str), 'B_R_Hand') | np.char.startswith(np.array(NM)[dom].astype(str), 'B_R_Finger') | (np.array(NM)[dom] == 'B_R_Forearm'); T_ = FC[hv[FC].all(1)]; o = []
for i in range(6, 16): h = hilt @ R[i, ix['Sword']].T + p[i, ix['Sword']]; s = np.concatenate([h[:, [0, 1]], h[:, [1, 2]]]); o.append(int(cross(s[:, 0], s[:, 1] - s[:, 0], A[i][T_]).sum()))
print('cuts of hilt and hand, frames 6 to 15:', o); q = [round(A[-1][PN == x, 2].min() * 1000) for x in ('Bone.humerus.R', 'Cuff.plate.R', 'Rim.cuff.R') if (PN == x).any()]; print('at rest, lowest mm: upper arm bone and bracer of the sword arm', q, 'hand', round(A[-1][hv, 2].min() * 1000)); bl = {}
for i in range(11, n):      # the flying and the standing sword touches nobody
    M = R[i, ix['Sword']]; pts = np.array([[x, y, 0] for x in (-.02, 0, .02) for y in (-.09, .60)]) @ M.T + p[i, ix['Sword']]; h = cross(pts[::2], pts[1::2] - pts[::2], A[i][FC]).any(0)
    if h.any(): bl[i] = sorted(set(J[h].tolist()))
print('sword runs through', bl or 'nothing'); bad += ['sword'] * int(bool(bl)); top = {}
for s_ in 'LR':
    for x in ('Bone.humerus.', 'Cuff.plate.', 'Hand.plate.'): v = A[-1][PN == x + s_]; far_ = np.linalg.norm(v[:, None] - A[-1][np.char.startswith(PN.astype(str), 'Cuirass') | (PN == 'Breeches')][None, ::3], axis=2).min() * 1000; e_ = np.linalg.svd(v - v.mean(0))[2][0]; q_ = v @ e_; ends = [v[q_ < q_.min() + .02, 2].min(), v[q_ > q_.max() - .02, 2].min()]; top[x + s_] = round(max(ends) * 1000); bad += [x + s_] * int(max(ends) > .075 and far_ > 40)
print('higher end over the ground at rest mm:', top); print('PILE', 'FAIL' if bad else 'PASS', bad)
