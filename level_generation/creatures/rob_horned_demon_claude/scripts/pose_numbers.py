"""Posture numbers of the bind pose and of clips at given times: pelvis and head height, trunk lean (pelvis -> neck
from vertical, + forward), leg joint heights and the lowest point. Args: <glb> [clip:time ...]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); names = [n.get('name') for n in m.glb.json['nodes']]; ix = {n: i for i, n in enumerate(names)}


def show(label, W, low):
    p = lambda n: W[ix['Bip01 ' + n]][:3, 3]
    tr = p('Neck') - p('Pelvis'); lean = np.degrees(np.arctan2(tr[2], tr[1]))
    legs = ' '.join('%s %.2f' % (n, p('L ' + n)[1]) for n in ('Thigh', 'Calf', 'HorseLink', 'Foot'))
    fwd = ' '.join('%s %+.2f' % (n, p('L ' + n)[2]) for n in ('Thigh', 'Calf', 'HorseLink', 'Foot'))
    print('%-16s pelvis %.2f head %.2f lean %+.0f  low %+.3f | y: %s | z: %s' % (label, p('Pelvis')[1], p('Head')[1], lean, low, legs, fwd))


show('bind', m.world({}), m._extreme.__func__ and 0.0)
for a in sys.argv[2:]:
    c, t = a.split(':'); W = m.world(m.sample(c, float(t)))
    show(a, W, m.lowest(c, float(t)))
