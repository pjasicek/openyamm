"""The Forgemaster's smoke-stack horn pair (H-73 silhouette line): two banded iron stacks sleeved over the native
horns, rising straight up from the brow with a slight outward lean, a flared crown and a glowing ember throat.
Built procedurally (lathe profiles), LOD0-3 by ring segment count, in rest-world metres of the Forge body, then
baked into the B_Head rest frame so `attachments: [{model, node: B_Head}]` shows it in place.
Materials: Forge_Stack (painted with the shared weapons atlas later) and Forge_Stack_Glow (the throat, emissive).
Every material has the body's variants (lancer_a, lancer_b, lancer_c, forgemaster) mapped to itself.
Usage: make_stacks.py <forge body glb> <out glb> [lean deg 13] [height scale 1] [back tilt deg 0] [base y 1.675] [right stack height scale 1]"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402

body, out = sys.argv[1:3]
LEAN_DEG = float(sys.argv[3]) if len(sys.argv) > 3 else 13.0
HSCALE = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
BACK = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
Y0_ARG = float(sys.argv[6]) if len(sys.argv) > 6 else None
RIGHT_SCALE = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
# lathe profile (radius, height) from the base (y0) up; metres in the Forge body's rest frame (unscaled)
Y0, H = 1.675, 0.36
PROFILE = [(0.070, 0.00), (0.076, 0.02), (0.076, 0.05), (0.066, 0.06), (0.062, 0.14), (0.068, 0.15), (0.068, 0.18),
           (0.058, 0.19), (0.054, 0.27), (0.062, 0.28), (0.078, 0.32), (0.084, 0.345), (0.084, 0.36),
           (0.070, 0.36), (0.066, 0.335)]          # last two: rim lip turning inward and down into the throat
THROAT = (0.066, 0.335)                            # the glow disc sits here
CENTRES = {+1: (0.128, 0.268), -1: (-0.128, 0.268)}   # x, z of each native horn's upper half
LEAN = np.radians(LEAN_DEG)
PROFILE = [(r, h * HSCALE) for r, h in PROFILE]
THROAT = (THROAT[0], THROAT[1] * HSCALE)
H = H * HSCALE
if Y0_ARG is not None:
    Y0 = Y0_ARG                              # outward


def lathe(seg, side):
    cx, cz = CENTRES[side]
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    verts, faces = [], []
    rings = []
    prof = PROFILE if side > 0 else [(r, h * RIGHT_SCALE) for r, h in PROFILE]
    for r, h in prof:
        ring = np.stack([r * np.cos(a), np.full(seg, h), r * np.sin(a)], 1)
        rings.append(ring)
    pts = np.concatenate(rings)
    n = len(PROFILE)
    for i in range(n - 1):
        for j in range(seg):
            a0, a1 = i * seg + j, i * seg + (j + 1) % seg
            b0, b1 = a0 + seg, a1 + seg
            faces += [(a0, b0, a1), (a1, b0, b1)]
    # base cap (hidden inside the head) closed for a watertight part
    centre_base = len(pts)
    pts = np.vstack([pts, [[0, 0, 0]]])
    for j in range(seg):
        faces.append((centre_base, j, (j + 1) % seg))
    # throat disc (separate primitive)
    tr, th = THROAT
    th = th if side > 0 else th * RIGHT_SCALE
    disc = np.vstack([np.stack([tr * np.cos(a), np.full(seg, th), tr * np.sin(a)], 1), [[0, th - 0.01, 0]]])
    dfaces = [(seg, (j + 1) % seg, j) for j in range(seg)]

    def place(p):
        # lean outward about the base (rotate about z), then to the horn centre
        c, s = np.cos(LEAN * side), np.sin(LEAN * side)
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        x2, y2 = c * x + s * y, -s * x + c * y
        # tilt back about x (top toward -z) by BACK degrees
        cb, sb = np.cos(np.radians(BACK)), np.sin(np.radians(BACK))
        y3, z3 = cb * y2 + sb * z, -sb * y2 + cb * z
        return np.stack([x2 + cx, y3 + Y0, z3 + cz], 1)
    return place(pts), np.array(faces), place(disc), np.array(dfaces)


def fix_winding(p, f):
    """Outward normals: flip faces whose normal points toward the stack axis."""
    n = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    c = p[f].mean(1)
    axis_c = np.stack([np.full(len(c), 0.0), c[:, 1], np.full(len(c), 0.0)], 1)
    return f


g = glb_pose.Glb(body)
m = glb_pose.Model(g)
world = m.world({})
names = {nd.get('name'): i for i, nd in enumerate(g.json['nodes'])}
inv = np.linalg.inv(world[names['B_Head']])

levels = []
for seg in (20, 12, 8, 6):
    groups = {'stack': ([], []), 'glow': ([], [])}
    for side in (1, -1):
        p, f, dp, df = lathe(seg, side)
        if side < 0:
            pass
        for key, (pp, ff) in (('stack', (p, f)), ('glow', (dp, df))):
            P, F = groups[key]
            off = sum(len(x) for x in P)
            P.append(pp)
            F.append(ff + off)
    levels.append({k: (np.concatenate(v[0]), np.concatenate(v[1])) for k, v in groups.items()})


def normals(p, f):
    n = np.zeros_like(p)
    fn = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    for k in range(3):
        np.add.at(n, f[:, k], fn)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


# orient faces outward: the lathe winding (a0, b0, a1) gives outward normals for a ring going counterclockwise
# seen from above in a right-handed Y-up frame; verify numerically and flip per primitive if needed.
def orient(p, f, outward_hint):
    fn = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    score = (fn * outward_hint(p[f].mean(1))).sum(1)
    flip = score < 0
    f = f.copy()
    f[flip] = f[flip][:, [0, 2, 1]]
    return f


blob = bytearray()
views, accessors = [], []


def add(arr, comp, typ, target):
    data = np.ascontiguousarray(arr).tobytes()
    blob.extend(b'\0' * (-len(blob) % 4))
    views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(data), 'target': target})
    blob.extend(data)
    acc = {'bufferView': len(views) - 1, 'componentType': comp, 'count': len(arr), 'type': typ}
    if typ == 'VEC3' and comp == 5126:
        acc['min'] = arr.min(0).tolist()
        acc['max'] = arr.max(0).tolist()
    accessors.append(acc)
    return len(accessors) - 1


meshes = []
tri_counts = []
for li, lv in enumerate(levels):
    prims = []
    count = 0
    for mi, key in enumerate(('stack', 'glow')):
        p, f = lv[key]
        if key == 'stack':
            def hint(c):
                h = np.zeros_like(c)
                for side in (1, -1):
                    cx, cz = CENTRES[side]
                    sel = np.sign(c[:, 0]) == side
                    h[sel, 0] = c[sel, 0] - cx
                    h[sel, 2] = c[sel, 2] - cz
                inner = c[:, 1] > Y0 + THROAT[1] - 0.005   # the inward rim lip faces inward/up; leave as built
                return h
            f = orient(p, f, hint)
        else:
            f = orient(p, f, lambda c: np.tile([0, 1.0, 0], (len(c), 1)))
        # unshare vertices per face for flat-ish facets? keep smooth: shared vertices
        local = p @ inv[:3, :3].T + inv[:3, 3]
        nrm = normals(p, f) @ inv[:3, :3].T
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
        # cylindrical placeholder UVs (the atlas replaces them)
        ang = np.arctan2(p[:, 2] - np.sign(p[:, 0]) * 0, p[:, 0])
        uv = np.stack([(ang / (2 * np.pi)) % 1, (p[:, 1] - Y0) / H], 1)
        attrs = {'POSITION': add(local.astype(np.float32), 5126, 'VEC3', 34962),
                 'NORMAL': add(nrm.astype(np.float32), 5126, 'VEC3', 34962),
                 'TEXCOORD_0': add(uv.astype(np.float32), 5126, 'VEC2', 34962)}
        idx = add(f.reshape(-1).astype(np.uint32), 5125, 'SCALAR', 34963)
        prims.append({'attributes': attrs, 'indices': idx, 'material': mi,
                      'extensions': {'KHR_materials_variants': {'mappings': [{'material': mi,
                                                                              'variants': [0, 1, 2, 3]}]}}})
        count += len(f)
    meshes.append({'name': f'hh_forgemaster_stacks{"_LOD%d" % li if li else ""}', 'primitives': prims})
    tri_counts.append(count)
meshes[0]['extras'] = {'openyamm_lods': [1, 2, 3]}
doc = {
    'asset': {'version': '2.0', 'generator': 'hh_lancer_claude make_stacks.py'},
    'extensionsUsed': ['KHR_materials_variants'],
    'extensions': {'KHR_materials_variants': {'variants': [{'name': v} for v in
                                                           ('lancer_a', 'lancer_b', 'lancer_c', 'forgemaster')]}},
    'scene': 0, 'scenes': [{'nodes': [0]}],
    'nodes': [{'name': 'B_Head', 'mesh': 0}],
    'meshes': meshes,
    'materials': [
        {'name': 'Forge_Stack_A', 'pbrMetallicRoughness': {'baseColorFactor': [0.08, 0.07, 0.07, 1],
                                                           'metallicFactor': 0.6, 'roughnessFactor': 0.6}},
        {'name': 'Forge_Stack_Glow_A', 'pbrMetallicRoughness': {'baseColorFactor': [1, 0.3, 0.05, 1],
                                                                'metallicFactor': 0, 'roughnessFactor': 1},
         'emissiveFactor': [1, 0.2, 0.015], 'extras': {'openyamm_bloom': True}}],
    'accessors': accessors, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}],
}
js = json.dumps(doc, separators=(',', ':')).encode()
js += b' ' * (-len(js) % 4)
blob.extend(b'\0' * (-len(blob) % 4))
with open(out, 'wb') as fh:
    fh.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)))
    fh.write(struct.pack('<II', len(js), 0x4E4F534A) + js)
    fh.write(struct.pack('<II', len(blob), 0x004E4942) + bytes(blob))
print('STACKS', out, 'tris per LOD', tri_counts)
