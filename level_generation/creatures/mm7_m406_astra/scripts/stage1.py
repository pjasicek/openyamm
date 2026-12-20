import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from head import *
from check import topology
work=P/'work'
bpy.ops.wm.read_factory_settings(use_empty=True)
inner,bound=hood()
helmet(inner)
headEnd=len(V)
sections=dict(bound=bound,head=headEnd)
from body import body
body(bound,sections)
ob=build()
me=ob.data
# Keep the accepted shoulder and cloth surface independent of the face smoothing solve.
prior=np.load(work/'s2'/'surface.npz')['v']
assert len(prior)==len(V)
lower={i for tag,f in zip(parts,F) if tag in {"Face","Lip","Beard","Nostril"} for i in f if prior[i,2]<1487}
for k in set(range(len(V)))-lower:
    V[k]=Vector(prior[k])
    me.vertices[k].co=V[k]/1000
me.update()
angles=finish(me,work,lower)
for panel in sections.get('panels',[]):
    for outer,inner in panel[1:]:
        for i,k in zip(outer,inner):
            v=V[i].copy()
            v.y-=4.2*np.sign(v.y)
            v.z+=.45
            V[k]=v
            me.vertices[k].co=v/1000
me.update()
me.calc_loop_triangles()
tri=list(me.loop_triangles)
tags=np.array([parts[t.polygon_index] for t in tri])
normals=np.array([c.vector[:] for c in me.corner_normals])[[a.loops[:] for a in tri]]
np.savez(work/'surface.npz',v=np.array(V),tri=[tuple(t.vertices) for t in tri],tags=tags,n=normals,
         color=np.array([list(bytes.fromhex(colors.get(t,'a8abb0'))) for t in tags]),steel=np.isin(tags,list(metal)))
(work/'sections.json').write_text(json.dumps(sections))
stats=topology(me)
stats["head_end"]=headEnd
stats["dihedrals"]=angles
stats["shortest_edge_mm"]=min((me.vertices[a].co-me.vertices[b].co).length*1000 for a,b in (e.vertices for e in me.edges))
stats['min_triangle_mm2']=min(t.area*1e6 for t in me.loop_triangles)
stats['material_triangles']=dict(Counter(parts[t.polygon_index] for t in me.loop_triangles))
print(stats['material_triangles'])
stats['landmarks_mm']={k:list(V[i]) for k,i in marks.items()}
stats['landmark_vertices']=marks
(work/'mesh.json').write_text(json.dumps(stats,indent=2))

assert not any(stats[k] for k in ['nonmanifold_edges','nonmanifold_vertices','reversed_triangles','loose',
                                  'inconsistent','zero_area','self_intersections','inside_faces'])
assert all(not x['over_35'] for x in angles.values())
assert stats['triangles']<=12000 and min(stats['component_volumes_m3'])>0
from mathutils import Quaternion
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        space=area.spaces.active
        space.overlay.show_overlays=False
        space.shading.color_type='MATERIAL'
        space.shading.show_cavity=True
        space.shading.cavity_type='BOTH'
        space.region_3d.view_distance=2.86
        space.region_3d.view_location=(0,0,.94)
        space.region_3d.view_rotation=Quaternion((0,0,1),-.42)@Quaternion((1,0,0),1.54)
        space.region_3d.view_perspective='ORTHO'
name=str(work/'m406_astra.blend')
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=name)
bpy.ops.wm.open_mainfile(filepath=name)
ob=bpy.context.active_object
assert len(bpy.data.objects)==1 and ob.name=='M406' and not ob.data.uv_layers
assert not bpy.data.armatures and not ob.modifiers and not ob.animation_data
assert len(ob.data.loop_triangles)==stats['triangles']
