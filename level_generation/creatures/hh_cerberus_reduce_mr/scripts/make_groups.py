#!/usr/bin/env python3
"""Keep set and decimation groups of the Cerberus (work/mesh_in.npz order), from work/regions.npz.
Kept exactly: the MawGlow surfaces (3 x 120) and the eyes (6 x 92-96). Each head (centre, L, R) is split into its
own groups so the group borders (lip/jaw line by dominant bone, neck ring, shell/neck) stay exactly where they are and
the weights of every new vertex come only from its own group (piece_weights.py):
  1x upper head shell (Head), 2x lower jaw shell (Jaw), 3x upper teeth, 4x lower teeth, 5x tongue, 6x neck
  (x = 0 centre, 1 left, 2 right); 70 paws, 71 legs, 72 tail; 0 (free) torso.
Base ratios per kind come from the environment (RATIOS='shell:0.75,teeth:0.45,...'); the ladder scales them.
-> work/keep.npy, work/groups.npy, work/group_ratios.txt (REA_GROUP_RATIOS string at scale 1)"""
import collections
import os
import numpy as np
r = np.load('work/regions.npz'); side, kind, dom = r['side'], r['kind'], r['dom']
base = np.array([d[:-2] if d.endswith(('_L', '_R')) else d for d in dom])
keep = np.isin(kind, ['maw', 'eye'])
if os.environ.get('KEEP_EXTRA'):
    for path in os.environ['KEEP_EXTRA'].split(','):
        keep |= np.load(path)
g = np.zeros(len(kind), int)
jaw = base == 'Jaw'
g[(kind == 'shell') & ~jaw] = 10; g[(kind == 'shell') & jaw] = 20
g[(kind == 'teeth') & ~jaw] = 30; g[(kind == 'teeth') & jaw] = 40
g[kind == 'tongue'] = 50; g[kind == 'neck'] = 60
head = g > 0
g[head] += side[head]
g[kind == 'paw'] = 70; g[kind == 'leg'] = 71; g[kind == 'tail'] = 72
g[keep] = -1
ratios = dict(kv.split(':') for kv in os.environ.get(
    'RATIOS', 'shell:0.75,teeth:0.45,tongue:0.6,neck:0.7,paw:0.6,leg:0.7,tail:0.7').split(','))
kind_of = {10: 'shell', 20: 'shell', 30: 'teeth', 40: 'teeth', 50: 'tongue', 60: 'neck', 70: 'paw', 71: 'leg', 72: 'tail'}
spec = []
for label in sorted(set(g.tolist()) - {-1, 0}):
    k = kind_of[label if label >= 70 else label // 10 * 10]
    spec.append(f'{label}:{ratios[k]}')
np.save('work/keep.npy', keep); np.save('work/groups.npy', g)
open('work/group_ratios.txt', 'w').write(','.join(spec))
print('KEEP', int(keep.sum()), 'GROUPS', dict(sorted(collections.Counter(g.tolist()).items())))
print('RATIOS', ','.join(spec))
