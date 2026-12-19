import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from head import *
from check import topology,check_digits
args=sys.argv[sys.argv.index('--')+1:]
work=P/'work'
tailor='tailor' in args
if tailor:
    work=work/'tailored'
    work.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
rim=helm()
neck=coif(rim)
from body import torso,legs
from arms import arms,paths,tips
left,right,waist=torso(neck)
legs(waist,tailor)
arms(left,right)
(work/'nails.json').write_text(json.dumps(list(tips.items())))
ob=build()
me=ob.data
angles=finish(me,work)
np.savez(work/'surface.npz',v=np.array(V),tri=[tuple(t.vertices) for t in me.loop_triangles],
         tags=[parts[t.polygon_index] for t in me.loop_triangles],sharp=sorted(creases))
(work/'rings.json').write_text(json.dumps(paths))
stats=topology(me)
stats["dihedrals"]=angles
stats["tips_after_cuts"]=check_digits(me,[(p[int(k%5!=0)],p[-1]) for k,p in enumerate(paths)])
stats["digit_lengths_mm"]=[float(np.linalg.norm(np.diff(np.array(V)[r].mean(1),axis=0),axis=1).sum()) for r in paths]
stats["shortest_edge_mm"]=min((me.vertices[a].co-me.vertices[b].co).length*1000 for a,b in (e.vertices for e in me.edges))
stats['min_triangle_mm2']=min(t.area*1e6 for t in me.loop_triangles)
stats['material_triangles']=dict(Counter(parts[t.polygon_index] for t in me.loop_triangles))
print(stats['material_triangles'])
stats['landmarks_mm']={k:list(V[i]) for k,i in marks.items()}
stats['landmark_vertices']=marks
(work/'mesh.json').write_text(json.dumps(stats,indent=2))

if tailor:
    assert all(not 650<V[i].z<1100 for tri in me.loop_triangles if parts[tri.polygon_index]=='Lining' for i in tri.vertices)
    assert not any(stats[k] for k in ['nonmanifold_edges','nonmanifold_vertices','reversed_triangles','loose',
                                      'inconsistent','zero_area','self_intersections','inside_faces'])
    assert all(not x['over_35'] for x in angles.values())
if not args or 'save' in args or tailor:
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
    name=str(work/'model.blend')
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=name)
    bpy.ops.wm.open_mainfile(filepath=name)
    ob=bpy.context.active_object
    assert len(bpy.data.objects)==1 and ob.name=='Guard' and not ob.data.uv_layers
    assert not bpy.data.armatures and not ob.modifiers and not ob.animation_data
    assert len(ob.data.loop_triangles)==stats['triangles']
if args and 'save' not in args and not tailor:
    from render import figures
    figures()
    if set(args)&{'trial','grip','open','stand'}:
        from study import study
        study()
