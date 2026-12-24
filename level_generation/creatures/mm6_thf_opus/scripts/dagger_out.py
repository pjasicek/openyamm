"""dagger_out.py: AttackRanged, frame 11: the left arm turns a little about the shoulder, so that the dagger stays off the jerkin; faded out over the neighbouring frames, everything else as frozen. Runs once on work/frozen/clips.npz (key 'dagger_out'). dagger_out.py <mm>"""
import sys; from pathlib import Path; import numpy as np; from scipy.spatial.transform import Rotation as Ro; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; F = P / 'work/frozen/clips.npz'; c = dict(np.load(F)); assert 'dagger_out' not in c, 'done already'
g = np.load(P / 'work/frozen/rig.npz'); NM = [str(x) for x in g['names']]; PT = np.array([str(x) for x in g['parts']])[g['part']]; K = 'AttackRanged'; R, p = c[K + '|R'], c[K + '|p']; B = 'Bip01 L '; arm = [i for i, n in enumerate(NM) if n.startswith(B) and any(x in n for x in ('UpperArm', 'Forearm', 'Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky'))] + [NM.index('Ybasedagger')]; sh = NM.index(B + 'UpperArm')
print([NM[i] for i in arm][:6], len(arm)); f0 = 11; mm = float(sys.argv[1]) / 1000
def pose(f): A = R[f] @ g['R'].transpose(0, 2, 1); return np.einsum('vj,jab,vb->va', g['w'], A, g['v'], optimize=True) + g['w'] @ (p[f] - np.einsum('jab,jb->ja', A, g['pos']))
X = pose(f0); T = g['f']; ve = T[PT[T[:, 0]] == 'Vest']; t = X[ve]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; D = X[PT == 'Dagger.L']; d, i = cKDTree(t.mean(1)).query(D); s = ((D - t.mean(1)[i]) * n[i]).sum(1); k = s.argmin(); out = n[i[k]]; at = D[k]; print('deepest', round(s[k] * 1000, 1), 'mm at', at.round(3), 'way out', out.round(2))
r = at - p[f0, sh]; ax = np.cross(r, out); L = np.linalg.norm(ax); ax /= L; ang = mm / L; print('turn', round(np.degrees(ang), 2), 'degrees')
for f in range(len(R)):
    w = np.exp(-((f - f0) / 2.2) ** 2) * (abs(f - f0) < 6)
    if w: q = Ro.from_rotvec(ax * ang * w).as_matrix(); o = p[f, sh].copy(); p[f, arm] = (p[f, arm] - o) @ q.T + o; R[f, arm] = q @ R[f, arm]
c['dagger_out'] = np.array(1); np.savez_compressed(F, **c); np.savez_compressed(P / 'work/clips.npz', **c); print('WROTE')
