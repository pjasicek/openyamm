"""gear_lods.py: the shared weapon_lods.py at the sizes of this figure's gear (a corpse's gear takes its level by its own size: 825, 330, 132 px; a living carrier shows it smaller).
weapon_lods.py <weapon.glb> <steps.npz of weapon_steps.py>[,<steps of weapon_follow.py>] <out.glb> <LOD1> <LOD2> <LOD3> [--keep 1,2] [--min piece:level:n,..]: far levels of a rigid held weapon from its LOD0, on LOD0's own texture coordinates. Every connected piece was reduced alone over a ladder of counts;
each step is drawn at the largest size at which the weapon itself is shown at that level (550, 220, 88 px: an attachment takes its level by its own size), from 26 sides, and the triangles are shared out so that the summed error (outline 2, moved surface, turned shading and moved texture up to .5 each) is smallest.
--keep: these levels stay as they are. Prints the error of the old levels by the same measure. No shadow levels: a weapon had none, the engine draws the colour level."""
import argparse, copy, json, sys, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parents[3] / 'mm7_m170_opus/scripts/reduce'; sys.path[:0] = [str(H), str(H.parents[2] / 'lod_repair_claude/scripts'), str(H.parents[4] / 'tools')]
import rd; from glb import Glb; from build_actor_lods import append_accessor, read_glb, write_glb; from splice_lods import compact
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def cams(P):
    lo, hi = P.min(0), P.max(0); D = [np.array(d, float) / np.linalg.norm(d) for d in np.ndindex(3, 3, 3) for d in [[x - 1 for x in d]] if any(d)]; out = []
    for d in D: up = [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0]; u = unit(np.cross(up, d)); out.append((u, np.cross(d, u), d))
    return out, (lo + hi) / 2, float(np.linalg.norm(hi - lo))
def picture(P, F, X, cam, mid, s, h, N): q = P - mid; z, i, b = rd.raster(np.c_[q @ cam[0] * s + h / 2, -(q @ cam[1]) * s + h / 2, -(q @ cam[2]) * s], F, h, h); return i, b, F, np.c_[P, X], N
def error(A, B, s):      # outline 2, moved surface up to .5, turned shading up to .5
    a, b = A[0] >= 0, B[0] >= 0; k = np.flatnonzero(a & b)
    def at(i, w, F, X, N): f = F[i[k]]; w = np.c_[w[k], 1 - w[k].sum(1)][:, :, None]; return (w * X[f]).sum(1), unit((w * N[f]).sum(1))
    (x, n), (y, m) = at(*A), at(*B); return 2. * (a != b).sum() + (.5 * np.minimum(np.linalg.norm((x - y)[:, :3], axis=1) * s / 3, 1)).sum() + (.5 * np.minimum(np.linalg.norm((x - y)[:, 3:], axis=1) * 1024 / 24, 1)).sum() + (.5 * np.minimum(np.degrees(np.arccos(np.clip((n * m).sum(1), -1, 1))) / 60, 1)).sum()
