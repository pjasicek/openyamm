"""Shape after panel 1 into the model (always from work/panel1_state, may be run again): body of shape2.py, mantle of seat.py; the bend directions (normals) go with the shape, UVs and triangles stay. The collar's joints hang on the chest now, not on
the neck, and all mantle joints move with the new cloth. -> work/rig.npz, work/frozen/{rig,geo_Body,geo_Head}.npz, work/clips_seat.npz (same motion, joints of the mantle moved)"""
import sys, numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; O = P / 'work/panel1_state'; un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)
g = dict(np.load(O / 'rig.npz')); gf = dict(np.load(O / 'frozen/rig.npz')); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; F = g['f']; pt = np.array([str(x).split('.')[0] for x in g['parts']])[g['part']]; MV = np.flatnonzero(pt == 'Mantle'); v0 = g['v'].astype(float); v1 = np.load(P / 'work/shape_body.npz')['v'].copy(); v1[MV] = np.load(P / 'work/seat.npz')['V']
SD = P / 'work/ssdr.npz'; W = g['w'].astype(float).copy()
if SD.exists():      # new weights of the mantle; its bind shape is the one that gives the standing shape when all its joints go with the chest
    z = np.load(SD); W[MV] = z['w'][:, :len(NM)]; W[MV] += 0; c_ = np.load(O / 'clips.npz'); Rs, ps = c_['Standing|R'][0].copy(), c_['Standing|p'][0].copy(); A = Rs @ g['R'].transpose(0, 2, 1); t = ps - np.einsum('jab,jb->ja', A, g['pos']); sp = ix['B_Spine1']
    for j in [i for i, n in enumerate(NM) if n.startswith(('B_Mantle', 'B_Collar', 'B_Nape'))]: A[j], t[j] = A[sp], t[sp]
    v1[MV] = np.linalg.solve(np.einsum('vj,jab->vab', W[MV], A), (z['X0'] - W[MV] @ t)[..., None])[..., 0]; g['w'] = W.astype(g['w'].dtype); gf['w'] = g['w']; MS = np.einsum('vj,jab->vab', W, A); vS = np.einsum('vab,vb->va', MS, v1) + W @ t
def frames(V, q):      # smooth direction of every welded point of a mesh, and of every corner
    c = V[F]; n = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); return n
n0, n1 = frames(v0, F), frames(v1, F); moved = np.linalg.norm(v1 - v0, axis=1) > 1e-6; pid = np.unique(np.c_[np.round(v0 * 2e4), g['part'][:, None]], axis=0, return_inverse=True)[1].ravel()
adj = [[] for _ in range(pid.max() + 1)]; [adj[pid[x]].append(i) for i in range(len(F)) for x in F[i]]; u0, u1 = un(n0), un(n1); nS = frames(vS, F) if SD.exists() else n1; uS = un(nS)
def turn(a, b):      # smallest turn from a to b
    ax = np.cross(a, b); s = np.linalg.norm(ax); c = a @ b; return np.eye(3) if s < 1e-9 else Ro.from_rotvec(ax / s * np.arctan2(s, c)).as_matrix()
for name in ('Body', 'Head'):
    q = dict(np.load(O / f'frozen/geo_{name}.npz')); N = q['n'].reshape(-1, 3, 3).astype(float).copy(); cnt = 0
    for r in np.flatnonzero(moved[q['f']].any(1)):
        i = q['fid'][r]; man = pt[q['f'][r, 0]] == 'Mantle'
        for c in range(3):
            k = np.array(adj[pid[q['f'][r, c]]]); k = k[u1[k] @ u1[i] > (-.1 if man else .2)]; s1 = un(n1[k].sum(0))
            if man:      # the direction it has standing, taken back through the mixed matrix of the point: the engine turns directions with the same matrix
                if SD.exists(): k = np.array(adj[pid[q['f'][r, c]]]); k = k[uS[k] @ uS[i] > -.1]; N[r, c] = un(np.linalg.solve(MS[q['f'][r, c]], un(nS[k].sum(0))))
                else: N[r, c] = s1
            else: k0 = k[u0[k] @ u0[i] > 0] if len(k) else k; N[r, c] = un(turn(un(n0[k].sum(0)), s1) @ N[r, c]) if len(k0) else N[r, c]
            cnt += 1
    q['v'] = v1.astype(q['v'].dtype); assert np.isfinite(N).all(); q['n'] = N.reshape(q['n'].shape).astype(q['n'].dtype); np.savez(P / f'work/frozen/geo_{name}.npz', **q); print(name, 'corners turned', cnt)
