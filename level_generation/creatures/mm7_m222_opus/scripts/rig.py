"""Step 5: the game mesh in one piece with joints and weights. Skin and clothes carry theirs from the cage (low.py, weights.py); steel, gold and leather go with one joint or with the
cloth they lie on. Writes work/rig.npz: V, F, part (index), parts (names), joints, parent, head, tail, W (at most four), eye; BV, BF, BW = the complete body, for the contact tests."""
import numpy as np
from scipy.spatial import cKDTree
import dress, gear, headgear, weights as rigw
from shapes import *
skeleton, jmap, four = rigw.skeleton, rigw.jmap, rigw.four
SOFT = ['collar', 'mail', 'sash', 'belly', 'rag', 'arm_L', 'arm_R', 'trunks', 'thigh', 'straps', 'head']
SPOT = [((.151, .008, 1.215), .092, .026), ((-.151, .008, 1.215), .092, .026), ((0, -.003, .775), .060, .018), ((0, 0, 1.022), None, .020), ((.058, -.018, 1.478), .035, .010), ((-.058, -.018, 1.478), .035, .010)]
def strap_(V, W, part, N):
    """Strap and mail under her left arm belong to the chest more than to the arm."""
    s = part == 'straps'; d = cKDTree(V[s]).query(V)[0]; a = np.isin(part, ['mail', 'straps', 'sash']) * ss(.045, .012, d) * ss(.115, .140, V[:, 0]) * ss(1.27, 1.23, V[:, 2]) * .7; W = W.copy(); arm = [i for i, n in enumerate(N) if n.startswith('B_L_UpperArm')]; sp = [i for i, n in enumerate(N) if n in ('B_Spine1', 'B_Spine2')]; t = W[:, arm].sum(1) * a; W[:, arm] *= (1 - a)[:, None]; q = W[:, sp] + 1e-6; W[:, sp] += q / q.sum(1)[:, None] * t[:, None]; return W
def even(V, W, part):
    """Weights evened out over a few centimetres where a joint would tear the thin mesh: armpits, crotch, waist, below the ears. All layers there together, so that they keep lying on each other."""
    i = np.flatnonzero(np.isin(part, SOFT)); t = cKDTree(V[i]); W = W.copy()
    for c, r, s in SPOT:
        c = np.array(c); d = np.linalg.norm(V[i] - c, axis=1) / r if r else np.abs(V[i][:, 2] - c[2]) / .055 + 9 * (np.abs(V[i][:, 0]) > .17); q = np.flatnonzero(d < 1); u, inv = np.unique(V[i[q]].round(5), axis=0, return_inverse=True); new = []
        for p in u: k = np.array(t.query_ball_point(p, 2.6 * s)); g = np.exp(-((V[i[k]] - p) ** 2).sum(1) / (2 * s * s)); new.append(g @ W[i[k]] / g.sum())
        a = ss(1, .55, d[q])[:, None]; W[i[q]] = W[i[q]] * (1 - a) + np.array(new)[inv.reshape(-1)] * a
    return W
if __name__ == '__main__':
    K = Skin(); N, Pa, H, T, ix, B = rigw.clothe(K); G = gear.Dressed(K); d = np.load(P / 'work/low.npz'); V, F, W, parts = [d['V']], [d['F']], [d['W']], [str(x) for x in d['parts']]; pt = [d['part']]; m = len(V[0]); S = dress.shells(K, False); nw = K.nw
    def tree(*k): X = np.vstack([S[q].X for q in k]); w = np.vstack([S[q].W[:, nw:] for q in k]); return cKDTree(X), w
    def near(t, v, k=5): q, i = t[0].query(v, k=k); u = 1 / (q + 1e-3); return np.einsum('vk,vkj->vj', u / u.sum(1)[:, None], t[1][i])
    def one(v, **j): w = np.zeros((len(v), len(N))); [w.__setitem__((slice(None), ix[k]), x) for k, x in j.items()]; return w
    def lumps(v, f, w):                                    # loose pieces stay stiff: every connected piece takes its mean weights
        lab = np.arange(len(v))
        for _ in range(60):
            q = lab[f].min(1); n = lab.copy(); [np.minimum.at(n, f[:, i], q) for i in range(3)]
            if (n == lab).all(): break
            lab = n
        for l in np.unique(lab): w[lab == l] = w[lab == l].mean(0)
        return w
    mail, wrap, glove, body = tree('mail'), tree('wrap', 'thigh'), tree('glove', 'arm_L', 'arm_R'), tree('mail', 'collar')
    for k, (v, f) in {**headgear.all_(K, G, False), **gear.all_(K, G, False)}.items():
        f = tri(f); f = f[np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) > 1e-10]
        if k in ('helmet', 'under', 'comb'): w = one(v, B_Head=1)
        elif k == 'hair': z = v[:, 2]; q = ss(K.EZ - .050, K.EZ - .175, z); n = .55 * np.exp(-((z - K.EZ + .105) / .045) ** 2); w = one(v, B_Head=(1 - q) * (1 - n), B_Neck=n, B_Hair=q * (1 - n))
        elif k == 'belt': w = one(v, B_Pelvis=1)
        elif k.startswith('tasset'): w = one(v, **{'B_Tasset_' + k[-1]: 1})
        elif k == 'plate': w = one(v, B_Plate=1)
        elif k in ('scabbard', 'rings'): w = one(v, B_Scabbard=1)
        elif k.startswith('greave'): w = one(v, **{f'B_{k[-1]}_Calf': 1})
        elif k.startswith('shoe'): s = k[-1]; a, b = H[ix[f'B_{s}_Foot']], H[ix[f'B_{s}_Toe0']]; q = ((v - b) * [1, 1, 0]) @ unit((b - a) * [1, 1, 0]); q = ss(-.012, .016, q); w = one(v, **{f'B_{s}_Foot': 1 - q, f'B_{s}_Toe0': q})
        elif k == 'straps': w = near(mail, v)
        elif k == 'buckle': w = lumps(v, f, near(mail, v))
        elif k == 'cuffs': w = near(glove, v, 8)
        elif k == 'studs': w = lumps(v, f, near(glove, v, 8))
        elif k == 'bands': w = near(wrap, v)
        else: raise SystemExit('no weights for ' + k)
        V.append(v); F.append(f + m); W.append(w); pt.append(np.full(len(v), len(parts))); parts.append(k); m += len(v)
    F = np.vstack(F); pt = np.concatenate(pt); W = four(even(np.vstack(V), strap_(np.vstack(V), np.vstack(W), np.array(parts)[pt], N), np.array(parts)[pt]))
    use = np.ones(NB, bool); BF = tris(K.F[(K.F < NB).all(1)]); torso = B[:, [i for i, n in enumerate(N) if not any(q in n for q in ('Arm', 'Forearm', 'Hand', 'Finger'))]].sum(1) > .5; BF = BF[torso[BF].all(1)]
    np.savez_compressed(P / 'work/rig.npz', V=np.vstack(V), F=F, part=pt, parts=np.array(parts), joints=np.array(N), parent=np.array(Pa), head=H, tail=T, W=W, BV=K.B[:NB], BF=BF, BW=B, eye=np.r_[d['eye'], np.zeros(len(F) - len(d['eye']), int)])
    cnt = {p: int((pt[F[:, 0]] == i).sum()) for i, p in enumerate(parts)}; print('rig', len(N), 'joints,', len(F), 'triangles', cnt, 'most influences', int((W > 0).sum(1).max()))
