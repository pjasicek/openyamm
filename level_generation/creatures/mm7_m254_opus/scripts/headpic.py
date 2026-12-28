"""Close clay pictures of the base body's head and hand (work/body.npz) -> work/tmp/h.png, hand.png"""
import sys
from nb import *
import shot
b = np.load(W / 'body.npz'); J = json.loads((W / 'body_joints.json').read_text()); e = J['eye.L'][0]; m = [(b['v'], b['f'], 'steel')]
shot.save(shot.hcat([shot.small(shot.view(m, shot.DIR[d], center=(0, -.06, e[2] - .02), wide=.27, h=1400)) for d in ('front', 'q', 'left')]), W / 'tmp/h.png')
w = J['wrist.L'][0]; shot.save(shot.hcat([shot.small(shot.view(m, d, center=np.array(w) + [0, -.06, -.06], wide=.26, h=1200)) for d in ((1, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 1, 0))]), W / 'tmp/hand.png')
