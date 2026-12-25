"""The dwarf's axe, from the native bitmaps (sta2, fic0): haft of light wood with turned knobs and brass bands, one broad crescent blade, a star of three points on
the back, the middle one long. Frame of the attachment node: origin in the fist, +y along the haft to the head, +x the edge, metres. Writes work/axe.npz (v, f, mat, mats) and
work/axe_clay.glb. python3 axe.py"""
import json, math, struct
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; MATS = ['wood', 'brass', 'steel']
def build(S=12, K=27, rings=None, ka=6, kb=9, bevel=True):
    """vertices, triangles, material per triangle. S sides of the haft, K rows along the blade, rings: which rings of the haft, ka and kb points along the star, bevel=False: the blade tapers straight to its edge and each side of the star is one low pyramid: fewer of them make the far levels (axe_glb.py)."""
    V, F, M = [], [], []
    def add(v, f, m): b = len(V); V.extend(np.asarray(v, float).tolist()); F.extend([[b + i for i in t] for t in f]); M.extend([m] * len(f) if isinstance(m, int) else m)
    # ---- haft: one lathe, closed at both ends
    PR_ = [(-.198, .010, 1), (-.196, .024, 1), (-.186, .0315, 1), (-.170, .0325, 1), (-.160, .027, 1), (-.156, .0225, 0), (-.150, .0200, 0), (.165, .0200, 0), (.170, .0245, 1), (.206, .0245, 1), (.211, .0205, 0), (.256, .0205, 0), (.260, .0290, 2), (.356, .0290, 2), (.361, .0215, 0),
          (.388, .0215, 0), (.392, .0270, 1), (.404, .0320, 1), (.424, .0320, 1), (.436, .0260, 1), (.439, .0165, 2), (.449, .0125, 2)]
    PR = [PR_[i] for i in rings] if rings else PR_
    a = np.linspace(0, 2 * math.pi, S, endpoint=False) + math.pi / S; v = [(math.cos(t) * r, y, math.sin(t) * r) for y, r, _ in PR for t in a]; f, m = [], []
    for i in range(len(PR) - 1):
        for s in range(S): q = (i * S + s, (i + 1) * S + s, (i + 1) * S + (s + 1) % S, i * S + (s + 1) % S); f += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]; m += [PR[i][2] if PR[i][2] == PR[i + 1][2] else (0 if 0 in (PR[i][2], PR[i + 1][2]) and abs(PR[i][1] - PR[i + 1][1]) < .003 else max(PR[i][2], PR[i + 1][2]))] * 2
    n = len(PR); v += [(0, PR[0][0], 0), (0, PR[-1][0] + .002, 0)]
    for s in range(S): f += [(n * S, s, (s + 1) % S), (n * S + 1, (n - 1) * S + (s + 1) % S, (n - 1) * S + s)]; m += [PR[0][2], PR[-1][2]]
    add(v, f, m)
    # ---- crescent
    YB = .308;  t = np.linspace(-1, 1, K); t = np.sign(t) * np.abs(t) ** .92; an = np.radians(88) * t; out = np.c_[.034 + .137 * np.cos(an) ** .92, .168 * np.sin(an)]; out[0], out[-1] = (.030, -.172), (.030, .172)
    kt = np.array([0, .16, .30, .42, .56, .70, .84, .95, 1]); kx = np.array([.020, .020, .023, .046, .066, .074, .066, .046, .031]); ky = np.array([0, .018, .033, .043, .062, .091, .127, .157, .171]); inn = np.c_[np.interp(np.abs(t), kt, kx), np.sign(t) * np.interp(np.abs(t), kt, ky)]
    d = np.linalg.norm(out - inn, axis=1); w = np.minimum(.5, .030 / np.maximum(d, 1e-6))[:, None]; bev = out * (1 - w) + inn * w; th_i = np.interp(np.abs(t), [0, .3, .7, 1], [.0095, .0090, .0055, .0012]); th_b = np.interp(np.abs(t), [0, .7, .95, 1], [.0052, .0045, .0020, .0010])
    rows = [np.c_[inn[:, 0], inn[:, 1] + YB, th_i], np.c_[bev[:, 0], bev[:, 1] + YB, th_b], np.c_[out[:, 0], out[:, 1] + YB, 0 * t], np.c_[bev[:, 0], bev[:, 1] + YB, -th_b], np.c_[inn[:, 0], inn[:, 1] + YB, -th_i]]; f = []; rows = rows if bevel else rows[::2]; z_ = len(rows)
    for r in range(z_):
        for i in range(K - 1): q = (r * K + i, r * K + i + 1, (r + 1) % z_ * K + i + 1, (r + 1) % z_ * K + i); f += [(q[0], q[2], q[1]), (q[0], q[3], q[2])]
    add(np.concatenate(rows), f, 2)
    # ---- star on the back: half outline mirrored, thin edges, a ridge along the points
    def arc(p, q, bow, k): u = np.linspace(0, 1, k); p, q = np.array(p), np.array(q); d_ = q - p; n_ = np.array([-d_[1], d_[0]]); return p + np.outer(u, d_) + np.outer(np.sin(math.pi * u) * bow, n_)
    h = np.concatenate([arc((-.020, .034), (-.072, .100), .16, ka)[:-1], arc((-.072, .100), (-.225, .0), .20, kb)]); o = np.concatenate([h, h[:-1][::-1] * [1, -1]]); cen = np.array([-.062, 0.]); skel = lambda p: np.array([p[0] * .62 + cen[0] * .38, p[1] * .30]) if p[0] < -.10 else np.array([p[0] * .80 + cen[0] * .20, p[1] * .66]) if p[0] < -.045 else np.array([p[0], p[1] * .72])
    i_ = np.array([skel(p) for p in o]); hz = .0085 - .0075 * np.clip((np.linalg.norm(i_ - cen, axis=1) - .03) / .09, 0, 1); n = len(o); mid = np.array([[-.022, 0], [-.062, 0], [-.105, 0], [-.150, 0]])
    v = np.concatenate([np.c_[o[:, 0], o[:, 1] + YB, 0 * o[:, 0]], np.c_[i_[:, 0], i_[:, 1] + YB, hz], np.c_[i_[:, 0], i_[:, 1] + YB, -hz]]); f = []
    for i in range(n - 1): f += [(i, n + i, n + i + 1), (i, n + i + 1, i + 1), (i, 2 * n + i + 1, 2 * n + i), (i, i + 1, 2 * n + i + 1)]
    for i in range(n // 2): j = n - 1 - i; f += [(n + i, n + j, n + i + 1), (n + i + 1, n + j, n + j - 1), (2 * n + i, 2 * n + i + 1, 2 * n + j), (2 * n + i + 1, 2 * n + j - 1, 2 * n + j)] if i + 1 < j - 1 else []
    if not bevel: v = np.concatenate([np.c_[o[:, 0], o[:, 1] + YB, 0 * o[:, 0]], [[cen[0] + .010, YB, .0085], [cen[0] + .010, YB, -.0085]]]); f = [t for i in range(n - 1) for t in ((i, n, i + 1), (i, i + 1, n + 1))]      # far levels: the outline and one point on each side
    add(v, f, 2)
    V = np.array(V); F = np.array(F); M = np.array(M); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ok = np.linalg.norm(fn, axis=1) > 1e-9; F, M, fn = F[ok], M[ok], fn[ok]
    # outward: haft away from the axis, blades away from z = 0
    c = V[F].mean(1); isb = np.arange(len(F)) >= 0; sg = np.where((M == 2) & (np.hypot(c[:, 0], c[:, 2]) > .0291), fn[:, 2] * np.sign(c[:, 2]), fn[:, 0] * c[:, 0] + fn[:, 2] * c[:, 2]); sg = np.where((c[:, 1] < -.196) | (c[:, 1] > .447), fn[:, 1] * np.sign(c[:, 1]), sg); F[sg < 0] = F[sg < 0][:, ::-1]
    return V, F, M, int((sg < 0).sum())
if __name__ == '__main__':
    V, F, M, turned_ = build()
    np.savez(P / 'work/axe.npz', v=V, f=F, mat=M, mats=np.array(MATS)); print('AXE', len(V), 'verts', len(F), 'tris', V.min(0).round(3), V.max(0).round(3), 'turned', turned_)
    # ---- clay GLB
    v3 = V[F].reshape(-1, 3).astype('f4'); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None]; n3 = np.repeat(fn, 3, 0).astype('f4'); col = np.array([(.45, .28, .10), (.55, .36, .10), (.40, .42, .45)], 'f4')[M]; c3 = np.repeat(col, 3, 0); bl = v3.tobytes() + n3.tobytes() + c3.tobytes(); k = len(v3) * 12
    D = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='Axe', mesh=0)], meshes=[dict(primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, COLOR_0=2))])], buffers=[dict(byteLength=len(bl))], bufferViews=[dict(buffer=0, byteOffset=i * k, byteLength=k) for i in range(3)], accessors=[dict(bufferView=i, componentType=5126, count=len(v3), type='VEC3', **(dict(min=v3.min(0).tolist(), max=v3.max(0).tolist()) if i == 0 else {})) for i in range(3)])
    js = json.dumps(D).encode(); js += b' ' * (-len(js) % 4); (P / 'work/axe_clay.glb').write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(bl)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bl), 0x004E4942) + bl)
