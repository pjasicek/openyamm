"""One continuous sweep from the parting to the previous ninth ring. Distances in mm."""
import numpy as np,json
from pathlib import Path
from scipy.interpolate import CubicSpline, PchipInterpolator
from collections import Counter
w=Path(__file__).resolve().parents[1]/'work'
base=w/'s3a'
s=json.loads((base/'sections.json').read_text())
d=dict(np.load(base/'surface.npz'))
v,t,g=d['v']*1000,d['tri'],d['tag']
wave=s['waves']
take=(g=='Hair') & ~np.isin(t,np.ravel([a[9:] for a in wave])).all(1)
ids=np.setdiff1d(t[take],t[~take])
# Welding both locks to the scalp removes four vertices at the same face count.
pool=iter(ids[:-4])
cuts=set(map(tuple,d['sharp']))
cuts={e for e in cuts if not set(e).intersection(ids)}
def put(q):
    i=next(pool)
    v[i]=q
    return i
faces=[]
def stitch(a,b):
    # Zip two unequal arcs in order, splitting to the closer opposite edge.
    i=j=0
    while i<len(a)-1 or j<len(b)-1:
        if j==len(b)-1 or (i<len(a)-1 and np.linalg.norm(v[a[i+1]]-v[b[j]])<=np.linalg.norm(v[a[i]]-v[b[j+1]])):
            tri=[a[i],a[i+1],b[j]]
            i+=1
        else:
            tri=[a[i],b[j+1],b[j]]
            j+=1
        if len(set(tri))==3:faces.append(tri)
def strip(a,b):
    for i in range(len(a)-1):stitch(a[i:i+2],b[i:i+2])
