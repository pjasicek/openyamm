"""Shared by build_far.py, transfer_far.py and line.py: part of every rig triangle, which triangles are the inner shell or the rim of thin cloth, places in the GLB's axes (y up)."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/frozen/rig.npz'); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); PN = np.array([str(x) for x in g['parts']]); keep = PN[g['part'][g['f'][:, 0]]] != 'Dagger'; F = g['f'][keep]; fp = PN[g['part'][F[:, 0]]]; V0 = g['v']; V = V0 @ C.T; J = [str(x) for x in g['names']]
T0 = V0[F]; N0 = np.cross(T0[:, 1] - T0[:, 0], T0[:, 2] - T0[:, 0]); N0 /= np.maximum(np.linalg.norm(N0, axis=1), 1e-12)[:, None]; FN = N0 @ C.T; CEN = V[F].mean(1); tree = cKDTree(CEN)
q = {w: np.load(P / f'work/geo_{w}.npz') for w in ('Body', 'Head')}; fid0 = np.flatnonzero(keep); back = np.full(len(g['f']), -1); back[fid0] = np.arange(len(F)); LIN = np.zeros(len(F), bool); b = q['Body']; LIN[back[b['fid'][b['lin']]]] = True
def radial(c, a=None, b_=None):
    if a is None: r = c - np.array([0, -.03, 0]); r[:, 2] = 0
    else: p, e = g['pos'][J.index(a)], g['pos'][J.index(b_)]; t = np.clip((c - p) @ (e - p) / ((e - p) @ (e - p)), 0, 1); r = c - p - t[:, None] * (e - p)
    return r / np.maximum(np.linalg.norm(r, axis=1), 1e-9)[:, None]
c0 = T0.mean(1); IN = LIN.copy(); THIN = LIN.copy()
for n in np.unique(fp):
    m = fp == n; s = n.split('.')[-1][0] if '.' in n else ''
    if n.startswith(('Skirt', 'Lapel', 'Collar')): r = radial(c0[m])
    elif n.startswith('Cuff'): r = radial(c0[m], f'B_{s}_Forearm', f'B_{s}_Hand')
    elif n.startswith('Boot') and n.endswith('_cuff'): r = radial(c0[m], f'B_{s}_Calf', f'B_{s}_Foot')
    else: continue
    IN[m] |= (N0[m] * r).sum(1) < .15
OUT = ~IN; LINED = np.char.startswith(fp, 'Skirt') | np.char.startswith(fp, 'Cap') | np.char.startswith(fp, 'Vest') | np.char.startswith(fp, 'Lapel') | np.char.startswith(fp, 'Collar') | np.char.endswith(fp, '_cuff')
def label(points, faces):
    """rig triangle at the same place that faces the same way"""
    t = points[faces]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; d, i = tree.query(t.mean(1), k=4); return i[np.arange(len(t)), (d + 1e-3 * ((FN[i] * n[:, None]).sum(2) < 0)).argmin(1)]
used = np.unique(F); vtree = cKDTree(V[used]); vpart = np.empty(len(V), object); vpart[F.ravel()] = np.repeat(fp, 3)
def far(points, faces):
    """Part name of each triangle of a reduced level, read from its corners: they are LOD0 vertices. (label() goes by the nearest LOD0 triangle centre; on large triangles that was another garment: 8 % of LOD2, 13 % of LOD3.)"""
    s = [set(vpart[used[h]]) for h in vtree.query_ball_point(points, 2e-5)]; near = label(points, faces); out = []
    for k, (a, b, c) in enumerate(faces):
        q = s[a] & s[b] & s[c]; out.append(next(iter(q)) if len(q) == 1 else fp[near[k]] if not q or fp[near[k]] in q else sorted(q)[0])
    return np.array(out)
def light():
    """how open each rig triangle lies at LOD0 (baked occlusion, 0 to 1)"""
    from PIL import Image
    k4 = np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]])[None, :, :, None] / 6; out = np.ones(len(F))
    for w in ('Body', 'Head'):
        h = q[w]; ao = np.asarray(Image.open(P / f'work/{w}_ao.png').convert('L'), float) / 255; s = len(ao); uv = h['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; pts = (uv[:, None] * k4).sum(2); f = back[h['fid']]; k = f >= 0
        out[f[k]] = ao[np.clip((pts[..., 1] * s).astype(int), 0, s - 1), np.clip((pts[..., 0] * s).astype(int), 0, s - 1)].mean(1)[k]
    return out
