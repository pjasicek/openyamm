"""Broad paired wings on a turned shaft. Staff is at grip centre, local Z up."""
from mesh import *
from pathlib import Path
import json
from mathutils.bvhtree import BVHTree

def make(work):
    start,first=len(V),len(F)
    prev=[]
    for z,r,tag in [(-104,7,'Knob'),(-99,16,'Knob'),(-90,19,'Knob'),(-79,15,'Knob'),
            (-76,11,'Bronze'),(-69,14,'Ring'),(-63,14,'Ring'),(-60,12,'Bronze'),
            (77,12,'Bronze'),(80,14,'Ring'),(86,14,'Ring'),(90,11,'Bronze'),
            (194,9,'Bronze'),(199,14,'Ring'),(207,14,'Ring'),(211,11,'Bronze'),
            (252,14,'Bronze'),(256,20,'Ring'),(265,21,'Ring'),(278,18,'Cup'),
            (299,12,'Cup'),(312,10,'Cup')]:
        row=ring(8,lambda a:(r*sin(a),r*cos(a),z))
        if z==278:
            roots=[]
            for j in (0,4):
                join(prev[j:j+2],row[j:j+2],tag)
                join([prev[j+3],prev[(j+4)%8]],[row[j+3],row[(j+4)%8]],tag)
                roots.append([prev[j+1],prev[j+2],prev[j+3],row[j+3],row[j+2],row[j+1]])
        elif prev:join(prev,row,tag,True)
        else:cap(row,tag)
        if tag in ('Ring','Cup'):sharp(prev,True)
        prev=row
    sharp(prev,True)
    seat=prev
    # A folded leading edge and a shallow raised rib along the outer cheek of each wing.
    for sign,prev in zip((1,-1),roots):
        if sign==1:prev=prev[2::-1]+prev[:2:-1]
        for x,z,w,b in [(25,285,5,16),(34,308,7,24),(42,322,13,29),(39,336,7,24),
                       (44,351,12,25),(43,367,6,15),(52,388,2.5,2.65)]:
            row=[]
            for u,v in [(-1,0),(-.74,-.73),(.32,-1),(.98,-.84),(.36,-.45),
                        (1,0),(.36,.45),(.98,.84),(.32,1),(-.74,.73)]:
                # The two ribs fan out to the side lobes. Only the leading ridge reaches the tip.
                scallop=abs(v)*(3.5 if z in (322,351) else -2 if z<367 else 0)
                row.append(xyz((sign*(x+w*u),v*b,z+scallop)))
            if prev:
                if len(prev)==6:
                    join(prev[4:]+prev[:4],row,'Wing',True)
                else:
                    join(prev,row,'Wing',True)
                    for k in (0,2,3,5,7,8):sharp([prev[k],row[k]])
            else:cap(row,'Wing')
            prev=row
        # Close the narrow end of each rib.
        for side in (-1,1):
            for a,b,c in [(0,1,4),(1,2,3),(1,3,4),(0,4,5)]:
                face('Wing',row[side*a],row[side*b],row[side*c])
    prev=seat
    for z,r in [(331,24.8),(353,23),(377,1.1),(378,.34)]:
        row=ring(8,lambda a:(r*sin(a),r*cos(a),z))
        if prev:join(prev,row,'Crystal',True)
        else:cap(row,'Crystal')
        sharp(row,True)
        prev=row
    cap(row,'Crystal')
    me=bpy.data.meshes.new('Nighon | Tulip wand')
    for v in V[start:]:
        if v.z>140:v.z+=40
    me.from_pydata([v/1000 for v in V[start:]],[],[[k-start for k in f] for f in F[first:]])
    ob=bpy.data.objects.new('Staff',me)
    coll=bpy.data.collections.new('Wand • local frame')
    bpy.context.scene.collection.children.link(coll)
    coll.objects.link(ob)
    for name,value in [('Knob',.53),('Ring',.5),('Bronze',.22),('Cup',.4),('Wing',.49),('Crystal',.29)]:
        m=bpy.data.materials.new(name)
        m.diffuse_color=(value,)*3+(1,)
        me.materials.append(m)
    for f,tag in zip(me.polygons,parts[first:]):
        f.use_smooth=tag!='Crystal'
        f.material_index=me.materials.find(tag)
    for e in me.edges:e.use_edge_sharp=tuple(k+start for k in e.key) in creases
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    bm.to_mesh(me)
    bm.free()
    me.update()
    me.calc_loop_triangles()
    tri=[list(t.vertices) for t in me.loop_triangles]
    tree=BVHTree.FromPolygons([v.co for v in me.vertices],tri,all_triangles=True)
    intersections=[(i,j) for i,j in tree.overlap(tree) if i<j and set(tri[i]).isdisjoint(tri[j])]
    print('wand',len(tri),'crossings',len(intersections))
    assert len(tri)<=700 and not intersections and min(t.area for t in me.loop_triangles)>1e-12
    np.savez(work/'wand.npz',v=np.array([v.co[:] for v in me.vertices])*1000,tri=tri,
        normals=np.array([c.vector[:] for c in me.corner_normals])[[list(t.loops) for t in me.loop_triangles]],
        tag=[parts[first+t.polygon_index] for t in me.loop_triangles],tone=[me.materials[t.material_index].diffuse_color[0] for t in me.loop_triangles])
    ob['crystal_center_m']=(0.,0.,.382)
    ob['grip_radius_m']=.012
    ob.hide_set(True)
    ob.hide_render=True
