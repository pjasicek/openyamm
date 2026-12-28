"""Sample the drape on the skinned mesh at Standing key 0. Distances in mm."""
from export import *
from bvh import Tree
g=Glb(model)
xyz=g.verts(0,g.pose(g.frame('Standing',0))[0])
if g.d.get('images'):
    idx=np.load(W/'indices.npy')
else:
    idx=np.concatenate([np.flatnonzero(mats==g.d['materials'][p['material']]['name'])
                        for p in g.d['meshes'][0]['primitives']])
x=xyz[np.unique(idx,return_index=True)[1]]
coat=Tree(x,f[np.isin(tags[f[:,0]],['vest','edge','shirt','belt','buckle'])])
hair=x[tags=='beard'].reshape(12,44,3)
print('loft row / mean height / min clearance at back / projected depth / width / depth:width')
for i,r in enumerate(hair[4:],4):
    depth,width=np.ptp(r,axis=0)[[2,0]]
    rear=r[35:]
    points=np.vstack([rear[:-1]*(1-u)+rear[1:]*u for u in np.linspace(0,1,21)])
    dist=coat.near(points)[0]*1000
    if i>=5:assert 5<=dist.min()<=15,(i,dist.min())
    print(i,*(round(k*1000,2) for k in [r[:,1].mean(),dist.min()/1000,depth,width]),round(depth/width,3))
print('lowest tip',round(1000*hair[:,:,1].min(),2))
# Profile measurements at constant heights, independent of the stagger between rows.
tri=x[f[tags[f[:,0]]=='beard']]*1000
p=tri.reshape(-1,3)
q=np.roll(tri,1,axis=1).reshape(-1,3)
print('height / silhouette depth / width / depth:width')
for y in range(940,639,-20):
    a=(p[:,1]<y)!=(q[:,1]<y)
    d=q[a]-p[a]
    width,_,depth=np.ptp(p[a]+d*((y-p[a,1])/d[:,1])[:,None],axis=0)
    print(y,round(float(depth),2),round(float(width),2),round(float(depth/width),3))
