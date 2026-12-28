"""mouth_frames.py [sheet.png]: mouth of LOD1 and LOD2 (work/reduce/u?.npz) against LOD0 in every frame of every clip, camera fixed to the head, six directions. Counts: holes (first face met looks away: the game draws nothing there), tooth or lining more than 3 mm outside LOD0's own mouth, tooth area against LOD0."""
import sys; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
from geo import *; import headpv, src as S0; from PIL import Image, ImageDraw; from scipy.ndimage import binary_dilation
g = np.load(P / 'work/frozen/rig.npz'); pos, R0 = g['pos'], g['R']; j = S0.ix['B_Head']; N = 120; HALF = .05; VIEW = [(0, 0), (-40, 0), (40, 0), (0, -25), (0, 25), (-75, 0)]
HEAD = ('Head', 'Ear', 'Eye', 'Mouth', 'Teeth', 'Gum', 'Tongue')
def mesh(l):
    if l == 0: v, w, f, n = S0.V, S0.W, S0.FC, S0.FN
    else: q = np.load(P / f'work/reduce/u{l}.npz'); v, w, f, n = q['v'], q['w'], q['f'], q['lab'].astype(str)
    k = np.char.startswith(n, HEAD[0]);
    for h in HEAD[1:]: k |= np.char.startswith(n, h)
    f, n = f[k], n[k]; u, i = np.unique(f, return_inverse=True); return v[u], w[u], i.reshape(-1, 3), n
def pose(m, c, k):
    v, w = m[:2]; o = np.zeros_like(v)
    for q in np.flatnonzero(w.max(0) > 0): i = np.flatnonzero(w[:, q] > 0); o[i] += w[i, q, None] * ((v[i] - pos[q]) @ (c[0][k][q] @ R0[q].T).T + c[1][k][q])
    return (o - c[1][k][j]) @ (c[0][k][j] @ R0[j].T) + pos[j]
M = {l: mesh(l) for l in (0, 1, 2)}; tot = {1: [], 2: []}; keep = []; clips = sorted({k.split('|')[0] for k in S0.CLP})
for cl in clips:
    c = S0.CLP[cl + '|R'], S0.CLP[cl + '|p']; res = {1: [], 2: []}
    for k in range(len(c[0])):
        r = {}; im = []
        for l, m in M.items():
            X = pose(m, c, k); T = Tree(X, m[2]); a = []
            for az, el in VIEW:
                o, d = headpv.camera(az, el, 0, 1.672, HALF, N, (0, -.19)); t, i, _ = T.ray(o, d); hit = i >= 0; D_ = np.broadcast_to(d, o.shape); away = np.zeros(len(o), bool); away[hit] = (T.fn[i[hit]] * D_[hit]).sum(1) > .02; lab = np.zeros(len(o), 'U12'); lab[hit] = m[3][i[hit]]; te = np.char.startswith(lab, 'Teeth'); ins = te | np.isin(lab, ['Mouth', 'Tongue', 'GumUp', 'GumLow']); a.append((away & ~(lab == ''), te, ins))
            r[l] = [np.array([x[q] for x in a]).reshape(len(VIEW), N, N) for q in range(3)]
        big = np.array([binary_dilation(x, iterations=int(.003 / (2 * HALF) * N) + 1) for x in r[0][2]])
        for l in (1, 2): inn = r[l][2] if l == 1 else r[l][1]; res[l].append((int((r[l][0]).sum(1).sum(1).max()), int((inn & ~big).sum(1).sum(1).max()), r[l][1][0].sum() / max(r[0][1][0].sum(), 1), int(r[0][0].sum(1).sum(1).max())))
        if k == len(c[0]) // 2 or (cl, k) in (('Attack', 15), ('Death', 57)): keep.append((cl, k, {l: np.concatenate([np.where(r[l][1][q][..., None], [235, 225, 200], np.where(r[l][2][q][..., None], [60, 15, 15], np.where(r[l][0][q][..., None], [255, 0, 255], [120, 140, 170]))) for q in (0, 1, 3)], 1) for l in M}))
    for l in (1, 2): a = np.array(res[l], float); tot[l].append(a); print(f'{cl:9s} {len(a):3d} frames LOD{l}: away-looking px most {a[:, 0].max():.0f} (LOD0 {a[:, 3].max():.0f}), outside the mouth px most {a[:, 1].max():.0f} at {a[:, 1].argmax()}, tooth area {a[:, 2].min() * 100:.0f} to {a[:, 2].max() * 100:.0f} % of LOD0', flush=True)
if len(sys.argv) > 1:
    rows = [np.concatenate([q[2][l] for l in (0, 1, 2)], 1).astype('u1') for q in keep]; im = Image.fromarray(np.concatenate(rows, 0)); d = ImageDraw.Draw(im); [d.text((3, N * i + 2), f'{q[0]} {q[1]}: LOD0, LOD1, LOD2', fill=(255, 255, 0)) for i, q in enumerate(keep)]; im.save(sys.argv[1])
