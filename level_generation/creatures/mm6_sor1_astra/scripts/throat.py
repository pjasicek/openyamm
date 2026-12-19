"""Reassign just the eight yoke quads opening onto the necklace on the frozen bind."""
from inputs import *
s=json.loads((work/'sections.json').read_text())
d=np.load(work/'pre3/surface.npz')
a,b=s['neck'][-1],s['chest'][0]
sel=np.zeros(len(d['tri']),bool)
for i in [-4,-3,-2,-1,2,3,4,5]:
    f=np.isin(d['tri'],[a[i-1],a[i],b[i-1],b[i]]).all(1)
    assert f.sum()==2
    sel|=f
tags=d['tags']
assert (tags[sel]=='Robe').all()
tags[sel]='Neck'
np.savez(work/'surface.npz',**{**d,'tags':tags})
print('New throat triangles',np.flatnonzero(sel))
# Keep all other body corners exactly where they were in 3a.
packed=np.load(work/'pre3/body_packed.npz')
ok=~sel[packed['which']]
np.savez(work/'body_packed.npz',**{k:packed[k][ok] for k in ('which','uv')})
