from pathlib import Path
import sys
import json
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from portrait import *

args=sys.argv[sys.argv.index('--')+1:]
work=P/'work/base'
work.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
from body import *
from cloth import *
from arms import digits,lengths,paths
neck=portrait()
sections['head']=len(V)
torso(neck)
edging()
hood()
locks()
cloak()
panel()
ob=build()
from fit import drape
drape(ob.data,sections,parts)
if 'raw' not in args:
    from detail import refine
    finish(ob.data,work)
    edging([v.normal.copy() for v in ob.data.vertices])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ob=build()
    finish(ob.data,work,True)
    ob.data['angles']=json.dumps(refine(ob.data,work))
else:
    from arms import measure
    for path in paths[:5]:measure(path)
    ob.data['angles']='{}'
polish(ob.data)
(work/'sections.json').write_text(json.dumps(sections))
from check import topology,check_digits
stats=topology(ob.data)
triangles=[tuple(sorted(t.vertices)) for t in ob.data.loop_triangles]
assert len(set(triangles))==len(triangles)
stats['material_triangles']=dict(Counter(parts[t.polygon_index] for t in ob.data.loop_triangles))
stats['digit_branch_sizes']=check_digits(ob.data,digits)
stats['landmarks_mm']={k:list(V[i]) for k,i in marks.items()}
stats['landmark_vertices']=marks
stats['finger_mm']=lengths
stats['finger_ratios']=[round(x/lengths[2],4) for x in lengths]
print('Fingers',lengths,stats['finger_ratios'])
(work/'mesh.json').write_text(json.dumps(stats,indent=2))
sc=bpy.context.scene
if 'raw' not in args or 'draft' in args:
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
    assert not ob.data.uv_layers and not bpy.data.armatures
    from arms import paths
    (work/'rings.json').write_text(json.dumps(paths))
    me=ob.data
    np.savez(work/'surface.npz',sharp=sorted(creases),normals=np.array([c.vector[:] for c in me.corner_normals])[[list(t.loops) for t in me.loop_triangles]],v=np.array(V)/1000,e=[e.key for e in me.edges],
             tri=[list(t.vertices) for t in me.loop_triangles],
             tag=[parts[t.polygon_index] for t in me.loop_triangles],
             tone=[me.materials[t.material_index].diffuse_color[0] for t in me.loop_triangles])
    bpy.ops.wm.save_as_mainfile(filepath=str(work/'dru1_astra.blend'))
