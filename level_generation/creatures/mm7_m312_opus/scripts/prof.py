import cProfile,pstats,sys; sys.argv=['x']
from mot import *
import time
d=mm9('Standing'); d.M=resample(d.M,20,True); R,root=retarget(d,spread=9.)
pr=cProfile.Profile(); pr.enable(); put('Standing',R,root,True); pr.disable(); pstats.Stats(pr).sort_stats('cumtime').print_stats(22)
