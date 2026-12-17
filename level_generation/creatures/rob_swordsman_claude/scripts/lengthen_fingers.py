#!/usr/bin/env python3
"""Lengthen the finger chains of a Bip01 body (audit lane F1, 2026-12-12, orchestrator ruling: this gauntlet's fingers
were too short to wrap the 2.6 cm sword grip; palm 13.3 cm wrist to knuckles, index phalanges 2.1/2.6/2.5 cm).

Each finger joint after the chain root moves out along its chain so every phalanx is `scale` times as long; the skin
follows by its own weights: a vertex moves by sum_k w_k (delta_k + (scale - 1) * max(0, (v - P_k) . d_k) d_k), with
P_k the bind position of joint k, delta_k its move and d_k the direction of its phalanx (the last phalanx keeps the
direction of the one before). Thickness, weights, UVs and rotations stay; only lengths change. Applied the same way
to every skinned mesh of the file (LOD0, far LODs and shadow meshes share the skeleton, so they stay consistent).
Rest translations of the moved joints, their inverse bind matrices and any translation keys on them are scaled.

Usage: lengthen_fingers.py <in glb> <out glb> [--scale 1.45] [--thumb-scale 1.3] [--sides L,R]
"""
import argparse
import json
import struct
from pathlib import Path

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('dst')
ap.add_argument('--scale', type=float, default=1.45)
ap.add_argument('--thumb-scale', type=float, default=1.3)
ap.add_argument('--sides', default='L,R')
args = ap.parse_args()

raw = Path(args.src).read_bytes()
jlen = struct.unpack_from('<I', raw, 12)[0]
doc = json.loads(raw[20:20 + jlen])
binary = bytearray(raw[28 + jlen:])
names = [n.get('name', '') for n in doc['nodes']]
ni = {n: i for i, n in enumerate(names)}
CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def view_of(ai):
    a = doc['accessors'][ai]
    bv = doc['bufferViews'][a['bufferView']]
    dt = np.dtype(CT[a['componentType']])
    n = NC[a['type']]
    stride = bv.get('byteStride', dt.itemsize * n)
    off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.ndarray((a['count'], n), dtype=dt, buffer=binary, offset=off, strides=(stride, dt.itemsize))


def read(ai):
    a = doc['accessors'][ai]
    v = view_of(ai).astype(np.float64)
    if a.get('normalized') and a['componentType'] != 5126:
        v /= np.iinfo(CT[a['componentType']]).max
    return v


skin = doc['skins'][0]
joints = skin['joints']
jk = {j: k for k, j in enumerate(joints)}
ibm_view = view_of(skin['inverseBindMatrices'])
IBM = ibm_view.astype(np.float64).reshape(-1, 4, 4).transpose(0, 2, 1)
BW = np.linalg.inv(IBM)


def chain(root):
    out = [root]
    while doc['nodes'][out[-1]].get('children'):
        kids = [c for c in doc['nodes'][out[-1]]['children'] if c in jk]
        if not kids:
            break
        out.append(kids[0])
    return out


chains = []
for side in args.sides.split(','):
    for f in range(5):
        root = ni.get(f'Bip01 {side} Finger{f}')
        if root is None:
            continue
        chains.append((chain(root), args.thumb_scale if f == 0 else args.scale))

delta = {}  # joint node -> skin-space move
direc = {}  # joint node -> phalanx direction
for ch, s in chains:
    P = [BW[jk[j]][:3, 3] for j in ch]
    newp = [P[0]]
    for k in range(1, len(ch)):
        newp.append(newp[-1] + s * (P[k] - P[k - 1]))
    for k, j in enumerate(ch):
        delta[j] = newp[k] - P[k]
        d = P[k + 1] - P[k] if k + 1 < len(ch) else P[k] - P[k - 1]
        direc[j] = (d / np.linalg.norm(d), s)

# skin: every skinned primitive, each POSITION accessor once
done = set()
moved = 0
for mi, mesh in enumerate(doc['meshes']):
    for prim in mesh['primitives']:
        at = prim['attributes']
        if 'JOINTS_0' not in at or at['POSITION'] in done:
            continue
        done.add(at['POSITION'])
        X = read(at['POSITION'])
        J = view_of(at['JOINTS_0']).astype(np.int64)
        W = read(at['WEIGHTS_0'])
        D = np.zeros_like(X)
        for c in range(J.shape[1]):
            for j, dl in delta.items():
                sel = (J[:, c] == jk[j]) & (W[:, c] > 0)
                if not sel.any():
                    continue
                d, s = direc[j]
                t = np.clip((X[sel] - BW[jk[j]][:3, 3]) @ d, 0, None)
                D[sel] += W[sel, c:c + 1] * (dl + (s - 1) * t[:, None] * d)
        moved += int((np.linalg.norm(D, axis=1) > 1e-6).sum())
        Xn = X + D
        view_of(at['POSITION'])[:] = Xn.astype(np.float32)
        acc = doc['accessors'][at['POSITION']]
        acc['min'] = [float(v) for v in Xn.min(0)]
        acc['max'] = [float(v) for v in Xn.max(0)]

# inverse binds and rest translations
for j, dl in delta.items():
    B = BW[jk[j]].copy()
    B[:3, 3] += dl
    IBM[jk[j]] = np.linalg.inv(B)
ibm_view[:] = IBM.transpose(0, 2, 1).reshape(-1, 16).astype(np.float32)
scaled_t = []
for ch, s in chains:
    for j in ch[1:]:
        node = doc['nodes'][j]
        if 'translation' in node:
            node['translation'] = [float(v) * s for v in node['translation']]
            scaled_t.append(names[j])
        for anim in doc.get('animations', []):
            for c in anim['channels']:
                if c['target'].get('node') == j and c['target']['path'] == 'translation':
                    out = anim['samplers'][c['sampler']]['output']
                    v = view_of(out)
                    v[:] = (v.astype(np.float64) * s).astype(np.float32)
                    scaled_t.append(f'{names[j]} keys {anim.get("name")}')

out = Path(args.dst)
enc = json.dumps(doc, separators=(',', ':')).encode()
enc += b' ' * (-len(enc) % 4)
binary += b'\0' * (-len(binary) % 4)
out.write_bytes(struct.pack('<III', 0x46546c67, 2, 28 + len(enc) + len(binary)) + struct.pack('<II', len(enc), 0x4e4f534a)
                + enc + struct.pack('<II', len(binary), 0x004e4942) + binary)
print(f'chains {len(chains)} joints moved {len(delta)} vertices moved {moved} rest translations scaled '
      f'{len([x for x in scaled_t if "keys" not in x])} key channels scaled {len([x for x in scaled_t if "keys" in x])}')
print('WROTE', out)
