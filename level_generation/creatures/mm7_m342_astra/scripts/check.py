from mesh import *

from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

def topology(me):
    bm=bmesh.new()
    bm.from_mesh(me)
    bm.normal_update()
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    unseen=set(bm.verts)
    shells=[]
    while unseen:
        stack=[unseen.pop()]
        group=set(stack)
        while stack:
            v=stack.pop()
            for e in v.link_edges:
                w=e.other_vert(v)
                if w in unseen:
                    unseen.remove(w)
                    group.add(w)
                    stack.append(w)
        shells.append(group)
    shells.sort(key=len,reverse=True)
    kd=KDTree(len(V))
    for v in bm.verts: kd.insert(v.co,v.index)
    kd.balance()
    mid={v.index for v in bm.verts if v.co.x==0}
    assert not any(len(kd.find_range(bm.verts[i].co,1e-8))>1 for i in mid)
    tris=[tuple(t.vertices) for t in me.loop_triangles]
    flipped=[t for t in me.loop_triangles if t.normal.dot(me.polygons[t.polygon_index].normal)<.35]
    if flipped:
        print('Foldbacks',len(flipped),[(parts[t.polygon_index],[tuple(round(u) for u in V[j]) for j in t.vertices]) for t in flipped[:10]])
    tree=BVHTree.FromPolygons([v.co for v in bm.verts],tris,all_triangles=True)
    crosses=[(a,b) for a,b in tree.overlap(tree) if a<b and set(tris[a]).isdisjoint(tris[b])]
    def point(a):
        return tuple(round(x) for x in V[a][:2])+(round(V[a].z),)
    if crosses:
        print('Crosses',Counter((parts[me.loop_triangles[a].polygon_index],parts[me.loop_triangles[b].polygon_index]) for a,b in crosses))
        for a,b in crosses[:5]:
            print('X',tris[a],tris[b],*[list(map(point,tris[t])) for t in (a,b)])
    bad=[e for e in bm.edges if not e.is_manifold]
    print("loose",[(v.index,point(v.index)) for v in bm.verts if not v.link_faces])
    if bad: print('Edges',[[point(v.index) for v in e.verts] for e in bad[:6]])
    # Each connected surface is closed. Test face centres against every other component by ray parity.
    # Use a fixed skew direction to avoid vertex/edge hits on the axis-aligned belt.
    inside=0
    volumes=[]
    directions=[Vector(v).normalized() for v in [(.359,.713,.515),(-.65,.23,.47),(.19,-.95,.40)]]
    for group in shells:
        ix={v.index for v in group}
        subset=[t for t in tris if t[0] in ix]
        if not subset: continue
        volumes.append(round(sum(bm.verts[a].co.cross(bm.verts[b].co).dot(bm.verts[c].co)
                                 for a,b,c in subset)/6,10))
        shell=BVHTree.FromPolygons([v.co for v in bm.verts],subset,all_triangles=True)
        lo=np.min([v.co[:] for v in group],0)
        hi=np.max([v.co[:] for v in group],0)
        for f in bm.faces:
            if f.verts[0].index in ix: continue
            c=np.asarray(f.calc_center_median())
            if np.any(c<lo) or np.any(c>hi):continue
            hits=0
            for direction in directions:
                origin=f.calc_center_median()
                hit=False
                while True:
                    loc=shell.ray_cast(origin,direction)[0]
                    if loc is None: break
                    origin=loc+direction*1e-6
                    hit=not hit
                hits+=hit
            hit=hits>=2
            if hit:
                print('Inside',parts[f.index],point(f.verts[0].index))
                inside+=1
    attachments={}
    for part in ('Hoop','Belt'):
        target='Ear' if part=='Hoop' else 'Belt'
        mount=[tuple(t.vertices) for t in me.loop_triangles if parts[t.polygon_index]==target]
        tree=BVHTree.FromPolygons([v.co for v in bm.verts],mount,all_triangles=True)
        if part=='Hoop':
            ids={k for f,tag in zip(F,parts) if tag=='Hoop' for k in f}
        else:
            ids=range(*sections['dagger'])
        gap=min(tree.find_nearest(bm.verts[k].co)[3] for k in ids)
        item=[t for t in tris if t[0] in ids]
        tree=BVHTree.FromPolygons([v.co for v in bm.verts],item,all_triangles=True)
        other=min(tree.find_nearest(bm.verts[k].co)[3] for k in set().union(*mount))
        attachments[part]=round(1000*min(gap,other),5)
    stats=dict(attachment_sample_mm=attachments,duplicate_triangles=len(tris)-len({tuple(sorted(t)) for t in tris}),
               steep_quad_splits=len(flipped),vertices=len(me.vertices),triangles=len(tris),quads=sum(len(f.vertices)==4 for f in me.polygons),
               polygons=len(me.polygons),height_m=round(max(v.co.z for v in bm.verts),6),
               floor_m=round(min(v.co.z for v in bm.verts),6),
               components=list(map(len,shells)),component_volumes_m3=volumes,connected=len(shells)==1,inside_faces=inside,nonmanifold_edges=len(bad),
               reversed_triangles=sum(t.normal.dot(me.polygons[t.polygon_index].normal)<0 for t in flipped),
               nonmanifold_vertices=sum(not v.is_manifold for v in bm.verts),
               loose=sum(not v.link_faces for v in bm.verts),inconsistent=sum(not e.is_contiguous for e in bm.edges),
               zero_area=sum(t.area<1e-12 for t in me.loop_triangles),self_intersections=len(crosses))
    print(stats)
    return stats

def check_digits(me,digits):
    # Cut the ten proximal rings. The ten fingertips must land on different closed-end branches.
    cuts={i for r,_ in digits for i in r}
    links=[set() for v in me.vertices]
    for e in me.edges:
        a,b=e.vertices
        if a not in cuts and b not in cuts:
            links[a].add(b)
            links[b].add(a)
    seen=set()
    sizes=[]
    for rim,end in digits:
        stack=[end[0]]
        component=set(stack)
        while stack:
            new=links[stack.pop()]-component
            stack.extend(new)
            component.update(new)
        assert component.isdisjoint(seen) and set(end)<=component and 24<=len(component)<=100
        sizes.append(len(component))
        seen.update(component)
    assert len(sizes)==10
    return sizes
