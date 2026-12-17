#!/usr/bin/env python3
"""Copy one clip's animation channels of some joints from a donor GLB into a body with the same skeleton (lane F1,
2026-12-12: the soldier's AttackThrust left arm back to its state before a later solve, to be solved again).

For every channel of <clip> in the donor whose target node name matches --joints (regex) and whose path is in --paths,
the donor's input and output values are appended to the body as new accessors and the body's channel of that node and
path points at them (a channel is added where the body has none). Body channels of matching joints and paths that the
donor's clip lacks are removed (the donor's rest then holds, as in the donor). Nothing else changes.

Usage: splice_clip_channels.py <body glb> <donor glb> <out glb> --clip AttackThrust --joints '^Bip01 L (UpperArm|...)'
       [--paths rotation]"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('donor')
ap.add_argument('out')
ap.add_argument('--clip', required=True)
ap.add_argument('--joints', required=True)
ap.add_argument('--paths', default='rotation')
args = ap.parse_args()
paths = set(args.paths.split(','))
rx = re.compile(args.joints)
KINDS = {'translation': 'VEC3', 'rotation': 'VEC4', 'scale': 'VEC3'}

g, d = Glb(args.body), Glb(args.donor)
gn = [n.get('name', '') for n in g.json['nodes']]
dn = [n.get('name', '') for n in d.json['nodes']]
gi = {n: i for i, n in enumerate(gn)}
ga = next(a for a in g.json['animations'] if a['name'] == args.clip)
da = next(a for a in d.json['animations'] if a['name'] == args.clip)

donor = {}
for ch in da['channels']:
    name, path = dn[ch['target']['node']], ch['target']['path']
    if rx.search(name) and path in paths:
        donor[(name, path)] = da['samplers'][ch['sampler']]
missing = [n for n, _ in donor if n not in gi]
if missing:
    sys.exit(f'body lacks joints {missing}')

keep, replaced, removed = [], 0, 0
for ch in ga['channels']:
    key = (gn[ch['target']['node']], ch['target']['path'])
    if rx.search(key[0]) and key[1] in paths and key not in donor:
        removed += 1
        continue
    keep.append(ch)
ga['channels'] = keep
have = {(gn[ch['target']['node']], ch['target']['path']): ch for ch in ga['channels']}
for (name, path), s in sorted(donor.items()):
    t = g.append_accessor(d.accessor(s['input']), 'SCALAR')
    o = g.append_accessor(d.accessor(s['output']), KINDS[path])
    ga['samplers'].append({'input': t, 'output': o, 'interpolation': s.get('interpolation', 'LINEAR')})
    k = len(ga['samplers']) - 1
    if (name, path) in have:
        have[(name, path)]['sampler'] = k
        replaced += 1
    else:
        ga['channels'].append({'sampler': k, 'target': {'node': gi[name], 'path': path}})
g.write(args.out)
print(f'{args.clip}: {len(donor)} donor channels, {replaced} replaced, {len(donor) - replaced} added, '
      f'{removed} removed')