# Seven splines drawn in front (x,z) and side (y,z). The centreline is shared.
# Stand the first two waves proud of the brow, then sweep back at the ear.
control=np.array([
[[0,-105,1596],[0,-115,1607],[0,-121,1620],[0,-117,1634],[0,-106,1645],[0,-83,1651],[0,-40,1655]],
[[16,-109,1612],[17,-119,1619],[18,-124,1630],[19,-119,1641],[20,-105,1650],[20,-81,1656],[22,-37,1660]],
[[33,-107,1614],[34,-116,1621],[36,-118,1632],[38,-111,1641],[39,-99,1648],[41,-77,1651],[43,-32,1655]],
[[43,-98,1601],[46,-108,1610],[50,-110,1621],[54,-104,1631],[56,-93,1637],[58,-70,1640],[62,-25,1645]],
[[49,-91,1582],[55,-100,1591],[61,-101,1602],[65,-96,1611],[70,-82,1617],[73,-60,1622],[76,-16,1627]],
[[61,-82,1561],[65,-89,1569],[72,-90,1580],[78,-82,1589],[85,-67,1593],[87,-48,1599],[85,-4,1603]],
[[68,-61,1544],[73,-69,1550],[81,-70,1558],[90,-63,1565],[99,-51,1568],[104,-32,1574],[100,10,1578]],
[[70,-36,1530],[77,-46,1535],[89,-47,1541],[101,-42,1544],[111,-31,1544],[114,-11,1549],[110,27,1551]],
[[66,-19,1512],[78,-24,1516],[95,-23,1519],[112,-14,1520],[121,-2,1520],[123,19,1523],[112,46,1525]],
[[60,-9,1490],[73,-13,1491],[92,-6,1494],[108,6,1495],[118,22,1493],[106,43,1496],[85,49,1499]],
[[49,-4,1473],[64,-14,1475],[84,-5,1476],[102,9,1477],[113,24,1476],[98,39,1478],[76,37,1479]]
],float)
root=PchipInterpolator(np.arange(7),control[0],axis=0)(np.arange(13)/2)
part=[0]+[put(p) for p in root[1:]]
center=[part[-1]]+[put([0,y,z]) for y,z in [(12,1654),(64,1624),(89,1572),(83,1515),(62,1488)]]+[727]
charts=[]
for side in [1,-1]:
    start=len(faces)
    mirror=[side,1,1]
    end=np.roll(wave[int(side>0)][9],1)
    guides=np.concatenate((control*mirror,v[end[:13:2]][None]))
    stations=np.array([0,2,4,5,6.3,7.8,9.3,10.6,11.8,13.2,14.4,15])
    knots=CubicSpline(stations,guides,axis=0)(np.arange(16))
    sheet=CubicSpline(np.arange(7),knots,axis=1)(np.arange(13)/2)
    sheet[0]=v[part]
    sheet[-1]=v[end[:13]]
    normals=np.cross(np.gradient(sheet,axis=0),np.gradient(sheet,axis=1))*side
    normals/=np.linalg.norm(normals,axis=-1,keepdims=True)
    for i in range(1,15):
        for j in range(1,12,2):
            sheet[i,j]+=normals[i,j]*3.8*min(1,i/2,(15-i)/3)
    # Keep the outer guide inside the hood, with a tighter return at the temple.
    sheet[1:13,7:,0]*=np.array([.995,.98,.955,.933,.93,.938])
    sheet[:8,7:,2]-=np.array([0,2,4,5,4,3])
    grid=np.array([part]+[[put(q) for q in row] for row in sheet[1:15]]+[list(end[:13])])
    charts.append(grid)
    for a,b in zip(grid.T,grid.T[1:]):strip(a,b)
    # Inner return tucks under the front edge into the original skin loop.
    line=([0,1,2,3,4,5,6,7,25,41,50,59,68,83,98,114,130,146,162,178,194,210,225,240,248,256,264,279,294,309,324,339,354]
        if side>0 else [0,759,760,761,762,763,764,765,782,797,805,813,821,835,849,864,879,894,909,924,939,954,968,982,990,998,1006,1020,1034,1048,1062,1076,1090])
    path=[[6,-108,1601],[14,-107,1607],[24,-101,1610],[33,-96,1608],[41,-90,1599],[46,-85,1585],[49,-77,1572],[54,-65,1559],[60,-51,1545],[64,-35,1532],[63,-22,1514],[57,-11,1497],[52,-6,1479]]
    inner=[0]+[put(np.array(q)*mirror) for q in path]+[end[0]]
    for edge in zip(line,line[1:]):cuts.add(tuple(sorted(edge)))
    stitch(line+[end[0]],inner)
    stitch(inner,grid[:,0])
    # Round off the back, closing into the neck and the inner side of the lock.
    nape=[354,723,724,725,726,727] if side>0 else [1090,1443,1444,1445,1446,727]
    for edge in zip(nape,nape[1:]):cuts.add(tuple(sorted(edge)))
    ridge1=[[40,1,1650],[64,14,1631],[77,28,1603],[86,48,1576],[92,65,1548],[89,67,1517],[64,53,1491]]
    ridge2=[[24,15,1651],[40,39,1631],[48,57,1604],[52,77,1575],[54,85,1542],[50,79,1513],[37,58,1491]]
    a=[part[-1]]+[put(np.array(q)*mirror) for q in ridge1]+[end[15]]
    b=[part[-1]]+[put(np.array(q)*mirror) for q in ridge2]+[nape[2]]
    faces.append([grid[0,-1],grid[1,-1],a[1]])
    stitch(list(grid[1:,-1])+list(end[13:16]),a[1:-1])
    stitch(a[:-1]+list(end[15:])+[end[0]]+nape[:2],b[:-1])
    faces.append([nape[1],nape[2],b[-2]])
    stitch(b+nape[3:],center)
    if side<0:faces[start:]=[r[::-1] for r in faces[start:]]
print('budget',len(faces),take.sum(),next(pool,None))
assert len(faces)==take.sum()
t[take]=faces
# Keep the diagonals and corner order used by the head unwrap as the guides bend.
layout=np.load(w/'loft_layout.npz')
assert np.array_equal(layout['grids'],charts)
t[take]=layout['tri'][take]
edges=Counter((a,b) for row in t for a,b in zip(row,np.roll(row,1)))
assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
charts=np.array(charts)
np.savez(w/'loft.npz',v=v,tri=t,grids=charts,spare=ids[-4:],free=ids[:-4],sharp=sorted(cuts))
