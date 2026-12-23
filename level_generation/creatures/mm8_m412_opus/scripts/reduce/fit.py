"""fit.py <baked.glb> <out.glb> '<json>': after the bake, the points of LOD2 and LOD3 (or LOD1, key "1") move onto LOD0's surface, garment by garment (fit() of ../mm6_lch_opus/scripts/fit.py), so that a coarser limb keeps its width.
json: {"2": {"<part prefix>": limit in mm, ...}, "3": {...}}; parts not named stay. A point shared by two parts takes the mean; points of a named and an unnamed part stay; nothing goes below the floor. Shadow meshes stay (inside)."""
import json, struct, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[2]; L_ = P.parent / 'mm6_lch_opus/scripts'; sys.path[:0] = [str(L_), str(L_ / 'reduce'), str(P / 'scripts/reduce')]; src, out, cfg = sys.argv[1:4]; sys.argv = ['pweights.py', src, 'lod1', '/dev/null']
from pweights import part, V, g, PN; from skin import acc; import importlib.util as iu
sp = iu.spec_from_file_location('lfit', L_ / 'fit.py'); lf = iu.module_from_spec(sp); sp.loader.exec_module(lf)
raw = bytearray(Path(src).read_bytes()); n = struct.unpack_from('<I', raw, 12)[0]; d = json.loads(raw[20:20 + n]); B = bytes(raw[28 + n:]); cfg = json.loads(cfg); F0 = g['f']; floor = V[:, 1].min(); js = bytes(raw[20:20 + n])
for m in d['meshes']:
    L = m['name'][-1]
    if not m['name'].endswith(('_LOD1', '_LOD2', '_LOD3')) or L not in cfg: continue
    X = [acc(d, B, p['attributes']['POSITION']).astype(float) for p in m['primitives']]; F = [acc(d, B, p['indices']).reshape(-1, 3).astype(int) for p in m['primitives']]; o = np.cumsum([0] + [len(x) for x in X]); N = np.concatenate([part(x, f) for x, f in zip(X, F)]).astype(str); A = np.concatenate(X); T = np.concatenate([f + k for f, k in zip(F, o)])
    q, w = np.unique(A.round(6), axis=0, return_inverse=True); w = w.ravel(); T = w[T]; add, cnt, stay = np.zeros_like(q), np.zeros(len(q)), np.zeros(len(q), bool); rep = []
    for x in np.unique(N):
        lim = next((v for k, v in cfg[L].items() if x.startswith(k)), None); f = T[N == x]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; u = np.unique(f)
        if lim is None or len(f) < 4: stay[u] = True; continue
        r = np.full(len(q), -1); r[u] = np.arange(len(u)); v = lf.fit(q[u], r[f], V, F0[PN == x], limit=lim / 1000); add[u] += v - q[u]; cnt[u] += 1; rep.append(f'{x} {1000 * np.linalg.norm(v - q[u], axis=1).mean():.1f}/{1000 * np.linalg.norm(v - q[u], axis=1).max():.0f}')
    mv = np.where((cnt > 0) & ~stay, 1, 0)[:, None] * add / np.maximum(cnt, 1)[:, None]; low = q[:, 1] < floor + .012; mv[low, 1] = 0; new = q + mv; new[:, 1] = np.maximum(new[:, 1], np.minimum(q[:, 1], floor)); c = lambda Y: np.cross(Y[T[:, 1]] - Y[T[:, 0]], Y[T[:, 2]] - Y[T[:, 0]]); a, b = c(q), c(new); bad = (a * b).sum(1) < .2 * np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)
    new[np.unique(T[bad])] = q[np.unique(T[bad])]; print('FIT', m['name'], 'mean/max mm', *rep, '| turned faces put back', int(bad.sum()))
    for p, i, j in zip(m['primitives'], o, o[1:]):
        x = new[w[i:j]].astype('<f4'); q_ = d['accessors'][p['attributes']['POSITION']]; v = d['bufferViews'][q_['bufferView']]; s = 28 + n + v.get('byteOffset', 0) + q_.get('byteOffset', 0); assert v.get('byteStride', 12) == 12; raw[s:s + x.nbytes] = x.tobytes(); q_['min'], q_['max'] = x.min(0).tolist(), x.max(0).tolist()
j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); body = bytes(raw[28 + n:]); Path(out).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(body)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(body), 0x4E4942) + body)
