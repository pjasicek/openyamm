"""shoulder_caps.py: closed cloth shoulders under the armour (lead's review of 2026-12-25: one looked through the armholes into an empty breastplate). Parts Shoulder.L and Shoulder.R: from the rim of the armhole round the
joint, the rim fixed to the breastplate, the rest riding on the collar bone, so the hole is closed at any angle of the arm. Texture: dark leather that is already there, no new paint.
Writes work/shoulder/rig.npz and geo_Body.npz (the frozen ones plus the two parts at the end; every old corner and face keeps its number) and caps.npz (per level, for shoulder_glb.py)."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; F = P / 'work/frozen'; O = P / 'work/shoulder'; O.mkdir(exist_ok=True); g = dict(np.load(F / 'rig.npz')); q = dict(np.load(F / 'geo_Body.npz')); names = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(names)}; V = g['v']; parts = [str(x) for x in g['parts']]
assert 'Shoulder.L' not in parts, 'already in the frozen body'
unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9); br = np.flatnonzero((g['mat'] == 'mail') & (g['part'][g['f'][:, 0]] == parts.index('Breast')))
RAD = dict(L=(.075, .073), R=(.073, .070))      # the ball's half width along y and z
PATCH = dict(LOD0=(295, 1459, 63, 2048), LOD1=(295, 1459, 63, 2048), LOD2=(232.5, 135, 16, 512), LOD3=(252, 240, 13, 512))      # dark leather in the colour map of each level: middle x, y, radius, size of the map
def cap(s, step, rows, patch):
    """step: every which corner of the rim; rows: angles (degrees from the rim plane to the pole)."""
    UVC, UVR = np.array(patch[:2]) / patch[3], patch[2] / patch[3]; k = 1 if s == 'L' else -1; f = g['f'][br]; f = f[V[f][:, :, 0].mean(1) * k > 0]; e, n = np.unique(f, return_counts=True); tip = e[n.argmax()]; rim = V[[x for x in e if x != tip]]; c = rim.mean(0); a = np.arctan2(rim[:, 2] - c[2], (rim[:, 1] - c[1])); rim = rim[np.argsort(a)][::step]; M = len(rim)
    J = g['pos'][ix[f'B_{s}_UpperArm']]; C = np.array([J[0] - k * .004, J[1] + .004, J[2] - .016]); ry, rz = RAD[s]; top = C[0] + k * .066; az = np.arctan2((rim[:, 2] - c[2]) / rz, (rim[:, 1] - c[1]) / ry); v, w = [], []; one = lambda **d: np.array([d.get(n, 0.) for n in names])
    v.append(rim * [1, 1, 1] + [k * .0015, 0, 0]); w.append(np.tile(one(B_Spine1=1.), (M, 1)))
    for r in rows:
        t = np.radians(r); d = np.stack([0 * az, np.cos(az) * ry, np.sin(az) * rz], 1); x0 = rim[:, 0]; u = np.sin(t) ** .9; p = np.where(np.array([True, False, False]), (x0 + (top - x0) * u)[:, None], C + d * np.cos(t) ** .62); b = min(r / 32, 1.); p[:, 1:] = p[:, 1:] * b + (rim[:, 1:] * .97 + c[1:] * .03) * (1 - b); v.append(p)
    s_ = np.cumsum([np.linalg.norm(v[i + 1] - v[i], axis=1) for i in range(len(rows))], 0); m_ = np.minimum(s_ / (s_[-1] * 1.04), 1.) * .96      # from the breastplate over to the collar bone evenly along the way, so no strip has to give more than its share
    for x in m_: w.append((1 - x)[:, None] * one(B_Spine1=1.) + x[:, None] * one(**{f'B_{s}_Clavicle': 1.}))
    v.append(np.array([[top, C[1], C[2]]])); w.append(one(**{f'B_{s}_Clavicle': 1.})[None]); v, w = np.concatenate(v), np.concatenate(w); T = []; R = len(rows) + 1
    for r in range(R - 1):
        for i in range(M): a_, b_, c_, d_ = r * M + i, r * M + (i + 1) % M, (r + 1) * M + (i + 1) % M, (r + 1) * M + i; T += [(a_, b_, c_), (a_, c_, d_)]
    T += [((R - 1) * M + i, (R - 1) * M + (i + 1) % M, R * M) for i in range(M)]; T = np.array(T); nn = np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]])
    if (nn * (v[T].mean(1) - (c - [k * .05, 0, 0]))).sum() < 0: T = T[:, ::-1]; nn = -nn
    N = np.zeros_like(v); [np.add.at(N, T[:, i], nn) for i in range(3)]; N = unit(N); rr = np.r_[np.repeat(1 - np.r_[0., np.asarray(rows)] / 90 * .97, M), 0.]; aa = np.r_[np.tile(az, R), 0.]; uv = np.stack([UVC[0] + UVR * rr * np.cos(aa) * k, 1 - UVC[1] + UVR * rr * np.sin(aa)], 1); return v, T, N, uv, w
LEV = dict(LOD0=(1, (16, 34, 55, 74)), LOD1=(1, (30, 62)), LOD2=(2, (30, 62)), LOD3=(2, (42,))); caps = {}
for l, a in LEV.items():
    for s in 'LR': v, T, N, uv, w = cap(s, *a, PATCH[l]); [caps.__setitem__(f'{l}|{s}|{n}', x) for n, x in dict(v=v, t=T, n=N, uv=uv, w=w).items()]; print(l, s, len(T), 'triangles', len(v), 'corners')
np.savez(O / 'caps.npz', **caps)
for s in 'LR':
    v, T, N, uv, w = (caps[f'LOD0|{s}|{x}'] for x in ('v', 't', 'n', 'uv', 'w')); o, o2, n, pi = len(g['v']), len(g['f']), len(T), len(g['parts']); T_ = T + o; g['parts'] = np.append(g['parts'], f'Shoulder.{s}')
    for a, b in dict(v=v, n=N, f=T_, w=w, part=np.full(len(v), pi), mat=np.full(n, 'pants')).items(): g[a] = np.concatenate([g[a], np.asarray(b).astype(g[a].dtype)])
    q['v'] = np.concatenate([q['v'], v]) if len(q['v']) == o else q['v']
    for a, b in dict(f=T_, uv=uv[T], n=N[T], part=np.full(n, pi), mat=np.full(n, 'pants'), lin=np.zeros(n, bool), inner=np.zeros(n, bool), ri=T_, fid=np.arange(o2, o2 + n)).items(): q[a] = np.concatenate([q[a], np.asarray(b).astype(q[a].dtype)])
np.savez(O / 'rig.npz', **g); np.savez(O / 'geo_Body.npz', **q); print('body now', g['f'].shape, q['f'].shape, q['v'].shape)
