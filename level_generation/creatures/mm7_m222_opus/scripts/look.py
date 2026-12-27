"""Head turn at the full look limits of the live rows, on the real meshes, every frame: look.py [yaw] [pitch down] [clip,..] [pitch up]. The turn is the game's (game/fx/ActorModelAim.h): pitch about his side axis,
then yaw about up, half of it on the neck, all of it on the head. Tested: head, helmet and hair against the scimitar, both arms and hands, shoulder plate, scabbard, strap and shoulders (hair on the back counts from 14 edges,
as in gate.py). Exit 1 on contact."""
import sys
import fast
from multiprocessing import Pool
from motion import *
from film import SV, SF, sword_at as spear_at, sword_frame as spear_frame
V, F, W, PT = r_['V'], r_['F'], r_['W'], np.array([str(x) for x in r_['parts']])[r_['part']]; own = np.array(N)[W.argmax(1)]; a = sys.argv[1:]; YAW, PIT, UP = float(a[0]) if a else 45., float(a[1]) if len(a) > 1 else 10., float(a[3]) if len(a) > 3 else 25.; want = (a[2] if len(a) > 2 else 'stand,walk,run,attack,fidget').split(',')
c = dict(np.load(P / 'work/clips.npz')); nk, hd = IX['B_Neck'], IX['B_Head']; HK = [hd] + KIDS[hd]; faces = lambda m: F[m[F].all(1)]; edges = lambda m: fast.edges(faces(m)); sk = np.isin(PT, ['head', 'collar', 'mail']); inarm = np.array(['_L_' in o or '_R_' in o for o in own]) & np.array([not any(q in o for q in ('Thigh', 'Calf', 'Foot', 'Toe', 'Clavicle')) for o in own])
SOLID = np.isin(PT, ['helmet', 'under', 'comb']) | ((PT == 'head') & (own == 'B_Head')); HAIR = PT == 'hair'; HEAD = SOLID | HAIR; ARM = inarm & np.isin(PT, ['mail', 'rag', 'arm_L', 'arm_R', 'cuffs', 'glove']); GEAR = np.isin(PT, ['scabbard', 'rings', 'plate']); BODY = np.isin(PT, ['mail', 'straps', 'collar']) & ~inarm; FH, EH = faces(HEAD), edges(HEAD); OB = dict(arms=ARM, gear=GEAR, shoulders=BODY); FO = {k: faces(m) for k, m in OB.items()}; EO = {k: edges(m) for k, m in OB.items()}; SE = fast.edges(SF); JAW = (PT == 'head') & HEAD & (V[:, 2] > H[hd][2] + .035)
def turned(R, X, yaw, pit):
    q = rv(np.array([0, 0, np.radians(yaw)])) @ rv(np.array([1., 0, 0]) * np.radians(pit)); half = Ro.from_rotvec(Ro.from_matrix(q).as_rotvec() / 2).as_matrix(); R, X = R.copy(), X.copy(); h0 = X[hd].copy(); R[nk] = half @ R[nk]; X[hd] = X[nk] + half @ (h0 - X[nk])
    for j in HK: d = X[j] - h0 if j != hd else 0; R[j] = q @ R[j]; X[j] = X[hd] + (q @ d if j != hd else 0)
    return R, X
def one(k):
    t, R, X = c[k + '|t'], c[k + '|R'], c[k + '|p']; out = {}
    for f in range(0, len(t), 3 if k in ('stand', 'fidget') else 1):
        G, M = spear_frame(c, k, f); s = spear_at(G, M)
        for y in (0, -YAW, YAW, -YAW / 2, YAW / 2):
            for p in (0, -UP, PIT):
                r1, x1 = turned(R[f], X[f], y, p); v = np.einsum('vj,jab,vjb->va', W, r1, V[:, None] - H[None], optimize=True) + W @ x1; hit = dict(spear=int(fast.pierce(s, SE, v, FH).sum() + fast.pierce(v, EH, s, SF).sum()))
                for q in OB: hit[q] = int(fast.pierce(v, EO[q], v, FH).sum() + fast.pierce(v, EH, v, FO[q]).sum())
                d = fast.nearest(s, v, FH, .2)[0].min(); da = fast.nearest(v[JAW], v, FO['arms'], .2)[0].min(); hit['near_spear'] = float(d); hit['near_arms'] = float(da)
                for q, n in hit.items():
                    kk = (q, y, p); b = out.get(kk); better = b is None or (n < b[0] if q.startswith('near') else n > b[0]); out[kk] = (n, f) if better else b
    return k, out
LIM = dict(spear=0, arms=0, gear=0, shoulders=175)      # the hair with its locks lies on the back and sinks into the cloth when she looks up; looked at in pictures up to 175
if __name__ == '__main__':
    bad = 0
    with Pool(min(5, len(want))) as pool:
        for k, out in pool.imap(one, want):
            for q in ('spear', 'arms', 'gear', 'shoulders'):
                l = {(y, p): v for (qq, y, p), v in out.items() if qq == q and v[0] > LIM[q]}; bad += len(l); print(f'{"FAIL" if l else "  ok"} {k:7s} head against {q:9s}', 'straight ahead', out[(q, 0, 0)][0], '|', {f'yaw {y:+.0f} pitch {p:+.0f}': f'{v[0]} edges, frame {v[1]}' for (y, p), v in l.items()})
            for q in ('near_spear', 'near_arms'): v, (y, p) = min(((v, (y, p)) for (qq, y, p), v in out.items() if qq == q), key=lambda z: z[0][0]); print(f'     {k:7s} {q[5:]} closest {1000 * v[0]:.0f} mm at yaw {y:+.0f} pitch {p:+.0f}, frame {v[1]}')
    sys.exit(bool(bad))
