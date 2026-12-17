#!/usr/bin/env python3
"""Gate for T families (lane L8): the base's clips are unchanged in the tiered copy. For every animation, every
channel's target (node name, path), interpolation and its sampler's input and output accessor bytes are compared;
also the skin's joint names and inverse bind matrices, and every mesh's POSITION/JOINTS_0/WEIGHTS_0 bytes.
Exit 0 only when all match.
With --triangles-removed (a copy whose only geometry edit drops triangles, e.g. the rats' collar studs): the vertex
attributes must still match byte for byte, and every triangle of the copy must be one of the base primitive's.

    clips_unchanged.py <base.glb> <copy.glb> [--triangles-removed] [--added=<Clip> ...]
--added=<Clip>: a clip the copy adds (the zombies' and ghouls' Rise); the base's clips must still match."""
import sys

import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import xeen_tiers as xt  # noqa: E402


def acc_bytes(doc, binary, index):
    acc = doc['accessors'][index]
    view = doc['bufferViews'][acc['bufferView']]
    sizes = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
    comp = {5126: 4, 5125: 4, 5123: 2, 5121: 1, 5122: 2, 5120: 1}[acc['componentType']]
    n = acc['count'] * sizes[acc['type']] * comp
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    stride = view.get('byteStride')
    if stride and stride != sizes[acc['type']] * comp:
        return b''.join(binary[start + i * stride:start + i * stride + sizes[acc['type']] * comp]
                        for i in range(acc['count']))
    return bytes(binary[start:start + n])


def triangles(doc, binary, index):
    dtype = {5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[doc['accessors'][index]['componentType']]
    return tuple(map(tuple, np.frombuffer(acc_bytes(doc, binary, index), dtype).reshape(-1, 3).tolist()))


def only_removed(m0, m1):
    if set(m0) != set(m1):
        return False
    for name, prims in m0.items():
        if len(prims) != len(m1[name]):
            return False
        for p0, p1 in zip(prims, m1[name]):
            if p0[:-1] != p1[:-1] or not set(p1[-1]) <= set(p0[-1]):
                return False
    return True


def signature(path):
    doc, binary = xt.read(path)
    nodes = [n.get('name') for n in doc['nodes']]
    anims = {}
    for a in doc['animations']:
        chans = []
        for ch in a['channels']:
            sm = a['samplers'][ch['sampler']]
            chans.append((nodes[ch['target']['node']], ch['target']['path'], sm.get('interpolation', 'LINEAR'),
                          acc_bytes(doc, binary, sm['input']), acc_bytes(doc, binary, sm['output'])))
        anims[a['name']] = sorted(chans, key=lambda c: (c[0], c[1]))
    skins = [([nodes[j] for j in s['joints']], acc_bytes(doc, binary, s['inverseBindMatrices'])) for s in doc['skins']]
    meshes = {}
    for m in doc['meshes']:
        meshes[m['name']] = [tuple(acc_bytes(doc, binary, p['attributes'][k]) for k in ('POSITION', 'JOINTS_0', 'WEIGHTS_0')
                                   if k in p['attributes'])
                             + (triangles(doc, binary, p['indices']),)
                             for p in m['primitives']]
    return anims, skins, meshes


def main(base, copy, *flags):
    mode = '--triangles-removed' if '--triangles-removed' in flags else None
    added = {f.split('=', 1)[1] for f in flags if f.startswith('--added=')}
    a0, s0, m0 = signature(base)
    a1, s1, m1 = signature(copy)
    bad = []
    if set(a0) != set(a1) - added or not added <= set(a1):
        bad.append(f'clip names differ: {sorted(set(a0) ^ (set(a1) - added))}, expected new {sorted(added)}')
    elif added:
        print(f'  new clips (allowed): {sorted(added)}')
    for name in sorted(set(a0) & set(a1)):
        if a0[name] != a1[name]:
            bad.append(f'clip {name}: channels differ')
    if s0 != s1:
        bad.append('skin joints or inverse bind matrices differ')
    removed = 0
    if m0 != m1:
        if mode == '--triangles-removed' and only_removed(m0, m1):
            removed = sum(len(p0[-1]) - len(p1[-1]) for n in m0 for p0, p1 in zip(m0[n], m1[n]))
        else:
            bad.append('mesh geometry or weights differ')
    n_ch = sum(len(v) for v in a0.values())
    print(f'{Path(copy).name} vs {Path(base).name}: {len(a0)} clips, {n_ch} channels, {len(s0)} skins, '
          f'{sum(len(v) for v in m0.values())} primitives compared byte for byte: ' + ('IDENTICAL' if not bad else 'DIFFERENT'))
    if removed:
        print(f'  vertex attributes identical; the copy only drops {removed} of the base\'s triangles')
    for b in bad:
        print('  ' + b)
    return 1 if bad else 0


if __name__ == '__main__':
    raise SystemExit(main(*sys.argv[1:]))
