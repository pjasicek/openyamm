"""Seat flexible layers on the underlying skin. All distances in millimetres."""
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np

def surface(v,t):
    return BVHTree.FromPolygons(v,t,all_triangles=True)

def samples(tri):
    verts=set()
    edges=set()
    for f in tri:
        verts.update(f)
        edges.update(tuple(sorted((i,j))) for i,j in zip(f,[f[1],f[2],f[0]]))
    return [(v,) for v in verts]+list(edges)+list(tri)

def seat(v,tri,base,gap,groups=None,rounds=6):
    # Project penetrations along the obstacle normal. Keep lining and outer cloth paired.
    rows=samples(tri)
    for it in range(rounds):
        shifts={}
        for row in rows:
            p=sum((v[i] for i in row),Vector())/len(row)
            point,n,idx,d=base.find_nearest(p,18)
            if point is None:continue
            h=gap(p) if callable(gap) else gap
            if (p-point).dot(n)<-d*.45:d=-d
            if d>=h: continue
            for i in row:
                if groups is not None and i not in groups:continue
                q=shifts.setdefault(i,Vector())
                q+=n*max(0,h-d-q.dot(n))
        if not shifts:break
        for i,q in shifts.items():
            if q.length>4:q=q.normalized()*4
            v[i]+=q*.84
            if groups is not None:
                for k in groups[i]:v[k]+=q*.84

def pairs(rows):
    return {i:[j] for a,b in zip(rows[1],rows[0]) for i,j in zip(a,b)}

def drape(me,sec,tags):
    v=[a.co*1000 for a in me.vertices]
    t=np.array([list(a.vertices) for a in me.loop_triangles])
    g=np.array([tags[f.polygon_index] for f in me.loop_triangles])
    cape=pairs(sec['Cloak'])
    hood=pairs(sec['Hood'])
    waves=np.array([i for m in sec['waves'] for row in m for i in row])
    skin=surface(v,t[(t.max(1)<np.min(sec['Hood']))])
    lining=t[(g=='Lining')&(t.min(1)>=min(cape))]
    lining=lining[np.array([min(v[i].z for i in row)>1220 for row in lining])]
    seat(v,lining,skin,4.8,cape,2)
    hair=t[np.isin(t,waves).all(1)]
    seat(v,hair,skin,2.1)
    inside=t[g=='Hood lining']
    seat(v,inside,skin,3,hood)
    
    for a,p in zip(me.vertices,v):a.co=p/1000
    me.update()
    me.calc_loop_triangles()
