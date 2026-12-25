"""Numbers for the fall and for an attack that is cut short: lowest point of dagger, sheath, sack, pouch and of everything per frame of Death and Dead (mm, + = above the floor), height of the hip joints;
how far each dagger is from its own place (hand, sheath) in CutHit and CutDeath of work/look.npz, and how big it is drawn. Run with claude_shared/gltf_venv after clips.py and aim_trace.py."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); l = np.load(P / 'work/look.npz'); ix = {str(n): i for i, n in enumerate(g['names'])}; PT = np.array([str(x) for x in g['parts']])[g['part']]; W, V = g['w'], g['v']
def verts(R, p, m): A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, g['pos']); return np.einsum('vj,jab,vb->va', W[m], A, V[m], optimize=True) + W[m] @ t
S = {'dagger': PT == 'Dagger_Sheathed', 'sheath': PT == 'Sheath', 'sack': np.char.startswith(PT, 'Sack'), 'pouch': np.char.startswith(PT, 'Pouch'), 'rest': ~np.char.startswith(PT, 'Dagger') & ~np.isin(PT, ('Sheath',)) & ~np.char.startswith(PT, 'Sack')}
for k in ('Death', 'Dead'):
    R, p = c[k + '|R'], c[k + '|p']; Z = {n: [1000 * verts(R[f], p[f], m)[:, 2].min() for f in range(len(R))] for n, m in S.items()}; print(k, 'lowest mm', {n: (round(min(z)), 'frame', int(np.argmin(z))) for n, z in Z.items()}); hip = p[:, [ix['B_L_Thigh'], ix['B_R_Thigh']], 2].max(1); print('  hips m', hip.round(2)[::3].tolist()); print('  sack', np.round(Z['sack'][::3]).astype(int).tolist())
for k in ('CutHit', 'CutDeath'):
    R, p = l[k + '|R'], l[k + '|p']; H, S_ = ix['B_R_Hand'], ix['Sheath']; a = np.linalg.norm(p[:, ix['Dagger']] - p[:, H] - np.einsum('nij,j->ni', R[:, H], g['hand_p']), axis=1).max() * 1000; o = g['R'][S_].T @ (g['pos'][ix['Dagger_Sheathed']] - g['pos'][S_]); b = np.linalg.norm(p[:, ix['Dagger_Sheathed']] - p[:, S_] - np.einsum('nij,j->ni', R[:, S_], o), axis=1).max() * 1000
    s = lambda n: np.linalg.norm(R[:, ix[n]][:, :, 1], axis=1).round(2).reshape(4, 8).tolist(); print(k, 'dagger off the hand mm', a.round(3), ', off the sheath mm', b.round(3)); [print('   cut', q, 'size in the hand', x, 'in the sheath', y) for q, x, y in zip((12, 18, 24, 34), s('Dagger'), s('Dagger_Sheathed'))]
