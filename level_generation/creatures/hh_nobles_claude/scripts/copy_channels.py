"""V-C2b-court: channel subset of a motion_fix npz, optionally renamed to another clip prefix, for a GLB on the same
rig (the Noble_* head/neck clearances onto GK_* and the bosses' Noble_* clips).

    copy_channels.py <in.npz> <out.npz> <node,node,...> [<from prefix> <to prefix>] [--clips c1,c2]
Then: motion_fix_court.py apply <glb> <out glb> <out.npz>
"""
import sys
import numpy as np

a = sys.argv[1:]
clips = None
if '--clips' in a:
    i = a.index('--clips'); clips = set(a[i + 1].split(',')); a = a[:i] + a[i + 2:]
src, dst, nodes = a[0], a[1], set(a[2].split(','))
fr, to = (a[3], a[4]) if len(a) > 4 else ('', '')
d = np.load(src); out = {}
for k in d.files:
    if k.startswith('__'):
        continue
    clip, node, path, kind = k.split('|')
    if node in nodes and (clips is None or clip in clips):
        out[f'{clip.replace(fr, to, 1) if fr else clip}|{node}|{path}|{kind}'] = d[k]
np.savez_compressed(dst, **out)
print('COPIED', len(out) // 2, 'channels ->', dst)
