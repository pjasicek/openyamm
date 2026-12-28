"""look_range.py [clip ...] [step=2]: the head turned over the WHOLE range of the look (yaw -35..35 by 5, pitch -8 -4 0 10 20; neck and head share it as in the engine) in every clip that is played with it: visible air (mm) between head, teeth, whiskers and the sword, and between head and either arm. After review panel 1 (P1): the limits alone missed the blade in the snout at 15 to 25 degrees. After panel 2 (T2): also either upper arm with its shoulder cap (fur and cloth). FAIL under 6 mm for the head, under 2 mm for whiskers."""
import sys
from motion import *
from scipy.spatial import cKDTree
ARG = [a for a in sys.argv[1:] if '=' not in a]; STEP = int(dict(a.split('=') for a in sys.argv[1:] if '=' in a).get('step', 1)); NEED, NEEDW = 6., 2.; c = dict(np.load(P / 'work/clips.npz')); PNV = np.array(PARTS)[part]; own = W.argmax(1); G_ = np.array([[1 - i - j, i, j] for i in np.linspace(0, 1, 5) for j in np.linspace(0, 1, 5) if i + j <= 1.001])
def cloud(v, f, h=.005):                                   # points all over a surface, about h apart
    o = []
    for t in v[f]: n = int(np.clip(np.ceil(max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[0]), np.linalg.norm(t[2] - t[1])) / h), 1, 40)); i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1)); k = i + j <= n; w = np.stack([n - i[k] - j[k], i[k], j[k]], 1) / n; o.append(w @ t)
    return np.vstack(o)
from nb import load as part_, tris
SV = np.vstack([cloud(np.asarray(q.lv, float), tris(q.lf)[0]) for q in (part_(n) for n in ('SwBlade', 'SwGrip', 'SwCollar', 'SwPommel'))]); ST = cKDTree(SV)
HJ = [ix[x] for x in ('B_Head', 'B_Jaw', 'B_L_Ear', 'B_R_Ear')]; hf = FC[np.isin(own[FC], HJ).all(1)]; hf = hf[~np.isin(PNV[hf[:, 0]], ['Vest'])]; hu, hi = np.unique(hf, return_inverse=True); hi = hi.reshape(-1, 3); HB = np.einsum('kc,fcx->fkx', G_, V[hu][hi]).reshape(-1, 3); HWt = np.einsum('kc,fcj->fkj', G_, W[hu][hi]).reshape(-1, NJ); wh = np.repeat(PNV[hf[:, 0]] == 'Whiskers', len(G_)); fr_ = HB[:, 1] < -.30; HB, HWt, wh = HB[fr_], HWt[fr_], wh[fr_]; k_ = np.unique(np.c_[np.round(HB / .004).astype(int), wh], axis=0, return_index=True)[1]; HB, HWt, wh = HB[k_], HWt[k_], wh[k_]      # snout, jaws, teeth, whiskers, cheeks
def of_arm(s): js = [ix[x] for x in (f'B_{s}_Forearm', *TWN(s), f'B_{s}_Hand')] + [i for i, n in enumerate(NM) if n.startswith(f'B_{s}_Finger')]; return FC[np.isin(own[FC], js).all(1)]
def of_cap(s): js = [ix[x] for x in (f'B_{s}_Clavicle', f'B_{s}_UpperArm', f'B_{s}_UpperArmTwist') if x in NM]; return FC[np.isin(own[FC], js).all(1)]
AF = {**{s: of_arm(s) for s in 'RL'}, **{s + 'u': of_cap(s) for s in 'RL'}}; AW = {s: (np.einsum('kc,fcx->fkx', G_[::2], V[f]).reshape(-1, 3), np.einsum('kc,fcj->fkj', G_[::2], W[f]).reshape(-1, NJ)) for s, f in AF.items()}
def pts(R, p, B, Wt): A = R @ BR.transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, Bp); js = np.flatnonzero(Wt.any(0)); return np.einsum('vj,jab,vb->va', Wt[:, js], A[js], B, optimize=True) + Wt[:, js] @ t[js]
def turn_pts(x, p, yaw, pitch):
    """head points x of the pose turned as the engine does it: neck, then head, each by half; everything looked at here rides on the head"""
    v = (Ro.from_rotvec([0, 0, yaw]) * Ro.from_rotvec([-pitch, 0, 0])).as_rotvec() / 2; q = Ro.from_rotvec(v).as_matrix(); a, b = p[ix['B_Neck']], p[ix['B_Head']]; m = lambda y, o: o + (y - o) @ q.T; return m(m(x, a), m(b, a))
YAW, PITCH = range(-35, 36, 5), (-8, -4, 0, 10, 20)
def one(n):
    bad = 0; o = []
    L = {k: [] for k in ('sword', 'whiskers', 'right arm', 'left arm', 'right upper arm', 'left upper arm')}; N = len(c[n + '|R'])
    for f in range(0, N, STEP):
        R0, p0 = c[n + '|R'][f], c[n + '|p'][f]; arms_ = {s: cKDTree(pts(R0, p0, *AW[s])) for s in AW}; S_, s_ = R0[ix['Sword']], p0[ix['Sword']]; x0 = pts(R0, p0, HB, HWt); k3 = np.arange(len(x0)) % 3 == 0
        for y in YAW:
            for q in PITCH:
                x = turn_pts(x0, p0, *np.radians([y, q])); d = ST.query((x - s_) @ S_, distance_upper_bound=.06)[0] * 1e3; L['sword'].append((d[~wh].min(), f, y, q)); L['whiskers'].append((d[wh].min(), f, y, q))
                for s, k in (('R', 'right arm'), ('L', 'left arm'), ('Ru', 'right upper arm'), ('Lu', 'left upper arm')): 
                        a = arms_[s].query(x[~wh & k3], distance_upper_bound=.06)[0].min() * 1e3; L[k].append((arms_[s].query(x[~wh], distance_upper_bound=.03)[0].min() * 1e3 if a < 25 else a, f, y, q))
    for k, l in L.items():
        m = min(l); need = NEEDW if k == 'whiskers' else NEED; b = [z for z in l if z[0] < need]; bad += bool(b); o.append(f'{"FAIL" if b else "ok  "} {n:9s} head to {k:15s} least {min(m[0], 60):6.1f}{"+" if m[0] >= 60 else ""} mm at f{m[1]} yaw {m[2]} pitch {m[3]}' + (f'; under {need:.0f} mm: {len(b)} of {len(l)}, frames {sorted({z[1] for z in b})[:30]}, yaw {min(z[2] for z in b)}..{max(z[2] for z in b)}' if b else ''))
    return o, bad
if __name__ == '__main__':
    from multiprocessing import Pool
    bad = 0
    with Pool(4) as pool:
        for o, k in pool.imap(one, ARG or ('Standing', 'Fidget', 'Attack', 'Hit', 'Walking', 'Running', 'Sprint')): print('\n'.join(o), flush=True); bad += k
    print('LOOK RANGE', 'FAILED ' + str(bad) if bad else 'passed')
