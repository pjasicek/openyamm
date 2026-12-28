"""Recast the bright pixels at the right horn in the front one-metre view, with both windings."""
from PIL import Image
from view import Model, OUT, new, np

m = Model(new, textures=False)
v = m.pose('Standing', 0)[0]
h = v[np.isin(m.owner, ['B_Head','Jaw'])]
center = (h.min(0)+h.max(0))/2
_, depth = m.draw('Standing', 0, 0, (428,418), .565, center, persp=1, exclude=True, paint=True)
a,b,c = v[m.f[m.f.max(1)<m.count]].transpose(1,0,2)
u, w = b-a, c-a
normal = np.cross(u,w)
r = center+[0,0,1]-a
ns,nt = np.cross(r,w),np.cross(u,r)
dist = -(r*normal).sum(1)

def hit(x,y):
    ray = np.array([(x-214)*.565/428, (209-y)*.565/428, -1.])
    den = normal@ray
    den[abs(den)<1e-14] = np.nan
    s,t = (ns@ray)/den, (nt@ray)/den
    return np.any((dist/den>0)&(s>=0)&(t>=0)&(s+t<=1))

sky = depth < -90
y,x = np.nonzero(sky[178:202,318:339])
x,y = x+318,y+178
assert len(x)>0 and all(not hit(i,j) for i,j in zip(x,y))
assert all(hit(i,j) for i,j in [(323,194),(340,194)])
with (OUT/'wedge.txt').open('w') as stream:
    print('Standing, key 0. Both windings. Control rays on rim and horn hit.', file=stream)
    print(len(x),'background pixels, zero intersections. one_metre.jpg x,y', file=stream)
    np.savetxt(stream,np.c_[x+430,y+105],fmt='%d')
photo = np.asarray(Image.open(OUT/'one_metre.jpg'))[245:345,710:810]
compare = photo.copy()
compare[sky[140:240,280:380]] = [0,240,230]
Image.fromarray(np.hstack((photo,compare))).resize((1000,500),Image.Resampling.NEAREST).save(OUT/'wedge.png')
