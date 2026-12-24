#!/usr/bin/env python3
"""Replace the opaque crown hull (material Shell) of a tree GLB by leaf cards lying on the hull's surface.

The overdraw passes (mm6_trees_overdraw, mm8_3d/trees_other, mm8_3d/trees_broadleaf, xeen_greattree_claude) put an
opaque hull inside the crown. Close to the tree it reads as black patches or smooth lumps (pins 001, 013, 014 of
2026-12-23), so LOD0 gets the model's own leaf cards there instead; LOD1 and LOD2 keep the hull, which saves
overdraw where a tree is small. Run it last, on a finished build, just before tools/install_model.py.
Cards are copies of the larger leaf cards growing nearby, spread evenly over the hull (`--fill` x its area), coloured by the
leaves around them, with normals out of the crown. Every other accessor and image keeps its bytes. A model without a
hull on the asked levels is an error, so a second run cannot add cards twice.
Usage: leaf_crown.py <in.glb> <out.glb> [--lods 0] [--fill 2.2] [--depth 0.92]"""
import argparse, os, sys, zlib
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mm6_trees_overdraw', 'scripts'))
import glb


def pieces(points, faces):
    """Per vertex, an id of its connected piece (vertices at the same place count as one)."""
    _, weld = np.unique(np.round(points, 4), axis=0, return_inverse=True); weld = weld.ravel()
    parent = np.arange(weld.max() + 1)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for t in weld[faces]:
        parent[find(t[1])] = find(t[0]); parent[find(t[2])] = find(t[0])
    return np.array([find(x) for x in weld])


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def leaf_cards(model, leaves, hull, fill, depth, rng):
    """Positions, normals, uvs, colours and indices of the cards that take the hull's place."""
    attrs = leaves['attributes']
    corners = model.get(attrs['POSITION']).reshape(-1, 4, 3).astype(float)
    uvs = model.get(attrs['TEXCOORD_0']).reshape(-1, 4, 2)
    colours = model.get(attrs['COLOR_0'])[:, :3].reshape(-1, 4, 3).astype(float)
    tris = model.arrays[leaves['indices']].reshape(-1, 3).astype(int)
    assert (tris // 4 == tris[:, :1] // 4).all(), 'leaf cards are not quads of four vertices'
    P = model.get(hull['attributes']['POSITION']).astype(float)
    F = model.arrays[hull['indices']].reshape(-1, 3).astype(int)
    cross = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    area = np.linalg.norm(cross, axis=1) / 2; face_normal = unit(cross)
    centre = corners.mean(1)
    size = np.linalg.norm(corners[:, 1] - corners[:, 0], axis=1) * np.linalg.norm(corners[:, 3] - corners[:, 0], axis=1)
    large = np.argsort(-size)[:max(8, len(corners) // 2)]
    want = max(1, int(round(fill * area.sum() / np.median(size[large]))))
    # evenly spread: farthest-point choice among area-weighted samples of the hull
    face = rng.choice(len(F), 40 * want, p=area / area.sum())
    sample = (P[F[face]] * rng.dirichlet([1, 1, 1], len(face))[:, :, None]).sum(1)
    chosen = [0]; dist = ((sample - sample[0]) ** 2).sum(1)
    while len(chosen) < want:
        j = int(dist.argmax()); chosen.append(j); dist = np.minimum(dist, ((sample - sample[j]) ** 2).sum(1))
    piece = pieces(P, F); middle = {k: P[piece == k].mean(0) for k in np.unique(piece)}
    pos, nor, uv, col, idx = [], [], [], [], []
    for n, j in enumerate(chosen):
        mid = middle[piece[F[face[j]][0]]]; at = mid + (sample[j] - mid) * depth
        near = np.argsort(((centre - at) ** 2).sum(1))
        # one of the larger cards growing nearby: a pine's low sprays would stick out of its tip
        k = rng.choice(sorted(near[:16], key=lambda i: -size[i])[:8]); c = corners[k].mean(0)
        x0 = unit(corners[k][1] - corners[k][0]); n0 = unit(np.cross(x0, corners[k][3] - corners[k][0])); y0 = np.cross(n0, x0)
        n1 = unit(face_normal[face[j]] + rng.normal(0, .35, 3))
        x = np.cross([0, 1, 0], n1); x = unit(x) if np.linalg.norm(x) > .1 else np.array([1., 0, 0])
        turn = rng.uniform(0, 2 * np.pi); X = np.cos(turn) * x + np.sin(turn) * np.cross(n1, x); Y = np.cross(n1, X)
        local = corners[k] - c
        pos += list(at + (local @ x0)[:, None] * X + (local @ y0)[:, None] * Y + (local @ n0)[:, None] * n1)
        nor += [unit(unit(at - mid) + [0, .5, 0])] * 4; uv += list(uvs[k])
        col += [np.r_[np.median(colours[near[:6]].reshape(-1, 3), 0) * .85, 1]] * 4
        idx += list(tris[tris[:, 0] // 4 == k] - 4 * k + 4 * n)
    return [np.array(v) for v in (pos, nor, uv, col, idx)]


def has_hull(path, lod=0):
    model = glb.read(path); doc = model.doc
    return any(doc['materials'][p['material']]['name'] == 'Shell'
               for p in doc['meshes'][model.mesh_chain()[lod]]['primitives'])


def convert(src, dst, lods=(0,), fill=2.2, depth=.92):
    model = glb.read(src); doc = model.doc
    report = {}
    name = lambda p: doc['materials'][p['material']]['name']
    for lod in lods:
        mesh = model.mesh_chain()[lod]; prims = doc['meshes'][mesh]['primitives']
        hull = next((p for p in prims if name(p) == 'Shell'), None)
        if hull is None:
            raise SystemExit(f'{src}: LOD{lod} has no Shell (already converted?)')
        leaves = next(p for p in prims if name(p) in ('Leaves', 'LeavesFar'))
        # seeded by the hull, so a food tree and its picked twin (same hull) get the same cards
        rng = np.random.default_rng(zlib.crc32(model.arrays[hull['attributes']['POSITION']].tobytes()))
        every = np.concatenate([model.get(p['attributes']['POSITION']) for p in prims])
        low, high = every.min(0), every.max(0)
        pos, nor, uv, col, idx = leaf_cards(model, leaves, hull, fill, depth, rng)
        # the engine scales a model by its LOD0 bounds: cards never reach outside them
        for q in pos.reshape(-1, 4, 3):
            q += np.maximum(low - q.min(0), 0) - np.maximum(q.max(0) - high, 0)
        prims.remove(hull)
        rest = np.concatenate([model.get(p['attributes']['POSITION']) for p in prims])
        assert np.allclose(rest.min(0), low) and np.allclose(rest.max(0), high), 'the hull carried the bounds'
        model.add_primitive(mesh, leaves['material'], pos, nor, uv, col, idx)
        report[lod] = (len(model.arrays[hull['indices']].reshape(-1)) // 3, len(idx))
    model.write(dst)
    return report


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('--lods', default='0')
    ap.add_argument('--fill', type=float, default=2.2); ap.add_argument('--depth', type=float, default=.92)
    a = ap.parse_args()
    for lod, (hull, cards) in convert(a.src, a.dst, [int(c) for c in a.lods.split(',')], a.fill, a.depth).items():
        print(f'{os.path.basename(a.dst)} LOD{lod}: hull {hull} triangles -> leaf cards {cards} triangles')
