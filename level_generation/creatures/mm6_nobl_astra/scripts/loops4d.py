"""Lay out matching facial loops in the original bind mesh. Run inside Blender."""
from pathlib import Path
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
import numpy as np

work=Path(__file__).resolve().parents[1]/'work'
d=work/'faces4d'
d.mkdir(exist_ok=True)
mesh=np.load(work/'bound.npz')
t=mesh['tri']
v=np.load(work/'bind4.npy')*1000
tags=mesh['tag']
face=np.isin(tags,'Face Brow Eye Iris Pupil Lash Lip Moustache'.split())
lookup={tuple(x):i for i,x in enumerate(v)}
mirror=np.arange(len(v))
for i in np.unique(t[face]):
    mirror[i]=lookup[tuple(v[i]*[-1,1,1])]
q=np.load(d/'queries.npz')
tree=BVHTree.FromPolygons(q['v'].tolist(),t.tolist(),all_triangles=True)

def nearest(points):
    hits=[tree.find_nearest(p) for p in points.reshape(-1,3)]
    result=np.array([(*q,j) for q,n,j,r in hits])
    return result.reshape(*points.shape[:-1],4)

def rim(f):
    links={(i,j) for a,b,c in f for i,j in [(a,b),(b,c),(c,a)]}
    edges={i:j for i,j in links if (j,i) not in links}
    loop=[next(iter(edges))]
    while edges:loop.append(edges.pop(loop[-1]))
    assert loop.pop()==loop[0]
    return loop

def patch(level):
    full=level==1
    old=np.load(work/'lodcut'/('mesh3600.npz' if full else 'mesh1400.npz'))['faces']
    border=rim(old[face&(old[:,0]>=0)])
    # Open the skin out at the temples and under the jaw for constrained triangulation.
    x,y,z=v.T
    plane=np.column_stack([x+np.clip(x/39,-1,1)*(y+60)*.59,z-np.clip((1508-z)/23,0,1)*np.maximum(0,y+66)])
    for r,start in enumerate([225,238,251,264,277,290]):
        plane[start:start+13,1]=1503-[0,8,18,30,40,58][r]+np.arange(13)*.86
        plane[mirror[start:start+13],1]=plane[start:start+13,1]
    # Parameter radii separate the folds at the top of the eye where the lid covers the cornea.
    for start,rx,rz in [(334,2,2),(358,5,4),(309,15,6),(382,16,7.6)]:
        a=np.arange(24)*np.pi/12
        if start in (309,382):a[13:]=a[:12:-1]
        plane[start:start+24]=plane[333]+np.c_[-rx*np.cos(a),rz*np.sin(a)]
    plane[487]=[22,1518.25]
    plane[535]=[27,1518.25]
    plane[544]=[23,1515]
    mid=([0,26,45,57,83,97,125,153,194,526,507,478,517,536,225,238,251,264,277] if full
         else [0,26,45,97,153,526,478,536,225,251,277])
    side=([7,10,36,55,80,164,216,248,258,268] if full else [8,36,80,216,258])
    extra=([42,47,54,58,60,63,85,87,99,102,105,117,127,128,144,
            162,183,198,202,214,220,230,241,245,254,256] if full
           else [48,61,84,102,105,198,220,230,254])
    brow=[29,303,305,307,308,36,35,33,31] if full else [29,306,36,33]
    pupil=[334+i for i in (range(0,24,3) if full else range(0,24,6))]
    iris=[358+i for i in ([0,3,6,9,12,15,18,21] if full else [0,4,8,12,18])]
    eye=[309+i for i in ([0,1,3,5,7,9,11,12,22,18,14] if full else [0,6,12,18])]
    lash=eye[1:7]+[393,391,388,385,383] if full else eye[:3]+[388]
    lips=[526,528,531,533,535,544,542,540,538,536] if full else [526,531,535,541,536]
    seam=[478,481,484,487,535] if full else [478,487,535]
    lines=[mid,seam]
    if full:lines.extend([[507,510,513,535],[517,520,523,535],[83,85,87,102,117],[97,99,128,144]])
    # Outer ring is shared with the exact 4c hair and neck. Only the inner patch is mirrored.
    polys=[border,mid+side[::-1],brow,eye,iris,pupil,lash,lips+[517,478,507] if full else lips+[478]]
    names=['Rim','Face','Brow','Eye','Iris','Pupil','Lash','Lip']
    ids=sorted({333,*extra}.union(*polys,*lines))
    ids=sorted(set(ids).union(mirror[side]))
    def indices(row):return [ids.index(k) for k in row]
    edges=[(ids.index(i),ids.index(j)) for line in lines+[mirror[[0,*side,277]]] for i,j in zip(line,line[1:])]
    cells=[indices(line) for line in polys+[mirror[polys[1]].tolist()]]
    points,_,faces,orig,_,_=delaunay_2d_cdt(plane[ids].tolist(),edges,cells,1,1.e-6)
    assert len(points)==len(ids),[p for p,o in zip(points,orig) if len(o)!=1]
    result=[]
    def pair(name,row):
        result.extend([(name,row),(name,mirror[row][::-1])])
    def inside(p,line):
        a,b=plane[line].T
        c,e=np.roll([a,b],-1,axis=1)
        return np.count_nonzero(((b>p[1])!=(e>p[1]))&(p[0]<a+(p[1]-b)*(c-a)/(e-b+1e-14)))%2
    for tri in faces:
        row=[ids[orig[j][0]] for j in tri]
        point=plane[row].mean(0)
        zone=[i for i,line in enumerate(polys) if inside(point,line)]
        assert 0 in zone,(row,zone)
        if 1 in zone:pair(names[max(zone)],row)
        elif not inside(point,mirror[polys[1]]):result.append(('Face',row))
    # Original swept whisker rings, including the split on the midline and the last tip.
    rings=[0,1,3,5,7] if full else [0,2,5,7]
    for k in rings:
        row=[905+8*k+i for i in ([0,2,3,4,6] if full else [0,2,4])]
        if k:
            for a,b,c,e in zip(prev,np.roll(prev,-1),row,np.roll(row,-1)):
                pair('Moustache',[a,b,e])
                pair('Moustache',[a,e,c])
        prev=row
    for a,b in zip(row,np.roll(row,-1)):pair('Moustache',[a,b,977])
    f=old.copy()
    f[face]=-1
    for name in set(k for k,r in result):
        rows=[r for k,r in result if k==name]
        f[np.flatnonzero(tags==name)[:len(rows)]]=rows
    take=(f[:,0]>=0)&face
    assert set(rim(f[take]))==set(border)
    print(level,take.sum(),(f[:,0]>=0).sum(),flush=True)
    return f

for level in [1,2,3]:
    ref=q[f'b{level}']
    old=q[f'c{level}']
    checks=dict(centres=nearest(ref.mean(1)),b=nearest(q['audit']@ref),c=nearest(q['audit']@old))
    if level<3:
        f=patch(level)
        sel=(f[:,0]>=0)&face
        tri=q['v'][f[sel]]
        np.save(d/f'patch{level}.npy',f)
        checks.update(new=nearest(q['samples']@tri),d=nearest(q['audit']@tri))
    np.savez(d/f'nearest{level}.npz',**checks)
