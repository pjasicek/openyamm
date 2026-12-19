"""Audit the guard at playback rate, including contact as the hands pass each other."""
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
w=P/'work'
s=np.load(w/'surface.npz')
V,T,G=s['v'],s['tri'],s['tag']
def tree(mask):
    return BVHTree.FromPolygons(coords,T[mask].tolist(),all_triangles=True)
def near(mask,target):
    # Include face interiors in the clearance estimate on the broad leather panels.
    tri=T[mask]
    # Bracer faces span most of the forearm. Sample the full length along each edge.
    grid=np.array([[a,b,12-a-b] for a in range(13) for b in range(13-a)])/12
    pts=(grid@v[tri]).reshape(-1,3)
    return min(target.find_nearest(t)[3] for t in pts)*1000
limbs=np.isin(G,['Arm','Armlet','Nail','Bracer','Hand'])
hands=np.isin(G,['Hand','Nail','Bracer'])
x=V[T,0].mean(1)
output=[]
for f,v in enumerate(np.load(w/'Fidget_skin.npy')):
    coords=v.tolist()
    left,right=[tree(limbs&(x*side>.14)) for side in [1,-1]]
    chest=tree(np.isin(G,['Bodice','Belt','Leather edge','Skin','Neck']))
    hair=tree(np.isin(G,['Hair','Hood','Roll','Hood lining']))
    guard=tree(hands)
    assert not left.overlap(right) and not guard.overlap(chest) and not guard.overlap(hair),f
    if 36<=f<=80:
        gaps=[near((G=='Bracer')&(x*side>.14),chest) for side in [1,-1]]
        contact=near((G=='Hand')&(x<0),tree(np.isin(G,['Arm','Armlet'])&(x>.14)&(V[T,2].mean(1)>1.12)))
        output.append([f,*gaps,contact])
print('Peak guard clearances in mm',np.max(output,axis=0)[1:])
assert np.max(output,axis=0)[1:].max()<=10
np.savetxt(P/'review/s2b/fold.csv',output,delimiter=',',header='frame,left_bracer_mm,right_bracer_mm,right_hand_mm',fmt='%.3f')
