"""Every frame of every clip on the real game mesh, without Blender: gates.py [clip ...]. Blade, arms, head, tail against the body, floor, edge stretch per part, wrist, jumps, planted feet, the tail's loop."""
import sys
from posed import *
from nb import Tree
c = dict(np.load(P / 'work/clips.npz')); names = sys.argv[1:] or sorted({k.split('|')[0] for k in c if not k.startswith('Aud')}); own = W.argmax(1); JM = lambda *q: np.isin(own, [ix[x] for x in q]); PNV = np.array(PARTS)[part]; FIN = lambda s: [n for n in NM if n.startswith(f'B_{s}_Finger')]
E = np.unique(np.sort(np.vstack([FC[:, [0, 1]], FC[:, [1, 2]], FC[:, [2, 0]]]), 1), axis=0); L0 = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); E = E[L0 > .006]; L0 = L0[L0 > .006]; EP = PNV[E[:, 0]]
TF = lambda m: FC[m[FC].all(1)]
def edges_of(T): return np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
def hits(X, T, e, x):
    u, i = np.unique(T, return_inverse=True); a, b = x[e[:, 0]], x[e[:, 1]]; d = b - a; l = np.linalg.norm(d, axis=1); k = l > 1e-6; r = Tree(X[u], i.reshape(-1, 3)).rays(a[k], d[k] / l[k, None], l[k])[1]; return r[r >= 0]
def deep(X, T, m):                                         # how deep (mm) points of m lie inside a closed-ish surface T
    u, i = np.unique(T, return_inverse=True); t = Tree(X[u], i.reshape(-1, 3)); q, j, _ = t.near(X[m]); return float(-((X[m] - q) * t.N[j]).sum(1).min() * 1e3)
