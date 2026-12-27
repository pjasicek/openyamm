"""Winding check on a finished GLB, every mesh in it (LOD0 to LOD3, shadow meshes, axe): winding_glb.py <glb> [...]. The game draws only faces whose winding looks at the camera. Exit 1 on a FAIL. Per mesh, in the rest pose:
  same way    edges that two triangles run through in the same direction beyond the pairs of a two-sided sheet: a triangle turned over inside a surface
  inside out  connected pieces that enclose space and have a negative volume. Pieces with open edges enclose nothing, so a negative one is only listed as hollow (the mouth, what is left of the skull behind beard and band); back first judges them
  normals     triangles whose stored normals look away from their winding
  back first  share of the figure's outline, from 26 directions, where the nearest surface is a face turned away: there one looks through a gap or a reversed face into the model"""
import json, struct, sys
import numpy as np
def read(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[a['componentType']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', 0); z = np.dtype(t).itemsize * c
        if s and s != z: return np.stack([np.frombuffer(B, t, c, o + k * s) for k in range(a['count'])])
        return np.frombuffer(B, t, a['count'] * c, o).reshape(-1, c)
    for m in d['meshes']:
        V, N, F, k = [], [], [], 0
        for p in m['primitives']: v = acc(p['attributes']['POSITION']); V.append(v); N.append(acc(p['attributes']['NORMAL']) if 'NORMAL' in p['attributes'] else np.zeros_like(v)); F.append(acc(p['indices']).reshape(-1, 3).astype(int) + k); k += len(v)
        yield m['name'], np.concatenate(V).astype(float), np.concatenate(N).astype(float), np.concatenate(F)
def first(V, F, d, px=360):
    d = d / np.linalg.norm(d); u = np.cross(d, [0, 1, .01]); u /= np.linalg.norm(u); w = np.cross(u, d); a, b, z = V @ u, V @ w, V @ d; s = px / max(np.ptp(a), np.ptp(b)); a, b = (a - a.min()) * s, (b - b.min()) * s; Z = np.full((px + 2, px + 2), np.inf); S = np.zeros((px + 2, px + 2), int)
    for t in F:
        x, y, q = a[t], b[t], z[t]; det = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
        if abs(det) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(int(np.ceil(x.min())), int(x.max()) + 1), np.arange(int(np.ceil(y.min())), int(y.max()) + 1))
        if not X.size: continue
        i = ((X - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (Y - y[0])) / det; j = ((x[1] - x[0]) * (Y - y[0]) - (X - x[0]) * (y[1] - y[0])) / det; m = (i >= 0) & (j >= 0) & (i + j <= 1); D = q[0] + i * (q[1] - q[0]) + j * (q[2] - q[0]); yy, xx, D = Y[m], X[m], D[m]; near = D < Z[yy, xx] - 1e-7; Z[yy[near], xx[near]] = D[near]
        n = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]) @ d; S[yy[near], xx[near]] = 1 if n < 0 else -1
    return int((S != 0).sum()), int((S < 0).sum())
bad = 0; DIRS = [np.array([x, y, z], float) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]
for f in sys.argv[1:]:
    print(f)
    for name, V, N, F in read(f):
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); A = np.linalg.norm(fn, axis=1); F, fn, A = F[A > 1e-10], fn[A > 1e-10], A[A > 1e-10]; w = np.unique(np.round(V, 5), axis=0, return_inverse=True)[1].ravel()[F]; p = np.arange(w.max() + 1)
        def r(i):
            while p[i] != i: p[i] = p[p[i]]; i = p[i]
            return i
        for t in w: a, b, c = map(r, t); p[b] = a; p[r(c)] = a
        root = np.array([r(t[0]) for t in w]); key = np.sort(w, 1); twin = np.unique(key, axis=0, return_inverse=True, return_counts=True); two = twin[2][twin[1].ravel()] > 1; e = np.concatenate([w[~two][:, [0, 1]], w[~two][:, [1, 2]], w[~two][:, [2, 0]]]); same = len(e) - len(np.unique(e, axis=0)); inv, hollow = [], []
        for q in np.unique(root):
            k = root == q; T = V[F[k]] - V[F[k]].mean((0, 1)); vol = np.einsum('ij,ij->', T[:, 0], np.cross(T[:, 1], T[:, 2])) / 6 * 1e6
            ed = w[k]; es = set(map(tuple, np.concatenate([ed[:, [0, 1]], ed[:, [1, 2]], ed[:, [2, 0]]]))); op = sum((y_, x_) not in es for x_, y_ in es)
            if vol < -1 and op: hollow.append(int(k.sum()))
            elif vol < -1: inv.append((int(k.sum()), round(float(vol), 1), V[F[k]].mean((0, 1)).round(2).tolist()))
        shade = np.abs(N).sum() > 0; away = int(((N[F].mean(1) * fn).sum(1) / A < -.05).sum()) if shade else 0; tot, back = np.sum([first(V, F, d) for d in DIRS], 0); shadow = 'hadow' in name; fail = bool(inv) or away > .002 * len(F) + 1; bad += fail and not shadow
        print(f'  {name:16s} {len(F):6d} triangles | same way {same:3d} | inside out {len(inv)} {inv[:3] if inv else ""} | open and hollow {hollow} | normals away {away} | back first {back / tot * 100:.2f} % {"FAIL" if fail else "ok"}')
print('WINDING', 'FAIL' if bad else 'ok'); sys.exit(bool(bad))
