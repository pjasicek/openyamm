#!/usr/bin/env python3
"""Lane L6 grip fixes: what a grip fix changed, channel by channel (a companion to each project's scripts/glb_diff.py,
which only says "nodes" / "<clip> sampler output" for a texture pass). Lists:
- node rest TRS that differ (node, path, before -> after);
- per animation channel (clip, node, path) whose sampled data or key times differ, with the max change;
- anything else: skins, inverse binds, mesh attributes (positions, normals, joints, weights, UVs, indices of every
  primitive of every mesh), materials, images.
Exit 0 when only the channels/rests named by --allow (node names, comma separated) changed.
Usage: l6_channel_diff.py <before glb> <after glb> [--allow Node1,Node2,...]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

args = [x for x in sys.argv[1:] if not x.startswith('--allow')]
allow = set()
for i, x in enumerate(sys.argv):
    if x == '--allow':
        allow = set(sys.argv[i + 1].split(','))
        args.remove(sys.argv[i + 1])
a, b = Glb(args[0]), Glb(args[1])
A, B = a.json, b.json
names = [n.get('name') for n in A['nodes']]
other = []
changed = []
if names != [n.get('name') for n in B['nodes']]:
    other.append('node names/order')
for i, (na, nb) in enumerate(zip(A['nodes'], B['nodes'])):
    for k in sorted(set(na) | set(nb)):
        if k in ('translation', 'rotation', 'scale'):
            va = np.array(na.get(k, [0, 0, 0, 1] if k == 'rotation' else ([1, 1, 1] if k == 'scale' else [0, 0, 0])))
            vb = np.array(nb.get(k, [0, 0, 0, 1] if k == 'rotation' else ([1, 1, 1] if k == 'scale' else [0, 0, 0])))
            if not np.allclose(va, vb, atol=1e-7):
                changed.append((names[i], f'rest {k}', f'{np.round(va, 5).tolist()} -> {np.round(vb, 5).tolist()}'))
        elif na.get(k) != nb.get(k):
            other.append(f'node {names[i]} {k}')
if len(A['skins']) != len(B['skins']) or any(sa['joints'] != sb['joints'] for sa, sb in zip(A['skins'], B['skins'])):
    other.append('skin joints')
elif not all(np.array_equal(a.accessor(sa['inverseBindMatrices']), b.accessor(sb['inverseBindMatrices']))
             for sa, sb in zip(A['skins'], B['skins'])):
    other.append('inverse binds')
if [x.get('name') for x in A['animations']] != [x.get('name') for x in B['animations']]:
    other.append('clip names')
for ca, cb in zip(A['animations'], B['animations']):
    if len(ca['channels']) != len(cb['channels']):
        other.append(f"{ca['name']} channel count")
        continue
    for ha, hb in zip(ca['channels'], cb['channels']):
        if ha['target'] != hb['target']:
            other.append(f"{ca['name']} channel targets")
            continue
        sa, sb = ca['samplers'][ha['sampler']], cb['samplers'][hb['sampler']]
        ia, ib = a.accessor(sa['input']), b.accessor(sb['input'])
        oa, ob = a.accessor(sa['output']), b.accessor(sb['output'])
        n = names[ha['target']['node']]
        if not np.array_equal(ia, ib) or sa.get('interpolation') != sb.get('interpolation'):
            changed.append((n, f"{ca['name']} {ha['target']['path']} times/interp", ''))
        elif not np.array_equal(oa, ob):
            changed.append((n, f"{ca['name']} {ha['target']['path']}", f'max change {np.abs(oa - ob).max():.4f}'))
if [m.get('name') for m in A['meshes']] != [m.get('name') for m in B['meshes']]:
    other.append('mesh names')
for ma, mb in zip(A['meshes'], B['meshes']):
    for k, (pa, pb) in enumerate(zip(ma['primitives'], mb['primitives'])):
        if pa.get('material') != pb.get('material'):
            other.append(f"{ma['name']}[{k}] material")
        for att in sorted(set(pa['attributes']) | set(pb['attributes'])):
            if att not in pa['attributes'] or att not in pb['attributes'] or \
                    not np.array_equal(a.accessor(pa['attributes'][att]), b.accessor(pb['attributes'][att])):
                other.append(f"{ma['name']}[{k}] {att}")
        if not np.array_equal(a.accessor(pa['indices']), b.accessor(pb['indices'])):
            other.append(f"{ma['name']}[{k}] indices")
if A.get('materials') != B.get('materials'):
    other.append('materials')
if A.get('images') is not None and len(A['images']) != len(B.get('images', [])):
    other.append('image count')
else:
    for k, im in enumerate(A.get('images', [])):
        va = A['bufferViews'][im['bufferView']]
        vb = B['bufferViews'][B['images'][k]['bufferView']]
        ba = a.bin[va.get('byteOffset', 0):va.get('byteOffset', 0) + va['byteLength']]
        bb = b.bin[vb.get('byteOffset', 0):vb.get('byteOffset', 0) + vb['byteLength']]
        if ba != bb:
            other.append(f'image {k} bytes')
by_node = {}
for n, what, how in changed:
    by_node.setdefault(n, []).append((what, how))
for n, rows in by_node.items():
    clips = sorted({w.split()[0] for w, _ in rows if not w.startswith('rest')})
    paths = sorted({w.split()[1] for w, _ in rows if not w.startswith('rest')})
    rests = [f'{w} {h}' for w, h in rows if w.startswith('rest')]
    mx = max((float(h.split()[-1]) for w, h in rows if h.startswith('max change')), default=0.0)
    print(f'CHANGED {n}: {paths} in {len(clips)} clip(s) {clips} (max key change {mx:.4f})' + (f'; {rests}' if rests else ''))
print('OTHER DIFFERENCES: ' + ', '.join(other) if other else 'no other differences (skins, binds, meshes, weights, '
      'UVs, materials, images identical)')
bad = other or [n for n in by_node if allow and n not in allow]
if bad:
    print('UNEXPECTED:', bad)
sys.exit(1 if bad else 0)