pos = g['pos'].copy(); J = [i for i, n in enumerate(NM) if n.startswith(('B_Mantle', 'B_Collar', 'B_NapeCloth'))]
for j in J: w = W[MV, j] ** 1.5; pos[j] = (w[:, None] * v1[MV]).sum(0) / w.sum() if SD.exists() else pos[j] + (w[:, None] * (v1 - v0)[MV]).sum(0) / w.sum(); print(NM[j], 'from', g['pos'][j].round(3), 'to', pos[j].round(3))
for q in (g, gf): q['v'] = v1.astype(q['v'].dtype); q['pos'] = pos.astype(q['pos'].dtype); q['parent'] = q['parent'].copy(); q['parent'][[ix[x] for x in ('B_NapeCloth', 'B_CollarR', 'B_CollarF', 'B_CollarL')]] = ix['B_Spine1']
# forearm: two joints share the roll of the hand in thirds (one alone let the section shrink to 74 % of its width)
S_ = np.isin(np.arange(len(v1)), np.flatnonzero(W[:, [ix['B_L_ForearmTwist'], ix['B_R_ForearmTwist']]].sum(1) > 0)); w = np.c_[W, np.zeros((len(W), 2))]; nj = len(NM)
for k, s in enumerate('LR'):
    f, t, h = (ix[f'B_{s}_{x}'] for x in ('Forearm', 'ForearmTwist', 'Hand')); ax = g['pos'][h] - g['pos'][f]; L = np.linalg.norm(ax); x = (v0 - g['pos'][f]) @ ax / L; m = (w[:, f] + w[:, t] > 0) & (x > .02); u = w[m, f] + w[m, t]; q = np.clip((x[m] - .045) / (L - .015 - .045), 0, 1) * 2; w[m, f] = u * np.clip(1 - q, 0, 1); w[m, t] = u * np.clip(1 - np.abs(q - 1), 0, 1); w[m, nj + k] = u * np.clip(q - 1, 0, 1)
q = np.argsort(-w, 1)[:, 4:]; np.put_along_axis(w, q, 0, 1); w /= w.sum(1, keepdims=True); tw = [ix['B_L_ForearmTwist'], ix['B_R_ForearmTwist']]; pos = np.vstack([pos, pos[tw]])
for q in (g, gf): q.update(w=w.astype(q['w'].dtype), names=np.r_[q['names'], ['B_L_ForearmTwist2', 'B_R_ForearmTwist2']], parent=np.r_[q['parent'], [ix['B_L_Forearm'], ix['B_R_Forearm']]].astype(q['parent'].dtype), pos=pos.astype(q['pos'].dtype), R=np.concatenate([q['R'], q['R'][tw]]), donor=np.r_[q['donor'], q['donor'][tw]])
np.savez(P / 'work/rig.npz', **g); np.savez(P / 'work/frozen/rig.npz', **gf); print('order of the joints', all(g['parent'][i] < i for i in range(len(NM))), [n for i, n in enumerate(NM) if g['parent'][i] >= i])
d = dict(np.load(P / (sys.argv[1] if len(sys.argv) > 1 else 'work/panel1_state/clips.npz')))
for k in [x[:-2] for x in d if x.endswith('|R')]:
    Rk, pk = d[k + '|R'], d[k + '|p']; q_ = ix['B_Spine1']
    for j in J:      # with the chest, until cloth_in.py gives them their motion; without ssdr.npz as they were
        if SD.exists(): Rk[:, j] = Rk[:, q_] @ g['R'][q_].T @ g['R'][j]; pk[:, j] = pk[:, q_] + np.einsum('fab,bc,c->fa', Rk[:, q_], g['R'][q_].T, pos[j] - pos[q_])
        else: pk[:, j] += np.einsum('fab,bc,c->fa', Rk[:, j], g['R'][j].T, pos[j] - np.load(O / 'rig.npz')['pos'][j])
    d[k + '|R'] = np.concatenate([d[k + '|R'], d[k + '|R'][:, tw]], 1); d[k + '|p'] = np.concatenate([d[k + '|p'], d[k + '|p'][:, tw]], 1)
np.savez(P / 'work/clips_seat.npz', **d)
