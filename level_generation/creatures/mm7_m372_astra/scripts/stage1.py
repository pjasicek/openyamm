"""Blender master, followed by a readback check of the authored geometry."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from portrait import portrait
from gown import *
from sleeves import sleeves
from veil import veil
import fairing
from mathutils.bvhtree import BVHTree

bpy.ops.wm.read_factory_settings(use_empty=True)
neck=portrait()
veil()
left,right,waist=torso(neck)
legs(*skirt(waist))
belt()
sleeves(left,right)
sections['seam_rails']=[tube([V[k] for k in path],1.28,'Seam',3) for path in sections['seam_paths']]
ob=build()
me=ob.data
def triangles():
    me.calc_loop_triangles()
    t=np.array([list(f.vertices) for f in me.loop_triangles])
    g=np.array([parts[f.polygon_index] for f in me.loop_triangles])
    return t,g

t,g=triangles()
print('Triangles',len(t),Counter(g.tolist()))
v=np.array(V)
if 'finish' in sys.argv:
    from finish import fit,polish
    v=fit(np.load(work/'fair.npy'),t,g)
    # Freeze the diagonals through the curved areas before adjusting face angles.
    me.clear_geometry()
    me.from_pydata(v/1000,[],t)
    me.update()
    parts[:]=g.tolist()
    for f,name in zip(me.polygons,parts):
        f.use_smooth=True
        f.material_index=me.materials.find(name)
    for edge in me.edges:edge.use_edge_sharp=edge.key in creases
    me.update()
    assert np.array_equal(t,triangles()[0])
    polish(me)

def surface():
    me.calc_loop_triangles()
    return np.array([p.co[:] for p in me.vertices])*1000
v=surface()
colors=[me.materials[p.material_index].diffuse_color[0] for p in me.loop_triangles]
sharp_edges=np.array(sorted(creases))
np.savez(work/'surface.npz',v=v,tri=t,tag=g,normals=np.array([c.vector[:] for c in me.corner_normals])[
    [list(f.loops) for f in me.loop_triangles]],tone=colors,sharp=sharp_edges)
(work/'sections.json').write_text(json.dumps(sections))
stats={'marks':{k:i for k,i in marks.items() if isinstance(i,int)},'material_triangles':Counter(g.tolist())}
stats['beads']={k:i for k,i in marks.items() if isinstance(i,list)}
bm=bmesh.new()
bm.from_mesh(me)
stats.update(nonmanifold_edges=sum(not e.is_manifold for e in bm.edges),
    nonmanifold_vertices=sum(not p.is_manifold for p in bm.verts),
    inconsistent=sum(not e.is_contiguous for e in bm.edges),loose=sum(not p.link_edges for p in bm.verts),
    zero_area=sum(f.area<1e-12 for f in me.loop_triangles),vertices=len(v),triangles=len(t))
print({k:n for k,n in stats.items() if isinstance(n,int)})
if stats['nonmanifold_edges']:
    print('bad edges',[(list(e.verts[i].index for i in [0,1]), len(e.link_faces)) for e in bm.edges if not e.is_manifold][:30])
bm.free()
tree=BVHTree.FromPolygons(v,t,all_triangles=True)
hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(t[i]).isdisjoint(t[j])]
counts=Counter('/'.join(sorted((g[i],g[j]))) for i,j in hits)
stats['crossings']=counts
print('crossings',len(hits),counts)
np.save(work/'hits.npy',np.array(hits))
(work/'mesh.json').write_text(json.dumps(stats,indent=2))
if 'finish' in sys.argv:
    stats['hidden_flags']=sum(f.hide for f in me.polygons)
    # Centroid visibility from the outside, including directions under the skirt and up the cuffs.
    rays=[Vector((sqrt(1-z*z)*cos(a),sqrt(1-z*z)*sin(a),z))
          for a,z in [(k*2.39996323,(k+.5)/96-1) for k in range(192)]]
    hidden=Counter()
    for i,tri in enumerate(t):
        a,b,c=map(Vector,v[tri])
        n=(b-a).cross(c-a).normalized()
        p=(a+b+c)/3+.001*n
        if not any(tree.ray_cast(p,r)[0] is None for r in [n]+rays if r.dot(n)>0):
            hidden[g[i]]+=1
    stats['hidden_centroids']=hidden
    (work/'mesh.json').write_text(json.dumps(stats,indent=2))
    bpy.context.preferences.filepaths.save_version=0
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.shading.color_type='MATERIAL'
            space.shading.show_cavity=True
            space.region_3d.view_distance=2.5
            space.region_3d.view_location=(0,0,.83)
            space.region_3d.view_rotation=Vector((.4,-1,.04)).to_track_quat('Z','Y')
            space.region_3d.view_perspective='ORTHO'

    assert not me.uv_layers and not bpy.data.armatures
    bpy.ops.wm.save_as_mainfile(filepath=str(work/'mm7_m372_astra.blend'))