bl = [s for s in SW]; SV = np.vstack([s.lv for s in bl]); o_ = np.cumsum([0] + [len(s.lv) for s in bl]); from nb import tris; ST_ = np.vstack([tris(s.lf)[0] + o for s, o in zip(bl, o_)]); SE = edges_of(ST_); SE = SE[(SV[SE][:, :, 1] > .06).all(1)]
soft = ~np.isin(PNV, ['Whiskers']); torso = JM('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck') & soft; head = JM('B_Head', 'B_Jaw', 'B_L_Ear', 'B_R_Ear', 'B_Neck') & soft; legs = JM(*[f'B_{s}_{x}' for s in 'LR' for x in ('Thigh', 'Calf', 'Foot', 'Toe0')]); la = JM('B_L_UpperArm', 'B_L_Forearm', *TWN('L'), 'B_L_Hand', *FIN('L')); ra = JM('B_R_Forearm', *TWN('R'), 'B_R_Hand', *FIN('R')); lf = JM('B_L_Forearm', *TWN('L'), 'B_L_Hand', *FIN('L')); tail = np.isin(own, [ix[f'Tail{i}'] for i in range(2, 8)]) & (PNV == 'Tail'); vest = PNV == 'Vest'; body = torso | head | legs
TESTS = [('blade through body, head, legs or free arm', None, body | la), ('blade through his own forearm', None, JM('B_R_Forearm', *TWN('R'), 'B_R_UpperArm')), ('sword arm through the body', ra, body | la), ('free arm through the body', lf, body), ('head through the vest', JM('B_Head', 'B_Jaw', 'B_L_Ear', 'B_R_Ear') & soft, vest), ('tail through legs or vest', tail, legs | vest), ('one leg through the other', JM('B_L_Calf', 'B_L_Foot', 'B_L_Toe0'), JM('B_R_Calf', 'B_R_Foot', 'B_R_Toe0'))]
if __name__ == '__main__':
    bad = 0
    def say(ok, look, text):
        global bad; ok = bool(ok); bad += not ok and not look; print(('  ok   ' if ok else '  LOOK ' if look else '  FAIL ') + text)
    for n in names:
        R, p = c[n + '|R'], c[n + '|p']; N = len(R); X = skin(R, p); print(f'== {n} {N} frames, {(N - 1) / 30:.2f} s'); fs = range(N if n != 'Dead' else 1)
        for txt, a, b in TESTS:
            T = TF(b); e = SE if a is None else edges_of(TF(a)); L = []
            for f in fs:
                i = hits(X[f], T, e, (SV @ R[f, ix['Sword']].T + p[f, ix['Sword']]) if a is None else X[f])
                if len(i): L.append((f, len(i), sorted({str(z) for z in PNV[T[i, 0]]})))
            say(not L, False, txt + (f': {len(L)} frames {[z[0] for z in L][:14]}, worst {max(L, key=lambda z: z[1])}' if L else ': none'))
        d = np.linalg.norm(X[:, E[:, 0]] - X[:, E[:, 1]], axis=2) / L0; q = np.unravel_index(d.argmax(), d.shape); pm = {str(k): round(float(d[:, EP == k].max()), 2) for k in np.unique(EP)}; pm = {k: v for k, v in sorted(pm.items(), key=lambda z: -z[1]) if v > 1.6}; say(d.max() <= 2.5, True, f'stretch: worst edge {d.max():.2f} ({EP[q[1]]} f{q[0]} at {V[E[q[1], 0]].round(2)}), by part {pm}')
        z = X[..., 2].min(1); sz = np.einsum('nij,vj->nvi', R[:, ix['Sword']], SV)[..., 2].min(1) + p[:, ix['Sword'], 2]; say(min(z.min(), sz.min()) > -.004, False, f'floor: body {z.min() * 1000:.0f}, sword {sz.min() * 1000:.0f} mm; highest lowest point {z.max() * 1000:.0f}')
        if n == 'Dead': q = {k: round(float(X[0][m][:, 2].min()) * 1000) for k, m in dict(back=JM('B_Spine1', 'B_Spine2'), hips=JM('B_Pelvis'), head=JM('B_Head'), hand_L=lf, hand_R=ra, elbow_L=JM('B_L_UpperArm', 'B_L_Forearm'), elbow_R=JM('B_R_UpperArm', 'B_R_Forearm'), leg_L=JM('B_L_Calf', 'B_L_Foot', 'B_L_Toe0'), leg_R=JM('B_R_Calf', 'B_R_Foot', 'B_R_Toe0'), tail_tip=JM('Tail6'), tail_mid=JM('Tail4')).items()}; q['sword'] = round(float(sz[0]) * 1000); say(max(q.values()) < 22, False, f'the dead body rests on the floor, lowest mm: {q}')
        w = bend(R, 'R'); say(w.max() <= 45, False, f'sword wrist at most {w.max():.0f} deg (f{int(w.argmax())}), free wrist {bend(R, "L").max():.0f}')
        if N > 1 and n != 'Dead':
            js = [i for i, m in enumerate(NM) if 'Finger' not in m]; an = np.degrees(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1][:, js].reshape(-1, 3, 3), R[1:][:, js].reshape(-1, 3, 3))).magnitude()).reshape(N - 1, len(js)); q = np.unravel_index(an.argmax(), an.shape); big = np.abs(np.diff(an, axis=0)); b = np.unravel_index(big.argmax(), big.shape); say(an.max() <= 35, True, f'jumps: {an.max():.0f} deg/frame at {NM[js[q[1]]]} f{q[0]}; largest change of speed {big.max():.0f} at {NM[js[b[1]]]} f{b[0]}')
            o = {}
            for s in 'LR': xs = X[:, JM(f'B_{s}_Foot', f'B_{s}_Toe0') & (V[:, 2] < .05)]; lo = xs[..., 2].min(1) < .004; mv = np.linalg.norm(np.diff(xs.mean(1)[:, :2], axis=0), axis=1); o[s] = (round(float(lo.mean()), 2), round(float(mv[lo[1:] & lo[:-1]].max(initial=0) * 1000)))
            print('       feet down: share, largest step mm', o)
    print('GATES', 'FAILED ' + str(bad) if bad else 'passed')
