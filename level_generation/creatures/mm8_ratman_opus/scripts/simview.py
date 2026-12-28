import sys, numpy as np, shot; from nb import *
D = np.load(W / 'cloth_in.npz'); ms = [(D['bv'], D['bf'], 'skin'), (D['tv'], D['tf'], 'skin')]; shot.COL.update(pants=(.09, .22, .08), vest=(.50, .48, .42))
for n in sys.argv[1].split(','): q = np.load(W / f'{n}.npz'); v, f, _ = subdiv(q['v'], q['f'], np.array(['x'] * len(q['f'])), None, 1); ms.append((v, f, 'pants' if n[0] == 'p' else 'vest'))
shot.save(shot.hcat([shot.small(shot.view(ms, d, h=1500, box=(-.42, .42, .15, 1.5))) for d in ((0, -1, 0), (-1, 0, 0), (0, 1, 0), (.7, -.7, .1))]), W / 'tmp/sim.png')