def main():
    a = argparse.ArgumentParser(); a.add_argument('src'); a.add_argument('steps'); a.add_argument('--min', default=''); a.add_argument('--lod0', default='', help='piece:count:file number, ...'); a.add_argument('out'); a.add_argument('counts', nargs=3, type=int); a.add_argument('--keep', default=''); a = a.parse_args(); kept = {int(x) for x in a.keep.split(',') if x}; g = Glb(a.src); mesh = g.d['meshes'][0]; assert len(mesh['primitives']) == 1; p = copy.deepcopy(mesh['primitives'][0]); P, N, U = (g.acc(p['attributes'][k]).astype(float) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0')); F = g.acc(p['indices']).reshape(-1, 3).astype(int)
    L = {}
    for e, z, k in [(e, z, k) for e, z in enumerate(map(np.load, a.steps.split(','))) for k in z.files]:
        i, n, c = k.split('|')
        if c == 'p': L.setdefault(int(i), {(0, 0): (np.zeros((0, 3, 3)), np.zeros((0, 3, 3)), np.zeros((0, 3, 2)))})[int(n), e] = tuple(z[f'{i}|{n}|{c}'] for c in 'pnu')
    ids = sorted(L); low = {(int(i), int(l)): int(n) for i, l, n in (x.split(':') for x in a.min.split(',') if x)}
    C, mid, dia = cams(P); print(len(F), 'triangles', len(ids), 'pieces', {i: max(L[i])[0] for i in ids}, 'diameter', round(dia, 3)); doc, binary = read_glb(Path(a.src)); binary = bytearray(binary); base = doc['meshes'][0]; old = base.get('extras', {}).get('openyamm_lods', [])
    def acc(x, comp, typ, mm=False): x = np.ascontiguousarray(x); e = dict(componentType=comp, count=len(x), type=typ); e.update(dict(min=x.min(0).tolist(), max=x.max(0).tolist()) if mm else {}); return append_accessor(doc, binary, e, x.tobytes())
    new = []
    if a.lod0:      # LOD0 itself: these pieces at these steps, the others as they are
        q = {i: max(L[i]) for i in ids}; q.update({int(i): (int(n), int(e)) for i, n, e in (x.split(':') for x in a.lod0.split(','))}); x = [np.concatenate([L[i][n][c] for i, n in q.items()]) for c in range(3)]; q, j = np.unique(np.c_[x[0].reshape(-1, 3), unit(x[1].reshape(-1, 3)), x[2].reshape(-1, 2)].round(6), axis=0, return_inverse=True); p.update(attributes=dict(POSITION=acc(q[:, :3].astype('f4'), 5126, 'VEC3', True), NORMAL=acc(unit(q[:, 3:6]).astype('f4'), 5126, 'VEC3'), TEXCOORD_0=acc(q[:, 6:].astype('f4'), 5126, 'VEC2')), indices=acc(j.reshape(-1).astype('<u2'), 5123, 'SCALAR')); doc['meshes'][0]['primitives'][0].update(p); print('LOD0 now:', len(j) // 3 if j.ndim == 1 else len(j), 'corners/3,', len(q), 'vertices')
    for lv, (size, T) in enumerate(zip((825, 330, 132), a.counts), 1):
        ss = (1, 2, 3)[lv - 1]; s = ss * size / dia; h = ss * size + 8; full = [picture(P, F, U, c, mid, s, h, N) for c in C]; area = sum(int((x[0] >= 0).sum()) for x in full)
        def cost(P_, F_, N_, U_): return sum(error(A, picture(P_, F_, U_, c, mid, s, h, N_), s) for A, c in zip(full, C))
        if old: q = g.d['meshes'][old[lv - 1]]['primitives'][0]; print(f'LOD{lv} before: {g.acc(q["indices"]).size // 3} triangles, error {100 * cost(*(g.acc(q["attributes"]["POSITION"]).astype(float), g.acc(q["indices"]).reshape(-1, 3).astype(int), g.acc(q["attributes"]["NORMAL"]).astype(float), g.acc(q["attributes"]["TEXCOORD_0"]).astype(float))) / area:.2f} %')
        if lv in kept: new.append(old[lv - 1]); continue
        def made(pick): x = [np.concatenate([L[i][n][c] for i, n in pick.items()]) for c in range(3)]; return x[0].reshape(-1, 3), x[1].reshape(-1, 3), x[2].reshape(-1, 2), np.arange(3 * len(x[0])).reshape(-1, 3)
        top = {i: max(L[i]) for i in ids}; best = {}
        for i in ids:
            pts = []
            for n in sorted(L[i]):
                if n[0] < low.get((i, lv), int(len(ids) == 1)): continue
                x = made({**top, i: n}); pts.append((n[0], cost(x[0], x[3], x[1], x[2]), n))
            hull = []
            for q in sorted(pts, key=lambda q: q[:2]):
                if hull and q[1] >= hull[-1][1]: continue
                while len(hull) > 1 and (hull[-1][1] - hull[-2][1]) * (q[0] - hull[-1][0]) >= (q[1] - hull[-1][1]) * (hull[-1][0] - hull[-2][0]): hull.pop()
                hull.append(q)
            best[i] = hull
        at = {i: 0 for i in ids}; n = sum(best[i][0][0] for i in ids)
        for _, i, k in sorted(((x[k][1] - x[k - 1][1]) / (x[k][0] - x[k - 1][0]), i, k) for i, x in best.items() for k in range(1, len(x))):
            d = best[i][k][0] - best[i][k - 1][0]
            if n + d <= T and at[i] == k - 1: at[i] = k; n += d
        pick = {i: best[i][at[i]][2] for i in ids}; PP, NN, UU, FF = made(pick); q, j = np.unique(np.c_[PP, unit(NN), UU].round(6), axis=0, return_inverse=True); PP, NN, UU, FF = q[:, :3], unit(q[:, 3:6]), q[:, 6:], j.reshape(-1, 3); print(f'LOD{lv} now: {len(FF)} triangles, {len(PP)} vertices, error {100 * cost(PP, FF, NN, UU) / area:.2f} %', pick)
        m = {'name': f'{base["name"]}_LOD{lv}', 'primitives': [dict({k: copy.deepcopy(v) for k, v in p.items() if k not in ('attributes', 'indices')}, attributes=dict(POSITION=acc(PP.astype('f4'), 5126, 'VEC3', True), NORMAL=acc(NN.astype('f4'), 5126, 'VEC3'), TEXCOORD_0=acc(UU.astype('f4'), 5126, 'VEC2')), indices=acc(FF.reshape(-1).astype('<u2'), 5123, 'SCALAR'))]}
        if old: doc['meshes'][old[lv - 1]] = m; new.append(old[lv - 1])
        else: doc['meshes'].append(m); new.append(len(doc['meshes']) - 1)
    base.setdefault('extras', {})['openyamm_lods'] = new; write_glb(Path(a.out), doc, bytearray(compact(doc, bytes(binary)))); print('wrote', a.out)
if __name__ == '__main__': main()
