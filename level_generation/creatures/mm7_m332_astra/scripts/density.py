"""Spend more of the independent head set on the face, preserving the uncut eye and mouth region."""
from pathlib import Path
import numpy as np
w=Path(__file__).resolve().parents[1]/'work'
assert not (w/'uv.blend').exists()
d=dict(np.load(w/'flat_head.npz'))
uv=d['uv']
groups=d['group']
for mask,share in [(groups==1,.315),(groups==2,.050),(groups==3,.148),(groups==4,.100),
                   (groups==5,.007),(groups>=100,.05)]:
    area=np.linalg.det(uv[mask,1:]-uv[mask,:1])/2
    assert area.min()>0
    uv[mask]*=np.sqrt(share/area.sum())
np.savez(w/'cut_head.npz',**d)
