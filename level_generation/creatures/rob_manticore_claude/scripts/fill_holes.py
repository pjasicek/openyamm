"""Close the two quad holes in the Meshy wing membrane (one per wing; the right wing's shows as a see-through square,
review/sheet_a_v5.png) on every mesh of a built GLB: LOD0-LOD3 wing primitives and the four shadow meshes. The holes
are the 4-vertex boundary loops of LOD0's wing primitive; in each primitive the boundary loops (vertices welded by
position) whose centre lies within 2 cm of one are filled with two triangles that reuse the loop's existing vertices
(the instances whose UVs lie closest together), wound against the neighbouring triangles. No vertex is added, so
weights, normals and UVs stay as they are. The fills' UV quads on the LOD0/LOD1 wing map are written as JSON for the
paint step. Usage: fill_holes.py <in glb> <out glb> <uv quads json>"""
import itertools
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

src, dst, quads_out = sys.argv[1:4]
G = Glb(src)
d = G.doc


def boundary_loops(P, T):
    key = np.round(P / 1e-5).astype(np.int64)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.ravel()
    W = weld[T]
    cnt = defaultdict(int)
    owner = {}
    for ti, (a, b, c) in enumerate(W):
        for e in ((a, b), (b, c), (c, a)):
            cnt[tuple(sorted(e))] += 1
            owner[e] = ti                      # directed edge -> triangle
    directed = [e for e in owner if cnt[tuple(sorted(e))] == 1]
    nxt = defaultdict(list)
    for a, b in directed:
        nxt[a].append(b)
    loops, used = [], set()
    for a, b in directed:
        if (a, b) in used:
            continue
        loop, cur, ok = [a], (a, b), True
        while True:
            used.add(cur)
            v = cur[1]
            if v == loop[0]:
                break
            loop.append(v)
            if len(nxt[v]) != 1 or len(loop) > 64:
                ok = False
                break
            cur = (v, nxt[v][0])
        if ok:
            loops.append((loop, [owner[(loop[i], loop[(i + 1) % len(loop)])] for i in range(len(loop))]))
    return weld, W, loops


lod0 = d['meshes'][0]['primitives'][1]
P0 = G.accessor(lod0['attributes']['POSITION'])
T0 = G.accessor(lod0['indices']).reshape(-1, 3)
_, _, loops0 = boundary_loops(P0, T0)
centres = []
key0 = np.round(P0 / 1e-5).astype(np.int64)
_, weld0 = np.unique(key0, axis=0, return_inverse=True)
weld0 = weld0.ravel()
for loop, _ in loops0:
    if len(loop) <= 6:
        centres.append(np.mean([P0[np.nonzero(weld0 == v)[0][0]] for v in loop], axis=0))
print('HOLES (LOD0 wings)', [c.round(3).tolist() for c in centres])

quads = {}
NEW = {}   # (mesh, prim) -> [(source vertex, uv)] appended after the existing vertices
for mi, m in enumerate(d['meshes']):
    for pi, p in enumerate(m['primitives']):
        P = G.accessor(p['attributes']['POSITION'])
        T = G.accessor(p['indices']).reshape(-1, 3)
        UV = G.accessor(p['attributes']['TEXCOORD_0'])
        weld, W, loops = boundary_loops(P, T)
        add = []
        for loop, adj in loops:
            if len(loop) > 6:
                continue
            inst = {}
            for v, ti in zip(loop, adj):
                inst.setdefault(v, set())
            for ti in set(adj):
                for k in T[ti]:
                    if weld[k] in inst:
                        inst[weld[k]].add(int(k))
            c = np.mean([P[next(iter(inst[v]))] for v in loop], axis=0)
            if not any(np.linalg.norm(c - h) < 0.02 for h in centres):
                continue
            # the instances whose UVs lie closest together
            best, best_s = None, 9e9
            for combo in itertools.product(*[sorted(inst[v]) for v in loop]):
                uv = UV[list(combo)]
                s = float(np.linalg.norm(uv[:, None] - uv[None], axis=2).sum())
                if s < best_s:
                    best, best_s = combo, s
            if best_s * 2048 > 1500:
                # the loop's instances lie on different charts (LOD2/LOD3 atlases): new vertices copied from them
                # with one UV, the centre of a neighbouring triangle, so the fill takes that texel's colour
                uvc = UV[T[adj[0]]].mean(0)
                base = len(P) + len(NEW.get((mi, pi), []))
                NEW.setdefault((mi, pi), []).extend([(int(k), uvc) for k in best])
                best = tuple(range(base, base + len(best)))
                print(f'   new vertices {best} with uv {np.round(uvc * 2048, 1).tolist()}')
            # the loop runs along the neighbours' directed edges; the fill runs the other way
            poly = list(reversed(best))
            q = np.array([P[k] if k < len(P) else P[NEW[(mi, pi)][k - len(P)][0]] for k in poly])
            if len(poly) == 4 and np.linalg.norm(q[1] - q[3]) < np.linalg.norm(q[0] - q[2]):
                poly = poly[1:] + poly[:1]
            for k in range(1, len(poly) - 1):
                add.append([poly[0], poly[k], poly[k + 1]])
            if 'Wings' in d['materials'][p['material']]['name'] and mi in (0, 1):
                quads.setdefault(f'{mi}', []).append((UV[list(best)] * 2048).round(1).tolist())
            print(f'FILL mesh {mi} {m.get("name")} prim {pi}: loop of {len(loop)} at {c.round(3).tolist()} uv spread '
                  f'{best_s * 2048:.0f} px')
        if (mi, pi) in NEW:
            srcs = [s for s, _ in NEW[(mi, pi)]]
            for att, acc in p['attributes'].items():
                A = G.accessor(acc)
                extra = A[srcs].copy()
                if att == 'TEXCOORD_0':
                    extra = np.array([uv for _, uv in NEW[(mi, pi)]], A.dtype)
                G.set_accessor(acc, np.concatenate([A, extra]))
        if add:
            T2 = np.concatenate([T, np.array(add, T.dtype)])
            G.set_accessor(p['indices'], T2.reshape(-1))
G.save(dst)
json.dump(quads, open(quads_out, 'w'), indent=1)
print('FILLED ->', dst)
