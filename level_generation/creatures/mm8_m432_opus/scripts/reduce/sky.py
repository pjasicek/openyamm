"""sky.py <level 1-3> <name=model.glb> ... [step=1] [clips=Walking,Running]: holes as the game shows them, on every frame of every clip, eight sides from eye height, rays half a shown pixel apart. Per ray: `sky` = only faces from
behind are met, so one sees through the model; `deep` = a face from behind first and the next front face more than 25 mm later, so one looks into the model. Connected rays inside the outline are one spot; spots of a pixel or more count (four rays).
backs=<n>: the model is work/lod/built.glb without twins; the n faces through whose back most such rays go are written to work/lod/<level>_backs.npz (reversed twins for lods.py)."""
import os, sys; from pathlib import Path; from collections import Counter; import numpy as np; from scipy import ndimage; from multiprocessing import get_context
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]; from glblib import Glb; from nb import Tree
l = sys.argv[1]; o = dict(a.split('=', 1) for a in sys.argv[2:]); step = int(o.pop('step', 1)); backs = int(o.pop('backs', 0)); only = o.pop('clips', '').split(',') if 'clips' in o else None; H = {'0': .0025, '1': .0025, '2': .0066, '3': .0165}[l]
def job(j):
    an, s = j; V, F = mesh(an, s); cnt = np.zeros(len(F)); N = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); r = []
    for az in range(0, 360, 45):
        z, e = np.radians(az), np.radians(5); D = -np.array([np.sin(z) * np.cos(e), np.sin(e), np.cos(z) * np.cos(e)]); u = np.cross(D, [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(u, D); U, Q = V @ u, V @ w; gx, gy = np.meshgrid(np.arange(U.min() - 2 * H, U.max() + 2 * H, H), np.arange(Q.min() - 2 * H, Q.max() + 2 * H, H)); O = gx.reshape(-1, 1) * u + gy.reshape(-1, 1) * w + D * ((V @ D).min() - .1); f_ = N @ D < 0; A, Bk = np.flatnonzero(f_), np.flatnonzero(~f_); tf, a_, _u = Tree(V, F[A]).rays(O, D, 9.); tb, b_, _u = Tree(V, F[Bk]).rays(O, D, 9.); tf = np.where(a_ < 0, 9., tf); tb = np.where(b_ < 0, 9., tb); first = np.where(tb < tf - .001, Bk[b_], np.where(a_ >= 0, A[a_], -1)); gap = np.where(tb < tf - .001, np.where(a_ < 0, 9., tf - tb), -1)
        hit = (first >= 0).reshape(gx.shape); sky = ((first >= 0) & (gap == 9)).reshape(gx.shape); deep = ((first >= 0) & (gap > .025) & (gap < 9)).reshape(gx.shape); hull = ndimage.binary_erosion(ndimage.binary_fill_holes(hit)); fi = first.reshape(gx.shape); np.add.at(cnt, fi[sky], 1.); np.add.at(cnt, fi[deep], .5)
        for kind, I in (('sky', sky & hull), ('deep', deep & hull)):
            lab, k = ndimage.label(I)
            for c, m in enumerate(np.bincount(lab.ravel())[1:], 1):
                if m >= 4: q = fi[lab == c]; r.append((kind, int(m), an, round(s, 3), az, bone[W[F[q[0], 0]]]))
    return r, int(hit.sum()), cnt
for nme, path in o.items():
    g = Glb(path); m = next(m for m in g.d['meshes'] if m['name'].endswith(f'_LOD{l}') or (l == '0' and m is g.d['meshes'][0])); F, W, off, PR = [], [], 0, []; bone = [g.d['nodes'][j]['name'] for j in g.d['skins'][0]['joints']]
    for p in m['primitives']: a = p['attributes']; X = g.acc(a['POSITION']).astype(float); J, w = g.acc(a['JOINTS_0']).astype(int), g.acc(a['WEIGHTS_0']).astype(float); PR.append((X, J, w)); F.append(g.acc(p['indices']).reshape(-1, 3).astype(int) + off); W.append(np.take_along_axis(J, w.argmax(1)[:, None], 1)[:, 0]); off += len(X)
    F = np.concatenate(F); W = np.concatenate(W); X, J, w = (np.concatenate(x) for x in zip(*PR))
    def mesh(an, s): S = g.pose(g.frame(an, s))[0]; return np.einsum('vk,vkab,vb->va', w, S[J][:, :, :3], np.c_[X, np.ones(len(X))]), F
    jobs = [(x['name'], float(s)) for x in g.d['animations'] if not only or x['name'] in only for s in (np.unique(np.concatenate([g.acc(q['input']).ravel() for q in x['samplers']]).round(4))[::step] if x['name'] != 'Dead' else [0.])]
    with get_context('fork').Pool(8) as pool: R = pool.map(job, jobs, 4)
    S = [x for r in R for x in r[0]]; tot = sum(r[1] for r in R)
    for kind in ('sky', 'deep'): q = [x for x in S if x[0] == kind]; c = Counter(); b = Counter(); [c.update({x[2]: x[1]}) or b.update({x[5]: x[1]}) for x in q]; print(f'LOD{l} {nme} {len(F)} tri, {len(jobs)} frames, {tot} rays | {kind}: rays {sum(x[1] for x in q)} spots {len(q)} largest {max([x[1] for x in q], default=0)}', dict(c.most_common()), dict(b.most_common(6)), [x[1:] for x in sorted(q, reverse=True)[:4]], flush=True)

    if backs:
        W_ = Path(os.environ.get('LOD_DIR', Path(__file__).resolve().parents[2] / 'work/lod')); c = sum(r[2] for r in R); T = np.load(W_ / f'LOD{l}_all.npy'); assert len(T) == len(F); q = np.argsort(-c)[:backs]; q = q[c[q] > 3]; np.savez(W_ / f'LOD{l}_backs.npz', backs=T[q][:, [0, 1, 3, 2, 4]]); print(f'BACKS LOD{l}: {len(q)} twins take {c[q].sum():.0f} of {c.sum():.0f} rays; with 30, 50, 70, 90, 120 twins', [round(np.sort(c)[::-1][:k].sum() / max(c.sum(), 1), 2) for k in (30, 50, 70, 90, 120)])
