"""Two pairs no other gate measures: the sword hand against the grip (does skin cut into it, do the fingers touch it), and how far cloth and skin edges are
stretched in the clips (over 2.5 the weave would smear). Run with claude_shared/gltf_venv."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); V, F, W, part = g['v'], g['f'], g['w'], g['part']; pn = [str(x) for x in g['parts']]; nm = [str(x) for x in g['names']]; D = nm.index('Sword')
def posed(R, p, ids): A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, g['pos']); return np.einsum('vj,jab,vb->va', W[ids], A, V[ids], optimize=True) + W[ids] @ t
hf = F[part[F[:, 0]] == pn.index('Hand.R')]; hv = np.unique(hf); mp = np.zeros(len(V), int); mp[hv] = np.arange(len(hv)); m = 5; B = np.array([(i, j, m - i - j) for i in range(m + 1) for j in range(m + 1 - i)]) / m
E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); L0 = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); ok = (L0 > .008) & ~np.isin(part[E[:, 0]], [i for i, n in enumerate(pn) if n.startswith(('Hair', 'Sword'))]); E, L0 = E[ok], L0[ok]; allv = np.arange(len(V)); worst = {}
for clip in ('Standing', 'Walking', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death'):
    R, p = c[clip + '|R'], c[clip + '|p']; dep = []; near = []
    for f in range(0, len(R), 3 if clip == 'Standing' else 1):
        X = posed(R[f], p[f], allv); q = np.einsum('mc,tcd->tmd', B, X[hf]).reshape(-1, 3); l = (q - p[f, D]) @ R[f, D]; i = (l[:, 1] > -.036) & (l[:, 1] < .028); r = np.hypot(l[i, 0] / .0123, l[i, 2] / .0106) - 1; dep.append(-min(0, r.min()) * 12 if i.any() else 0); fn = np.cross(X[hf[:, 1]] - X[hf[:, 0]], X[hf[:, 2]] - X[hf[:, 0]]); fn = np.repeat(fn / (np.linalg.norm(fn, axis=1)[:, None] + 1e-12), len(B), 0) @ R[f, D]; u_ = l / np.maximum(np.hypot(l[:, 0], l[:, 2]), 1e-6)[:, None]; s_ = i & (np.hypot(l[:, 0], l[:, 2]) < .035) & ((fn[:, [0, 2]] * u_[:, [0, 2]]).sum(1) < -.3); near.append(float((np.hypot(l[s_, 0] / .0123, l[s_, 2] / .0106) - 1 < .25).mean()) if s_.any() else 0)      # of the skin that looks at the grip, the share within 3 mm of it
        k = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / L0
        for a in np.nonzero(k > 1.9)[0]:
            n = pn[part[E[a, 0]]]
            if k[a] > worst.get(n, (0,))[0]: worst[n] = (round(float(k[a]), 2), clip, f, V[E[a]].mean(0).round(2).tolist(), round(1000 * float(L0[a])))
    print(clip, 'skin into the grip at most mm', round(max(dep), 1), *(['frames over 1.5: ' + str([(i, round(float(x), 1)) for i, x in enumerate(dep) if x > 1.5][:8])] if max(dep) > 1.5 else []), '; share of the palm side touching it', round(min(near), 2), '..', round(max(near), 2), ('; open frames ' + str([i for i, n in enumerate(near) if n < .05])) if clip == 'Fidget' else '')
print('stretched edges (ratio, clip, frame, place, rest mm):'); [print('  ', n, w) for n, w in sorted(worst.items(), key=lambda x: -x[1][0])]

n_ = 0
for clip in ('Attack', 'Death', 'Hit', 'Running'):
    R, p = c[clip + '|R'], c[clip + '|p']; m_ = np.zeros(len(E))
    for f in range(len(R)): X = posed(R[f], p[f], allv); m_ = np.maximum(m_, np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / L0)
    print(clip, 'edges stretched over 2.5:', int((m_ > 2.5).sum()), 'of', len(E), '; their rest length mm at most', round(1000 * float(L0[m_ > 2.5].max())) if (m_ > 2.5).any() else 0)
