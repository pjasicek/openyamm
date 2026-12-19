import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from mesh import *
from check import topology,check_digits
from arms import arms,paths,tips,regions,wrists
args=sys.argv[sys.argv.index('--')+1:]
work=P/'work'
bpy.ops.wm.read_factory_settings(use_empty=True)
from head import head
neck=head()
head_end=len(F)
arms()
from legs import legs,stations
from body import torso,plates,panels,sash,sword
arm_end=len(F)
waist=legs()
leg_end=len(F)
torso(neck,waist)
plate_start=len(F)
plates()
plate_end=len(F)
panels()
panel_end=len(F)
sword()
sword_end=len(F)
gaps=sash()
ob=build()
me=ob.data
from skin import soften_face
skin=soften_face(ob)
if 'batch' in args:
    assert np.array_equal(np.load(work/'surface.npz')['v'],np.array(V))
else:
    stats=topology(me)
    stats["sash_mm"]=gaps
    stats["face_fairing"]=skin
    stats["tips_after_cuts"]=check_digits(me,[(p[int(k%5!=0)],p[-1]) for k,p in enumerate(paths)])
    stats["digit_lengths_mm"]=[float(np.linalg.norm(np.diff(np.array(V)[r].mean(1),axis=0),axis=1).sum()) for r in paths]
    stats['shortest_edge_mm']=min((me.vertices[a].co-me.vertices[b].co).length*1000 for a,b in (e.vertices for e in me.edges))
    stats['min_triangle_mm2']=min(t.area*1e6 for t in me.loop_triangles)
    stats['material_triangles']=dict(Counter(parts[t.polygon_index] for t in me.loop_triangles))
    start=0
    stats['part_triangles']={}
    for name,end in [('head',head_end),('arms',arm_end),('legs',leg_end),('torso',plate_start),
                     ('pauldrons',plate_end),('skirts',panel_end),('sword',sword_end),('sash',len(F))]:
        stats['part_triangles'][name]=sum(len(f)-2 for f in F[start:end])
        start=end
    assert sum(stats['part_triangles'].values())==stats['triangles']
    stats['landmarks_mm']={k:list(V[i]) for k,i in marks.items()}
    stats['landmark_vertices']=marks
    (work/'mesh.json').write_text(json.dumps(stats,indent=2))
    np.savez(work/'surface.npz',stations=stations,regions=regions,wrists=wrists,tips=list(tips.items()),
             v=np.array(V),tri=[tuple(t.vertices) for t in me.loop_triangles],
             tags=[parts[t.polygon_index] for t in me.loop_triangles],sharp=sorted(creases))
if 'save' in args:
    assert stats['triangles']<=12000
    assert not any(stats[k] for k in ['nonmanifold_edges','nonmanifold_vertices','reversed_triangles','loose',
                                      'inconsistent','zero_area','self_intersections','inside_faces'])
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
    name=str(work/'bind.blend')
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=name)
    bpy.ops.wm.open_mainfile(filepath=name)
    ob=bpy.context.active_object
    assert len(bpy.data.objects)==1 and ob.name=='FighterChain' and not ob.data.uv_layers
    assert not bpy.data.armatures and not ob.modifiers and not ob.animation_data
    assert len(ob.data.loop_triangles)==stats['triangles']

if set(args)&{'grey','portraits','figures','details','full'}:
    from render import figures
    figures(head_end,plate_start,plate_end)
if set(args)&{'pose','trial','grip','open','stand','full'}:
    from study import study
    study()
