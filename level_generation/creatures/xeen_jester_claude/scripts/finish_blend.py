#!/usr/bin/env python3
"""Last runtime step for the jester's see-through tier (xjst_p: the Polter-Fool, materials Jester_P and JesterBalls_P
drawn BLEND). The engine draws a blended creature primitive without depth writes, in its authored triangle order, and
sorts primitives back to front by where their main joint (most vertex weight) is this frame (MODEL_RENDERING.md
"Blended skins"; mm9_ghost_claude's README). So, on LOD0 and every colour LOD:
- each primitive is split by the dominant joint of its triangles into: the left and the right forearm with hand and
  fingers (they juggle in front of the chest; their own primitives sort in front of the body from the front, behind
  it from the back), each juggling ball, and the rest of the body;
- the body's triangles are ordered legs, then trunk and upper arms, then the head group from its joint outward (the
  eyes, teeth and tongue inside the head first, then the face and cap, the cap's points and bells last).
The opaque tier (xjst_a) draws the same primitives; only the draw count changes (6 instead of 2).
- The primitives' default material becomes the blended one (else the loader's vertex-cache reorder of uncooked
  models would undo the order; bindings always name a skin).
- Dedicated shadow LODs are dropped (the loader refuses them when any variant is blended); the opaque tier casts its
  shadow from the colour LODs, the blended one casts none.
Usage: finish_blend.py in.glb out.glb"""
import json
import struct
import sys
from pathlib import Path
import numpy as np

COMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
DT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}


def read_glb(path):
    raw = Path(path).read_bytes(); n = struct.unpack_from('<I', raw, 12)[0]
    return json.loads(raw[20:20 + n]), bytearray(raw[28 + n:])


def write_glb(path, doc, binary):
    binary += b'\0' * (-len(binary) % 4)
    doc['buffers'][0]['byteLength'] = len(binary)
    enc = json.dumps(doc, separators=(',', ':')).encode(); enc += b' ' * (-len(enc) % 4)
    Path(path).write_bytes(struct.pack('<III', 0x46546c67, 2, 28 + len(enc) + len(binary))
                           + struct.pack('<II', len(enc), 0x4e4f534a) + enc + struct.pack('<II', len(binary), 0x004e4942) + binary)


def acc(doc, binary, i):
    a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]
    k = COMP[a['type']]; dt = np.dtype(DT[a['componentType']]); st = v.get('byteStride') or dt.itemsize * k
    off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    out = np.ndarray((a['count'], k), dt, binary, off, (st, dt.itemsize)).astype(np.float64 if dt == np.float32 else np.int64)
    if a.get('normalized') and dt != np.float32:
        out = out / np.iinfo(dt).max
    return out


def put_indices(doc, binary, idx):
    idx = np.ascontiguousarray(idx.astype(np.uint32 if idx.max() > 65535 else np.uint16))
    binary += b'\0' * (-len(binary) % 4)
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': idx.nbytes, 'target': 34963})
    binary += idx.tobytes()
    doc['accessors'].append({'bufferView': len(doc['bufferViews']) - 1, 'count': int(idx.size), 'type': 'SCALAR',
                             'componentType': 5125 if idx.dtype == np.uint32 else 5123})
    return len(doc['accessors']) - 1


src, dst = sys.argv[1:3]
doc, binary = read_glb(src)
skin = doc['skins'][0]; jn = [doc['nodes'][j]['name'] for j in skin['joints']]
GROUP = []
for n in jn:
    if n.startswith('Ball_'):
        GROUP.append(n)
    elif any(n.startswith(f'B_{s}_{p}') for s in 'LR' for p in ('Forearm', 'Hand', 'Finger')):
        GROUP.append('arm_' + n[2])
    elif any(k in n for k in ('Thigh', 'Calf', 'Foot', 'Toe')):
        GROUP.append('legs')
    elif n in ('B_Head', 'B_Neck'):
        GROUP.append('head')
    else:
        GROUP.append('trunk')
BODY_ORDER = {'legs': 0, 'trunk': 1, 'head': 2}
# rest positions of the joints (inverse bind matrices) for the head's inside-out order
IBM = acc(doc, binary, skin['inverseBindMatrices']).reshape(-1, 4, 4)
head_pos = np.linalg.inv(IBM[jn.index('B_Head')].T)[:3, 3]
lods = set(); shadows = set()
for m in doc['meshes']:
    ex = m.get('extras', {})
    lods.update(ex.get('openyamm_lods', [])); shadows.update(ex.pop('openyamm_shadow_lods', []))
    if not ex and 'extras' in m:
        m.pop('extras')
colour = [i for i, m in enumerate(doc['meshes']) if i not in shadows]
report = {}
for mi in colour:
    m = doc['meshes'][mi]; prims = []
    for p in m['primitives']:
        idx = acc(doc, binary, p['indices']).reshape(-1, 3)
        J = acc(doc, binary, p['attributes']['JOINTS_0']).astype(int); W = acc(doc, binary, p['attributes']['WEIGHTS_0'])
        P = acc(doc, binary, p['attributes']['POSITION'])
        nj = len(jn); score = np.zeros((len(P), nj))
        for c in range(J.shape[1]):
            np.add.at(score, (np.arange(len(P)), J[:, c]), W[:, c])
        tri_joint = score[idx].sum(1).argmax(1)
        tri_group = np.array([GROUP[j] for j in tri_joint])
        groups = sorted(set(tri_group.tolist()), key=lambda g: (g.startswith('arm_') or g.startswith('Ball_'), g))
        body = np.isin(tri_group, list(BODY_ORDER))
        for g in (['body'] if body.any() else []) + [g for g in groups if g not in BODY_ORDER]:
            sel = np.where(body if g == 'body' else tri_group == g)[0]
            if g == 'body':
                rank = np.array([BODY_ORDER[x] for x in tri_group[sel]], float)
                cen = P[idx[sel]].mean(1)
                d = np.linalg.norm(cen - head_pos, axis=1)
                key = rank * 10 + np.where(tri_group[sel] == 'head', d, 0)
                sel = sel[np.argsort(key, kind='stable')]
            q = dict(p); q['indices'] = put_indices(doc, binary, idx[sel].ravel())
            if 'extensions' in p:
                q['extensions'] = json.loads(json.dumps(p['extensions']))
                # default material = the blended tier's: the loader reorders a primitive for the vertex cache unless
                # its DEFAULT material is blended (GltfModelLoader; uncooked creature copies), which would undo the
                # order above; every binding names its skin, so the default is never drawn as such
                blended = [mp['material'] for mp in q['extensions'].get('KHR_materials_variants', {}).get('mappings', [])
                           if doc['materials'][mp['material']].get('alphaMode') == 'BLEND']
                if blended:
                    q['material'] = blended[0]
            prims.append(q)
            report.setdefault(mi, []).append((g, int(len(sel))))
    m['primitives'] = prims
# drop the shadow meshes (appended last by build_actor_lods.py)
if shadows:
    keep = [i for i in range(len(doc['meshes'])) if i not in shadows]
    remap = {o: n for n, o in enumerate(keep)}
    doc['meshes'] = [doc['meshes'][i] for i in keep]
    for node in doc['nodes']:
        if 'mesh' in node:
            node['mesh'] = remap[node['mesh']]
    for m in doc['meshes']:
        ex = m.get('extras', {})
        if 'openyamm_lods' in ex:
            ex['openyamm_lods'] = [remap[i] for i in ex['openyamm_lods']]
write_glb(dst, doc, binary)
print('FINISHBLEND', dst, 'shadow meshes dropped', len(shadows), {k: v for k, v in report.items()})
