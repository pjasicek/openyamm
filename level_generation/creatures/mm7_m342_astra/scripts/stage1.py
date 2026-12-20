import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from mesh import *
from check import topology,check_digits
from portrait import portrait
from dress import torso
from skirt import skirt,legs
from arms import arms,paths,digits
from finish import finish,comb,roll_roots
from detail import refine
from dagger import dagger
work=P/'work'
bpy.ops.wm.read_factory_settings(use_empty=True)
neck=portrait()
sections['head']=len(V)
left,right,waist=torso(neck)
legs(skirt(waist))
dagger()
arms(left,right)
ob=build()
me=ob.data
finish(me,work)
refine(me,work)
roll_roots(me)
finish(me,work,True)
comb(me)
angles=finish(me,work,True,True)
np.savez(work/'surface.npz',v=np.array(V),normals=np.array([[tuple(me.corner_normals[l].vector) for l in t.loops] for t in me.loop_triangles]),tri=[tuple(t.vertices) for t in me.loop_triangles],
         tags=[parts[t.polygon_index] for t in me.loop_triangles],sharp=sorted(creases))
(work/'sections.json').write_text(json.dumps(sections))
(work/'rings.json').write_text(json.dumps(paths))
stats=topology(me)
stats["dihedrals"]=angles
stats['welded_armhole_edges']=[len(left),len(right)]
for rim in [left,right]:
    for a,b in zip(rim,rim[1:]+rim[:1]):
        assert sorted(tag for f,tag in zip(F,parts) if a in f and b in f)==['Bodice','Skin']
stats["tips_after_cuts"]=check_digits(me,digits)
stats["digit_lengths_mm"]=[float(np.linalg.norm(np.diff([np.array(V)[r].mean(0) for r in path],axis=0),axis=1).sum()) for path in paths]
stats["shortest_edge_mm"]=min((me.vertices[a].co-me.vertices[b].co).length*1000 for a,b in (e.vertices for e in me.edges))
stats['min_triangle_mm2']=min(t.area*1e6 for t in me.loop_triangles)
stats['material_triangles']=dict(Counter(parts[t.polygon_index] for t in me.loop_triangles))
print(stats['material_triangles'])
stats['landmarks_mm']={k:list(V[i]) for k,i in marks.items()}
stats['landmark_vertices']=marks
(work/'mesh.json').write_text(json.dumps(stats,indent=2))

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
name=str(work/'mm7_m342_astra.blend')
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=name)
bpy.ops.wm.open_mainfile(filepath=name)
ob=bpy.context.active_object
assert len(bpy.data.objects)==1 and ob.name=='M342' and not ob.data.uv_layers
assert not bpy.data.armatures and not ob.modifiers and not ob.animation_data
assert len(ob.data.loop_triangles)==stats['triangles']
