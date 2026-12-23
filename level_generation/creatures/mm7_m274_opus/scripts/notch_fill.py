"""notch_fill.py: closes a hole in the left bell's rim, 5 x 67 mm between the sleeve and its lining, with two triangles on existing vertices, like the ring in geo_plug.npz (export.py adds them). They use the gold border next to them; no UV of the frozen mesh changes. Run once."""
import shutil; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P / 'work/rig.npz')); z = dict(np.load(P / 'work/geo_plug.npz')); b = np.load(P / 'work/geo_Body.npz'); assert len(z['ri']) == 32 and len(g['f']) == 11927
q = b['ri'][6417]; assert {6620, 6521} <= set(q.tolist()); uv = {int(i): b['uv'][6417, k] for k, i in enumerate(q)}; o = uv[next(i for i in uv if i not in (6620, 6521))]
c = {6620: uv[6620], 6521: uv[6521], 6691: uv[6620] + .08 * (o - uv[6620]), 6685: uv[6521] + .08 * (o - uv[6521])}; k = q.tolist().index(6620); fwd = q[(k + 1) % 3] == 6521
f = np.array([[6521, 6620, 6691], [6521, 6691, 6685]]) if fwd else np.array([[6620, 6521, 6685], [6620, 6685, 6691]]); v = g['v']; n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None]; print('normals', n.round(2).tolist(), 'neighbour', b['n'][6417].mean(0).round(2))
z['ri'] = np.r_[z['ri'], f]; z['uv'] = np.r_[z['uv'], np.array([[c[int(i)] for i in t] for t in f])]; z['n'] = np.r_[z['n'], np.repeat(n[:, None], 3, 1)]; g['f'] = np.r_[g['f'], f]
np.savez(P / 'work/geo_plug.npz', **z); np.savez(P / 'work/rig.npz', **g); shutil.copy(P / 'work/rig.npz', P / 'work/frozen/rig.npz'); print('faces', len(g['f']), 'plug', len(z['ri']))
