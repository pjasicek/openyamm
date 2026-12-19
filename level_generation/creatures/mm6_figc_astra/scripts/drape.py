"""Fit only the changed half frames, keep the welded shirt and its original weights."""
from joint import *
from multiprocessing import get_context
from capture import clips
dest=work/'s8'
def fit_motion(k):
    data=np.load(dest/(k+'.npz'))
    X,R=pose(k,(data['X'],data['R']))
    X[-1],R[-1]=X[0],R[0]
    np.savez(dest/(k+'_fit.npz'),X=X,R=R)
if __name__=='__main__':
    import sys
    with get_context('fork').Pool(3) as pool:
        pool.map(fit_motion,sys.argv[1:] or clips)
