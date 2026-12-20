"""Direct comparisons to the archived submission under identical cameras."""
from sheets import *
import json
old=work/'stage1_original'
o=np.load(old/'surface.npz')
prior=np.load(old/'poses.npz')
current=np.load(work/'Standing_actual.npy',mmap_mode='r')
def capture(source,q,n,*args,**kwargs):
    mesh=o['tri'] if source=='Submitted' else tri
    return photo(q,*args,mesh=mesh,normals=n,clay_mesh=True,**kwargs)[0]

frames=[('Submitted',o['v'],o['normals']),('Revision',v,normals)]
panels=[]
for label,a,pitch,center,span in [('Front',0,0,(0,-36,1633),283),('Crown',0,89.99,(0,-9,1625),305),
                                  ('Left',90,0,(0,-19,1636),320),('Right',-90,0,(0,-19,1636),320)]:
    for source,q,n in frames:
        pic=capture(source,q,n,a,405,397,center,span,pitch)
        panels.append((source+'    /    '+label,pic))
grid('S2_hair',4,panels)
panels=[]
for a in [0,-37]:
    for s,q,n in frames:
        panels.append((s+f'    /    {a}°   /   1 m',capture(s,q,n,a,417,424,(0,-104+abs(a),1624),325,distance=1000)))
grid('S2_face',4,panels)
grid('S2_sizes',1,[(s,Image.open(path/'expression.png')) for s,path in [('Submitted',old/'review'),('Revision',folder)]])
panels=[]
for a in [0,180]:
    for label,q in [('Submitted trial',prior['stand']),('Revised trial',poses['stand']),('Standing • frame 0',current[0])]:
        panels.append((label+f'    /    {a}°',capture(label.split()[0],q,None,a,420,665,(0,0,882),1820)))
grid('S2_body',3,panels)
panels=[]
for label,q in [('Submitted',prior),('Revision',poses)]:
    for pose,a,center,span in [('raised',0,(0,0,1349),481),('hang',0,(0,-24,870),620),('hang',180,(0,-24,870),620)]:
        panels.append((label+f'   /   {pose}    {a}°',capture(label,q[pose],None,a,467,372,center,span)))
grid('S2_fit',3,panels)
# Compare the front locks with the adjacent forehead seam at both sides of the part.
stats=json.loads((work/'mesh.json').read_text())
m=stats['landmark_vertices']
points=np.unique(tri[tags=='Hair'])
seam=np.intersect1d(points,tri[tags=='Face'].ravel())
seam=seam[(v[seam,1]<-90)&(v[seam,2]>1670)]
seam=seam[np.argsort(v[seam,0])]
first=np.setdiff1d(np.intersect1d(points,tri[np.isin(tri,seam).any(1)].ravel()),seam)
first=first[(abs(v[first,0])<35)&(v[first,2]>1686)]
# Compare the two curves at equal transverse positions across the forehead.
over=np.interp(v[first,0],v[seam,0],v[seam,1])-v[first,1]
print('Outer row overhang in mm',over.round(2))
assert max(over)<=3
for s in ('','_R'):
    k=m['eye'+s]
    center=v[k]
    lip=v[m['lid_top'+s]]
    fraction=.5-(lip[2]-center[2])/10.56
    print(s,center,lip,'upper lid as fraction of diameter',fraction)
    assert abs(fraction-.15)<.02
