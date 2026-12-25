"""old_braid.py: puts the simulated braid of work/keep_attackend/clips.npz back into Death of work/clips.npz; plait.py Death starts from it"""
from anim import *
o=np.load(P/'work/keep_attackend/clips.npz'); f=P/'work/clips.npz'; n=dict(np.load(f)); b=[i for k,i in ix.items() if k.startswith('B_Braid')]; n['Death|R'][:,b]=o['Death|R'][:,b]; n['Death|p']=r.fk(n['Death|R'],n['Death|p'][:,0]); np.savez(f,**n)
