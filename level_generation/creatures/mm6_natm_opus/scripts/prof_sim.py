"""Where sim.py spends its time: twelve frames of one clip."""
import cProfile, pstats, sys, time
sys.argv = ['x']
import sim
from sim import *
c = 'Standing'; R, p = d[c + '|R'][:12].copy(), d[c + '|p'][:12].copy(); t0 = time.time(); q = cProfile.Profile(); q.enable(); sim.run(c, R, p, False, 0., None, False); q.disable(); print('seconds', round(time.time() - t0, 1)); pstats.Stats(q).sort_stats('tottime').print_stats(14)
