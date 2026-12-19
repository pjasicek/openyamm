import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from head import *
from check import topology,check_digits
args=sys.argv[sys.argv.index('--')+1:]
work=P/'work'
if 'draft' in args:
    work=work/'draft'
    work.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
from body import torso,legs,throat,cape
from arms import arms,paths,tips
from gear import belt,staff
staff()
pole=build()
pole.name=pole.data.name='Staff'
pole.location=(-.72,0,1.165)
pole.select_set(False)
shaft=finish(pole.data,work)
pole_stats=topology(pole.data)
pole_stats.update(dihedrals=shaft,length_m=pole_stats['height_m']-pole_stats['floor_m'])
print('staff',pole_stats)
(work/'staff.json').write_text(json.dumps(pole_stats,indent=2))
V.clear()
F.clear()
parts.clear()
creases.clear()
neck=portrait()
end=len(V)
left,right,waist=torso(neck)
legs(waist)
belt()
start=len(V)
arms(left,right)
(work/"sections.json").write_text(json.dumps(dict(head=end,neck=throat,cape=cape,arms=start,armholes=[left,right])))
(work/'nails.json').write_text(json.dumps(list(tips.items())))
ob=build()
me=ob.data
angles={} if 'raw' in args else finish(me,work,settle=True)
# A longer curled tip on the left side of the beard.
V[328]+=Vector((0,.9,-2.5))
# The neck inclines a little forward in the full-length masters.
for k in range(end):
    V[k].y-=12
    me.vertices[k].co=V[k]/1000
for j,row in enumerate(throat[:-1]):
    for k in row:
        V[k].y-=[12,9,4][j]
        me.vertices[k].co=V[k]/1000
me.update()
me.calc_loop_triangles()
angles=finish(me,work)
comb(me)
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

if 'draft' not in args:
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
    name=str(work/'pmn2_astra.blend')
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=name)
    bpy.ops.wm.open_mainfile(filepath=name)
    ob=bpy.context.active_object
    assert len(bpy.data.objects)==2 and ob.name=='Mage' and not ob.data.uv_layers
    assert not bpy.data.armatures and not ob.modifiers and not ob.animation_data
    assert len(ob.data.loop_triangles)==stats['triangles']
