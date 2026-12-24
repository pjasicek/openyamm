"""Head turn at the full look limits of the live rows, on the real meshes, every frame: look.py [yaw] [pitch] [clip,..]. The turn is the game's (game/fx/ActorModelAim.h): pitch about his side axis,
then yaw about up, half of it on the neck, all of it on the head. Tested: head, ears, hair, band and twigs against the spear, both arms and hands, stick, strap and shoulders. Exit 1 on contact."""
import sys
import fast
from multiprocessing import Pool
from motion import *
from film import SV, SF, spear_at, spear_frame
V, F, W, PT = r_['V'], r_['F'], r_['W'], np.array([str(x) for x in r_['parts']])[r_['part']]; own = np.array(N)[W.argmax(1)]; a = sys.argv[1:]; YAW, PIT = float(a[0]) if a else 45., float(a[1]) if len(a) > 1 else 25.; want = (a[2] if len(a) > 2 else 'stand,walk,run,attack,fidget').split(',')
c = dict(np.load(P / 'work/clips.npz')); nk, hd = IX['B_Neck'], IX['B_Head']; HK = [j for j in range(len(N)) if j == hd or PA[j] == hd]; faces = lambda m: F[m[F].all(1)]; edges = lambda m: fast.edges(faces(m)); sk = PT == 'skin'; inarm = np.array(['_L_' in o or '_R_' in o for o in own]) & np.array([not any(q in o for q in ('Thigh', 'Calf', 'Foot', 'Toe', 'Clavicle')) for o in own])
HEAD = np.isin(PT, ['hair', 'band', 'twigs', 'stalks']) | (sk & (own == 'B_Head')); ARM = inarm & np.isin(PT, ['skin', 'bracers']); GEAR = np.isin(PT, ['stick', 'strap']); BODY = sk & ~inarm & np.isin(own, ['B_Spine', 'B_Spine1', 'B_Spine2', 'B_L_Clavicle', 'B_R_Clavicle']); FH, EH = faces(HEAD), edges(HEAD); OB = dict(arms=ARM, gear=GEAR, shoulders=BODY); FO = {k: faces(m) for k, m in OB.items()}; EO = {k: edges(m) for k, m in OB.items()}; SE = fast.edges(SF); JAW = sk & HEAD & (V[:, 2] > H[hd][2] + .035)
def turned(R, X, yaw, pit):
    q = rv(np.array([0, 0, np.radians(yaw)])) @ rv(np.array([1., 0, 0]) * np.radians(pit)); half = Ro.from_rotvec(Ro.from_matrix(q).as_rotvec() / 2).as_matrix(); R, X = R.copy(), X.copy(); h0 = X[hd].copy(); R[nk] = half @ R[nk]; X[hd] = X[nk] + half @ (h0 - X[nk])
    for j in HK: d = X[j] - h0 if j != hd else 0; R[j] = q @ R[j]; X[j] = X[hd] + (q @ d if j != hd else 0)
    return R, X
def one(k):
    t, R, X = c[k + '|t'], c[k + '|R'], c[k + '|p']; out = {}
    for f in range(0, len(t), 3 if k in ('stand', 'fidget') else 1):
        G, M = spear_frame(c, k, f); s = spear_at(G, M)
        for y in (0, -YAW, YAW, -YAW / 2, YAW / 2):
            for p in (0, -PIT, PIT):
                r1, x1 = turned(R[f], X[f], y, p); v = np.einsum('vj,jab,vjb->va', W, r1, V[:, None] - H[None], optimize=True) + W @ x1; hit = dict(spear=int(fast.pierce(s, SE, v, FH).sum() + fast.pierce(v, EH, s, SF).sum()))
                for q in OB: hit[q] = int(fast.pierce(v, EO[q], v, FH).sum() + fast.pierce(v, EH, v, FO[q]).sum())
                d = fast.nearest(s, v, FH, .2)[0].min(); da = fast.nearest(v[JAW], v, FO['arms'], .2)[0].min(); hit['near_spear'] = float(d); hit['near_arms'] = float(da)
                for q, n in hit.items():
                    kk = (q, y, p); b = out.get(kk); better = b is None or (n < b[0] if q.startswith('near') else n > b[0]); out[kk] = (n, f) if better else b
    return k, out
if __name__ == '__main__':
    bad = 0
    with Pool(min(5, len(want))) as pool:
        for k, out in pool.imap(one, want):
            for q in ('spear', 'arms', 'gear', 'shoulders'):
                l = {(y, p): v for (qq, y, p), v in out.items() if qq == q and v[0]}; bad += len(l); print(f'{"FAIL" if l else "  ok"} {k:7s} head against {q:9s}', 'straight ahead', out[(q, 0, 0)][0], '|', {f'yaw {y:+.0f} pitch {p:+.0f}': f'{v[0]} edges, frame {v[1]}' for (y, p), v in l.items()})
            for q in ('near_spear', 'near_arms'): v, (y, p) = min(((v, (y, p)) for (qq, y, p), v in out.items() if qq == q), key=lambda z: z[0][0]); print(f'     {k:7s} {q[5:]} closest {1000 * v[0]:.0f} mm at yaw {y:+.0f} pitch {p:+.0f}, frame {v[1]}')
    sys.exit(bool(bad))
