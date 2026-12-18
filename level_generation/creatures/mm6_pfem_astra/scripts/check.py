from mesh import *
from locks import hair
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
    assert not any(e.use_edge_sharp and set(e.vertices)<=mid for e in me.edges)
    nx=max(abs(c.vector.x) for l,c in zip(me.loops,me.corner_normals) if l.vertex_index in mid
           and V[l.vertex_index].z>1350 and V[l.vertex_index].y<65)
    assert nx<.001,nx
    errors=[kd.find(Vector((-v.co.x,v.co.y,v.co.z)))[2]*1000 for v in bm.verts]
    figure_max=max(errors[v.index] for v in bm.verts if not any(parts[f.index] in ('Belt','Brass') for f in v.link_faces))
    body_errors=[errors[v.index] for v in bm.verts if not any(parts[f.index]=='Braid' for f in v.link_faces)]
    body_max=max(errors[v.index] for v in bm.verts
                 if not any(parts[f.index] in ('Belt','Brass','Braid') for f in v.link_faces))
    tris=[tuple(t.vertices) for t in me.loop_triangles]
    flipped=[t for t in me.loop_triangles if t.normal.dot(me.polygons[t.polygon_index].normal)<.35]
    if flipped:
        print('Foldbacks',len(flipped),[(parts[t.polygon_index],[tuple(round(u) for u in V[j]) for j in t.vertices]) for t in flipped[:10]])
    tree=BVHTree.FromPolygons([v.co for v in bm.verts],tris,all_triangles=True)
    crosses=[(a,b) for a,b in tree.overlap(tree) if a<b and set(tris[a]).isdisjoint(tris[b])]
    def point(a):
        return tuple(round(x) for x in V[a][:2])+(round(1660-V[a].z),)
    if crosses:
        print('Crosses',Counter((parts[me.loop_triangles[a].polygon_index],parts[me.loop_triangles[b].polygon_index]) for a,b in crosses))
        for a,b in crosses[:12]:
            print('X',*[list(map(point,tris[t])) for t in (a,b)])
    bad=[e for e in bm.edges if not e.is_manifold]
    if bad: print('Edges',[[point(v.index) for v in e.verts] for e in bad[:6]])
    # Each connected surface is closed. Test face centres against every other component by ray parity.
    # Use a fixed skew direction to avoid vertex/edge hits on the axis-aligned belt.
    inside=buried=0
    volumes=[]
    directions=[Vector(v).normalized() for v in [(.359,.713,.515),(-.65,.23,.47),(.19,-.95,.40)]]
    for group in shells:
        ix={v.index for v in group}
        subset=[t for t in tris if t[0] in ix]
        if not subset: continue
        volumes.append(round(sum(bm.verts[a].co.cross(bm.verts[b].co).dot(bm.verts[c].co)
                                 for a,b,c in subset)/6,10))
        shell=BVHTree.FromPolygons([v.co for v in bm.verts],subset,all_triangles=True)
        for f in bm.faces:
            if f.verts[0].index in ix: continue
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
            if parts[f.index] in hair: buried+=hit
            elif hit:
                print('Inside',parts[f.index],point(f.verts[0].index))
                inside+=1
    cloth={'Sleeve','Chemise','Cuff','Bodice','Belt','Skirt','Lining','Hem upper','Hem lower','Strap','Shoe'}
    skin={'Skin','Arm','Hand','Calf','Foot','Neck','Face','Ear'}
    garment=BVHTree.FromPolygons([v.co for v in me.vertices],
                                 [tuple(f.vertices) for f in me.polygons if parts[f.index] in cloth])
    hits=[garment.ray_cast(f.center,f.normal)[3] for f in me.polygons if parts[f.index] in skin]
    stats=dict(midline_vertices=len(mid),midline_max_face_normal_x=nx,midline_duplicates=0,midline_sharp=0,vertices=len(me.vertices),triangles=len(tris),quads=sum(len(f.vertices)==4 for f in me.polygons),
               closest_skin_normal_hit_mm=round(min(x for x in hits if x is not None)*1000,3),
               polygons=len(me.polygons),height_m=round(max(v.co.z for v in bm.verts),6),
               floor_m=round(min(v.co.z for v in bm.verts),6),
               components=list(map(len,shells)),component_volumes_m3=volumes,connected=len(shells)==1,hair_inside=buried,inside_faces=inside,nonmanifold_edges=len(bad),
               reversed_triangles=sum(t.normal.dot(me.polygons[t.polygon_index].normal)<0 for t in flipped),
               nonmanifold_vertices=sum(not v.is_manifold for v in bm.verts),
               loose=sum(not v.link_faces for v in bm.verts),inconsistent=sum(not e.is_contiguous for e in bm.edges),
               zero_area=sum(t.area<1e-12 for t in me.loop_triangles),self_intersections=len(crosses),
               symmetry_p99_mm=round(float(np.percentile(errors,99)),6),symmetry_max_mm=round(max(errors),6),
               symmetry_max_off_belt_mm=round(figure_max,6),
               body_p99_mm=round(float(np.percentile(body_errors,99)),6),
               symmetry_max_off_belt_and_braid_mm=round(body_max,6))
    import json
    stats['dihedral']=json.loads(me['angles'])
    stats['open_hair_edges']=sum(not e.is_manifold and any(parts[f.index] in hair for f in e.link_faces) for e in bm.edges)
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
