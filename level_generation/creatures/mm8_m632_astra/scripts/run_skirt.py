"""Confirm the middle roll stays over the lining in the approach from the player's side."""
from level_review import *
assert final
rows=[]
for l in range(4):
    row=[render(l,'Running',t,0,18,False,1,361,336,False) for t in np.arange(6)*.122]
    rows.append(row)
save(rows,'approach.jpg',['Running across the switch   /   LOD0, 1, 2, 3   /   6 phases'])
