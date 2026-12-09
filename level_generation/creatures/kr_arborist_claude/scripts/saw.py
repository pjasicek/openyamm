#!/usr/bin/env python3
"""C-07 Arborist: the pole saw (b01), built geometry (a long thin prop: not a Meshy job). One static GLB in the
Arborist's model units (its height 1.0 = 320 game units), origin at the grip centre, the pole along +y:

    the pole     0.9 long, 0.5 above the grip and 0.4 below it, radius 0.008, verdigris bronze, two collars
    the head     a hinged arm 0.07 forward (+z) from the top, a saw disc of radius 0.08 (24 teeth) in the y-z plane,
                 steel, a bronze hub
    the hook     a sickle hook at the lower end, radius 0.045, opening forward

Materials `Saw_Bronze` and `Saw_Steel` (the tier ramps leave them alone; the attachment keeps its own colours).

    saw.py <out.glb>
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
import glb_pose  # noqa: E402

BRONZE = [0.32, 0.42, 0.30, 1.0]    # verdigris over bronze (STYLE.md "Ancient machines")
STEEL = [0.70, 0.72, 0.74, 1.0]


def tube(path, radius, sides=8):
    """A closed tube along a polyline path (n, 3): vertices and triangles."""
    path = np.asarray(path, np.float64)
    verts, tris = [], []
    for i, p in enumerate(path):
        d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        a = np.cross(d, [1.0, 0.0, 0.0]) if abs(d[0]) < 0.9 else np.cross(d, [0.0, 0.0, 1.0])
        a /= np.linalg.norm(a)
        b = np.cross(d, a)
        r = radius(i / max(len(path) - 1, 1)) if callable(radius) else radius
        for k in range(sides):
            angle = 2 * np.pi * k / sides
            verts.append(p + r * (np.cos(angle) * a + np.sin(angle) * b))
    for i in range(len(path) - 1):
        for k in range(sides):
            a0, a1 = i * sides + k, i * sides + (k + 1) % sides
            b0, b1 = a0 + sides, a1 + sides
            tris += [(a0, a1, b0), (a1, b1, b0)]       # outward (check_winding)
    for end, flip in ((0, False), (len(path) - 1, True)):
        centre = len(verts)
        verts.append(path[end])
        for k in range(sides):
            a0, a1 = end * sides + k, end * sides + (k + 1) % sides
            tris.append((centre, a1, a0) if flip else (centre, a0, a1))
    return np.array(verts), np.array(tris)


def disc(centre, radius, thickness, teeth=24):
    """A saw disc in the y-z plane (normal x) with teeth: two faces and a rim."""
    outline = []
    for k in range(teeth * 2):
        angle = np.pi * k / teeth
        r = radius * (1.0 if k % 2 == 0 else 0.86)
        outline.append((r * np.cos(angle), r * np.sin(angle)))
    n = len(outline)
    verts, tris = [], []
    for side in (-0.5, 0.5):
        verts.append(centre + [side * thickness, 0.0, 0.0])
        for y, z in outline:
            verts.append(centre + [side * thickness, y, z])
    for k in range(n):
        a, b = 1 + k, 1 + (k + 1) % n
        tris.append((0, b, a))
        tris.append((n + 1, n + 1 + a, n + 1 + b))
        tris += [(a, b, n + 1 + a), (b, n + 1 + b, n + 1 + a)]
    return np.array(verts), np.array(tris)


def merge(parts):
    verts, tris, offset = [], [], 0
    for v, t in parts:
        verts.append(v)
        tris.append(t + offset)
        offset += len(v)
    return np.concatenate(verts), np.concatenate(tris)


def normals(P, T):
    n = np.zeros_like(P)
    face = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    for k in range(3):
        np.add.at(n, T[:, k], face)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def build():
    top, bottom = 0.5, -0.4
    pole = tube([[0, bottom, 0], [0, top, 0]], 0.008)
    collars = [tube([[0, y - 0.01, 0], [0, y + 0.01, 0]], 0.012) for y in (0.05, -0.05, top - 0.02)]
    arm = tube([[0, top, 0], [0, top + 0.02, 0.035], [0, top + 0.03, 0.07]], 0.006)
    hook_path = [[0, bottom, 0]] + [[0, bottom - 0.045 + 0.045 * np.cos(a), 0.045 * np.sin(a)]
                                    for a in np.linspace(0.2, 1.25 * np.pi, 12)]
    hook = tube(hook_path, lambda t: 0.007 * (1.0 - 0.75 * t), sides=6)
    hub = tube([[-0.006, top + 0.03, 0.07], [0.006, top + 0.03, 0.07]], 0.014)
    blade = disc(np.array([0.0, top + 0.03, 0.07]), 0.08, 0.004)
    return merge([pole, *collars, arm, hook, hub]), blade


def main():
    out = Path(sys.argv[1])
    (bronze_p, bronze_t), (steel_p, steel_t) = build()
    doc = {'asset': {'version': '2.0', 'generator': 'kr_arborist_claude/scripts/saw.py'}, 'scene': 0,
           'scenes': [{'nodes': [0]}], 'nodes': [{'name': 'Arborist_Saw', 'mesh': 0}],
           'meshes': [{'name': 'Arborist_Saw', 'primitives': []}], 'accessors': [], 'bufferViews': [],
           'buffers': [{'byteLength': 0}],
           'materials': [{'name': 'Saw_Bronze', 'pbrMetallicRoughness': {'baseColorFactor': BRONZE,
                                                                         'metallicFactor': 0.0, 'roughnessFactor': 0.6}},
                         {'name': 'Saw_Steel', 'pbrMetallicRoughness': {'baseColorFactor': STEEL,
                                                                        'metallicFactor': 0.0, 'roughnessFactor': 0.4}}]}
    glb = glb_pose.Glb.__new__(glb_pose.Glb)
    glb.json, glb.bin = doc, bytearray()
    for material, (P, T) in enumerate(((bronze_p, bronze_t), (steel_p, steel_t))):
        position = glb.append_accessor(P, 'VEC3')
        normal = glb.append_accessor(normals(P, T), 'VEC3')
        glb.bin += b'\0' * (-len(glb.bin) % 4)
        indices = T.astype(np.uint32).reshape(-1)
        doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(glb.bin), 'byteLength': indices.nbytes})
        glb.bin += indices.tobytes()
        doc['accessors'].append({'bufferView': len(doc['bufferViews']) - 1, 'componentType': 5125,
                                 'count': len(indices), 'type': 'SCALAR'})
        doc['buffers'][0]['byteLength'] = len(glb.bin)
        doc['meshes'][0]['primitives'].append({'attributes': {'POSITION': position, 'NORMAL': normal},
                                               'indices': len(doc['accessors']) - 1, 'material': material})
    out.parent.mkdir(parents=True, exist_ok=True)
    glb.write(out)
    print('wrote', out, len(bronze_t) + len(steel_t), 'triangles')


if __name__ == '__main__':
    main()
