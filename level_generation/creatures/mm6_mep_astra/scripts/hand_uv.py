"""Open the pinched UV cut between the curled ring and little fingers."""
from pathlib import Path
import numpy as np
w=Path(__file__).resolve().parents[1]/'work'
assert not (w/'uv.blend').exists()
d=dict(np.load(w/'body_partuv.npz'))
t=np.load(w/'bound.npz')['tri'][d['which']]
uv=d['uv']
# Separate in the local cross-seam direction independently of the packing rotation.
axis=uv[6309,0]-uv[6448,1]
axis=axis/np.linalg.norm(axis)
for vertex,shift in [(5689,5),(5698,3),(5896,-3.5),(5897,-3)]:
    sel=(t==vertex)&(d['island']==d['island'][6309])[:,None]
    assert len(np.unique(uv[sel],axis=0))==1
    uv[sel]+=axis*shift/2048
d['uv']=uv.astype('f').astype(float)
np.savez(w/'body_uv.npz',**d)
