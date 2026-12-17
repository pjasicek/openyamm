"""Copy constant joint rotations (a solved fist's fingers or thumb: the same local rotation in the rest pose and on every
key) from one GLB into another of the same rig, for a quick check of a fist change on an already built export or viewer
GLB without a rebuild. Joints are named in the source; --map 'Bip01 R :Bip01 L ' renames a prefix for the target.
Usage: copy_joint_rot.py <src glb> <dst glb> <out glb> --joints 'Bip01 R Thumb1,Bip01 R Thumb2,Bip01 R Thumb3'
       [--map 'Bip01 R :Bip01 L ']"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb

ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('out')
ap.add_argument('--joints', required=True); ap.add_argument('--map', default='')
a = ap.parse_args()
s = Glb(Path(a.src)); d = Glb(Path(a.dst))
sn = {n.get('name'): i for i, n in enumerate(s.json['nodes'])}
dn = {n.get('name'): i for i, n in enumerate(d.json['nodes'])}
old, new = (a.map.split(':') + [''])[:2] if a.map else ('', '')
for name in a.joints.split(','):
    q = [float(v) for v in s.json['nodes'][sn[name]]['rotation']]
    j = dn[name.replace(old, new, 1) if old else name]
    d.json['nodes'][j]['rotation'] = q
    for anim in d.json.get('animations', []):
        for ch in anim['channels']:
            if ch['target']['node'] == j and ch['target']['path'] == 'rotation':
                smp = anim['samplers'][ch['sampler']]
                smp['output'] = d.append_accessor(np.tile(q, (len(d.accessor(smp['input'])), 1)).astype(np.float32), 'VEC4')
d.write(Path(a.out))
print('COPIED', a.joints, '->', a.out)
