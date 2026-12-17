"""Holes in the wing mesh: boundary edges of each LOD's wing primitive (vertices welded by position), grouped into
loops, with each loop's size, centre (bind space), perimeter and the UV box of its triangles' texels on the 2048
map. Also reports genus-style through-holes (Euler characteristic per connected part).
Usage: wing_holes.py <glb> [mesh index ...]"""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

G = Glb(sys.argv[1])
d = G.doc
meshes = [int(x) for x in sys.argv[2:]] or [0]
for mi in meshes:
    m = d['meshes'][mi]
    for pi, p in enumerate(m['primitives']):
        name = d['materials'][p['material']]['name']
        if 'Wings' not in name:
            continue
        P = G.accessor(p['attributes']['POSITION'])
        UV = G.accessor(p['attributes']['TEXCOORD_0'])
        T = G.accessor(p['indices']).reshape(-1, 3)
        key = np.round(P / 1e-5).astype(np.int64)
        _, weld = np.unique(key, axis=0, return_inverse=True)
        weld = weld.ravel()
        W = weld[T]
        cnt = defaultdict(int)
        for a, b, c in W:
            for e in ((a, b), (b, c), (c, a)):
                cnt[tuple(sorted(e))] += 1
        bnd = [e for e, n in cnt.items() if n == 1]
        nonman = sum(1 for n in cnt.values() if n > 2)
        adj = defaultdict(list)
        for a, b in bnd:
            adj[a].append(b)
            adj[b].append(a)
        seen, loops = set(), []
        for v in adj:
            if v in seen:
                continue
            comp, stack = [], [v]
            seen.add(v)
            while stack:
                x = stack.pop()
                comp.append(x)
                for y in adj[x]:
                    if y not in seen:
                        seen.add(y)
                        stack.append(y)
            loops.append(comp)
        nv = len(set(W.ravel().tolist()))
        ne = len(cnt)
        print(f'mesh {mi} {m.get("name")} prim {pi} {name}: tris {len(T)} welded verts {nv} edges {ne} '
              f'boundary edges {len(bnd)} loops {len(loops)} non-manifold edges {nonman} euler {nv - ne + len(T)}')
        rep = {}
        for k in range(len(P)):
            rep.setdefault(int(weld[k]), k)
        for comp in sorted(loops, key=len)[:12]:
            pts = P[[rep[v] for v in comp]]
            ext = pts.max(0) - pts.min(0)
            tris = np.nonzero(np.isin(W, comp).any(1))[0]
            uvs = UV[T[tris]].reshape(-1, 2) * 2048
            print(f'   loop of {len(comp)} verts, centre {pts.mean(0).round(3).tolist()} extent {ext.round(3).tolist()} '
                  f'uv box x {uvs[:, 0].min():.0f}-{uvs[:, 0].max():.0f} y {uvs[:, 1].min():.0f}-{uvs[:, 1].max():.0f}')
