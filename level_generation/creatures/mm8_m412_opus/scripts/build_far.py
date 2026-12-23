"""The shared build_lods.py with a triangle budget per garment, called by repair_run.py with build_lods.py's arguments (LOD2 and LOD3).
The plain collapse knows only the rest pose and all parts at once: sash, belt, trousers and cuffs went their own ways, and as soon as the hips bent the trousers and the belt cut pieces out of the
sash, and the cuffs' hems turned ragged (seen in the game with frozen frames, 2026-12-23). Here
- sash, belt and buckle keep their rings (all three hang rigidly on the pelvis), and trousers and shirt that lie under the sash are left out: nothing is there to come through;
- cloth that bends (trousers, shirt, sash ends) is reduced with its error summed over poses of all clips (posed.py);
- cuffs, boot cuffs and the hook keep triangles of their own; the rest shares what is left as before."""
import json, os, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import numpy as np
from scipy.spatial import cKDTree
import build_lods as b, posed
g = np.load(P / 'work/rig.npz'); N = np.array([str(x) for x in g['parts']]); fp = N[g['part'][g['f'][:, 0]]]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); plain = b.collapse      # C: export.py's axes
V = g['v'] @ C.T; T3 = V[g['f']]; nrm = lambda t: (lambda n: n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12))(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); FN = nrm(T3); ft = cKDTree(T3.mean(1))
# part: triangles at LOD2, at LOD3, weight of its open edges, how: 'move' over the clips' poses, 'rest' in the rest pose, 'plain' with the shared collapse
PLAN = {'Collar': (100, 76, 1., 'plain'), 'Sash': (180, 110, 2., 'rest'), 'Belt': (90, 90, 2., 'rest'), 'Buckle': (30, 12, 0., 'rest'), 'Knot': (30, 16, .5, 'rest'), 'Tail_long': (64, 30, 6., 'move'), 'Tail_short': (32, 16, 6., 'move'),
        'Trousers': (240, 144, 1., 'move'), 'Shirt': (270, 160, 1., 'move'), 'Cuff.L': (130, 84, 3., 'rest'), 'Cuff.R': (124, 80, 3., 'rest'), 'Boot.L_cuff': (56, 34, 3., 'rest'), 'Boot.R_cuff': (56, 34, 3., 'rest'), 'Hook': (70, 40, 0., 'rest'), 'Hook_cup': (50, 24, .5, 'rest')}
REST = (240, 140)                                          # all that is left of the body: hand and boots
for k_, v_ in json.loads(os.environ.get('FARSET', '{}')).items():
    if k_ == 'REST': REST = tuple(v_)
    else: PLAN[k_] = tuple(v_)
def label(points, faces):
    """Part of each triangle: the rig triangle at the same place that faces the same way."""
    t = points[faces]; n = nrm(t); d, i = ft.query(t.mean(1), k=4); i = i[np.arange(len(t)), (d + 1e-3 * ((FN[i] * n[:, None]).sum(2) < 0)).argmin(1)]; return np.where(d[:, 0] > 1e-3, np.where(t.mean(1)[:, 0] > 0, 'Cuff.L', 'Cuff.R'), fp[i]), d[:, 0]      # not in the rig file: plug.py's rings that close the sleeves. They hang on the cuff's rim and are reduced with it, or the rim opens
def outer(points, f):
    """The side of the belt that shows: its inner side and edges lie on the sash."""
    t = points[f]; s = V[np.unique(g['f'][fp == 'Belt'])]; d = t.mean(1) - (s.min(0) + s.max(0)) / 2; d[:, 1] = 0; return (nrm(t) * d).sum(1) > .5 * np.linalg.norm(d, axis=1)
def under(points, f):
    """Trousers and shirt triangles that lie wholly behind the sash: every corner between its lower and upper edge, a margin inside. The sleeves hang at the same height in the rest pose, hence the limit to the side."""
    s = V[np.unique(g['f'][fp == 'Sash'])]; az = lambda p: np.arctan2(p[:, 0], p[:, 2] - s[:, 2].mean()); a, A = az(points[f].reshape(-1, 3)), az(s); d = np.abs((a[:, None] - A + np.pi) % (2 * np.pi) - np.pi) < .35
    lo = np.where(d, s[:, 1], 9.).min(1); hi = np.where(d, s[:, 1], -9.).max(1); q = points[f].reshape(-1, 3); y = q[:, 1]; body = np.abs(q[:, 0]) < np.abs(s[:, 0]).max() + .01; return (body & (y > lo + .022) & (y < hi - .012)).reshape(-1, 3).all(1)
clips = np.load(P / 'work/clips.npz'); INV = g['R'].transpose(0, 2, 1); W = g['w']
def poses(idx):
    out = [g['v'][idx]]
    for c in ('Walking', 'Running', 'Attack', 'Hit', 'Death'):
        R, p = clips[c + '|R'], clips[c + '|p']
        for k in np.linspace(0, len(R) - 1, 7 if c == 'Death' else 5).astype(int)[1:]: A = R[k] @ INV; t = p[k] - np.einsum('jab,jb->ja', A, g['pos']); out.append(np.einsum('vj,jab,vb->va', W[idx], A, g['v'][idx], optimize=True) + W[idx] @ t)
    return np.array(out) @ C.T
