"""contacts.py : lowest point of every part of the corpse over the ground (Dead, first frame), in millimetres; negative = below the ground"""
import sys
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.argv = sys.argv[:1]; sys.path.insert(0, str(P / 'scripts'))
import gate as g
r = np.load(P / 'work/rig.npz'); V = g.pose('Dead', 0); N = [str(x) for x in r['parts']]; pt = r['part']; z = {}
for i, n in enumerate(N): z[n] = V[pt == i][:, 2].min() * 1000
S = np.load(P / 'work/clips.npz')
for a in ('Skull', 'Jaw', 'Crown', 'Tine', 'Cuirass', 'Wing.L', 'Wing.R', 'Sleeve.outer.L', 'Sleeve.outer.R', 'Bracer.L', 'Bracer.R', 'Hand', 'Belt', 'Buckle', 'Bone.pelvis', 'Bone.femur.L', 'Bone.femur.R', 'Bone.patella.L', 'Bone.patella.R', 'Cloth.front', 'Cloth.back', 'Boot.L', 'Boot.R', 'Sole.L', 'Sole.R'):
    q = [v for n, v in z.items() if n.startswith(a)]; print(f'{a:16s} {min(q):7.0f}' if q else f'{a:16s} -')
