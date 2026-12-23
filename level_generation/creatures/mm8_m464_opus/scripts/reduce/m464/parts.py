"""parts.py: names the part of every LOD0 triangle (for lod0.py, uvpart.py, swap_part.py) -> work/reduce/build/parts.npz; the front of the face is a part of its own, unseen head faces too."""
import numpy as np; from pathlib import Path
P = Path(__file__).resolve().parents[3] / 'work'; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); g = np.load(P / 'final.npz'); K = 1.651358 / (g['v'][:, 2].max() - max(g['v'][:, 2].min(), 0)); c = (g['v'][g['f']] * K).mean(1) @ C.T
n = np.array([str(x) for x in g['parts']])[g['part'][g['f'][:, 0]]].astype('<U20'); o = np.load(P / 'lod/open.npz'); assert np.abs(o['centre'] @ C.T - c).max() < 1e-6; n[(o['open'] < .04) & (n == 'Head')] = 'Head.unseen'
n[(n == 'Head') & (c[:, 1] > 1.455) & (c[:, 1] < 1.575) & (abs(c[:, 0]) < .065) & (c[:, 2] > .085)] = 'Head.face'; (P / 'reduce/build').mkdir(parents=True, exist_ok=True); np.savez(P / 'reduce/build/parts.npz', centre=c, name=n)