HEAD = json.loads(os.environ.get('HEADSET', '{}'))          # {part: [LOD2, LOD3, weight of its open edges]}: the head by parts too; parts not named are left out (the bake paints them). Without it the shared collapse as before
def head(points, faces, lab, target):
    """Scarf, its tails, face, patch and eye keep budgets of their own, or the tails thin out and holes open at the eye patch and the temple. Loose splinters of skin under the lids and under the scarf go."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    far = target / len(faces) < float(os.environ.get('FARLIMIT', .13)); _, w = np.unique(points.round(6), axis=0, return_inverse=True); T = w.reshape(-1)[faces]; e = np.vstack([T[:, :2], T[:, 1:]]); c = connected_components(coo_matrix((np.ones(len(e)), e.T), shape=(w.max() + 1,) * 2))[1][T[:, 0]]; out = []
    for n, (a, z, border) in HEAD.items():
        f = faces[(lab == n) & ((n != 'Skin') | (np.bincount(c)[c] >= 200))]; m = z if far else a
        if m <= 0: continue
        u, i = np.unique(f, return_inverse=True); f = u[posed.collapse(np.asarray(points[u][None], float), i.reshape(-1, 3), m, border)] if len(f) > m else f; out.append(f); print('HEAD', 'LOD3' if far else 'LOD2', n, '->', len(f))
    return np.vstack(out)
def shown(points, f):
    """The side of the collar that can be seen (outside of the fall, inside of the stand), by rays against the whole body in the rest pose. The collar is a thin closed sheet; reduced as a whole its two sides cross, its volume
    turns negative and the shared build throws it away (the LOD3 of 2026-12-23 had no collar). Only used with a head plan (HEADSET)."""
    r = np.arange(120) + .5; z = 1 - 2 * r / 120; a = r * 2.399963; D = np.stack([np.sqrt(1 - z * z) * np.cos(a), z, np.sqrt(1 - z * z) * np.sin(a)], 1); t = points[f]; n = nrm(t); o = t.mean(1) + .0015 * n; hit = np.zeros(len(f)); A, E1, E2 = T3[:, 0], T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0]
    for d in D:
        k = np.flatnonzero(n @ d > .15)
        if not len(k): continue
        h = np.cross(d, E2); de = (E1 * h).sum(1); ok = np.abs(de) > 1e-14; h, de, A_, e1, e2 = h[ok], de[ok], A[ok], E1[ok], E2[ok]; s = o[k][:, None] - A_; u = (s * h).sum(2) / de; q = np.cross(s, e1); v = (q @ d) / de; w = (q * e2).sum(2) / de; hit[k] += ~((u >= 0) & (v >= 0) & (u + v <= 1) & (w > 1e-4)).any(1)
    e = {}; [e.setdefault(frozenset((x[i], x[(i + 1) % 3])), []).append(j) for j, x in enumerate(f.tolist()) for i in range(3)]; near = [[] for _ in f]; [(near[p[0]].append(p[1]), near[p[1]].append(p[0])) for p in e.values() if len(p) == 2]; k = hit >= 4
    for _ in range(3): k = np.array([(k[i] + k[near[i]].sum()) * 2 > 1 + len(near[i]) if near[i] else k[i] for i in range(len(f))])
    return k
def collapse(points, faces, target, weight=0.0):
    lab, d = label(points, faces)
    if not (lab == 'Trousers').any(): return head(points, faces, lab, target) if HEAD else plain(points, faces, target, weight)
    assert np.median(d) < 1e-4; far = target / len(faces) < float(os.environ.get('FARLIMIT', .13)); out = []; left = np.ones(len(faces), bool); gone = np.isin(lab, ['Trousers', 'Shirt']) & under(points, faces) | (lab == 'Buckle_pin') | (lab == 'Belt') & ~outer(points, faces); left &= ~gone; print('UNDER THE SASH', gone.sum())
    for x in 'LR':
        if f'Boot.{x}' in PLAN: lab[np.isin(lab, [f'Boot.{x}_{y}' for y in ('sole', 'ball', 'heel')])] = f'Boot.{x}'      # a boot with a budget of its own takes its sole along
    for n, (a, z, border, how) in PLAN.items():
        k = left & (lab == n); left &= ~k; f = faces[k]; m = z if far else a
        if n == 'Collar' and HEAD: f = f[shown(points, f)]
        if m <= 0 or not len(f): continue
        if len(f) > m:
            u, w = np.unique(f, return_inverse=True); X = points[u][None]
            if how == 'move': rv = np.unique(g['f'][fp == n]); d, i = cKDTree(V[rv]).query(points[u]); assert np.median(d) < 1e-4, n; X = poses(rv[i])
            f = plain(points, f, m) if how == 'plain' else u[posed.collapse(np.asarray(X, float), w.reshape(-1, 3), m, border)]
        out.append(f); print('LOD3' if far else 'LOD2', n, k.sum(), '->', len(f))
    f = plain(points, faces[left], REST[far], weight) if REST[far] < left.sum() else faces[left]; print('REST', left.sum(), '->', len(f)); return np.vstack([*out, f])
if __name__ == '__main__':
    b.collapse = collapse; b.main()
