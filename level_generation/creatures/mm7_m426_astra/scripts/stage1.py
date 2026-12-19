from pathlib import Path
import sys,json
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
from portrait import *
work=P/'work'
bpy.ops.wm.read_factory_settings(use_empty=True)
neck=portrait()

from check import topology,check_digits
head=len(V)
from body import *
sections['head']=head
left,right,waist=torso(neck)
skip=limbs(left,right)
gown(waist)
legs()
cloak()
# Drop only unused arm-band rings, keeping all index sets in sync.
def compact():
    old=V.copy()
    V.clear()
    idx={}
    for i,v in enumerate(old):
        if i not in skip:
            idx[i]=len(V)
            V.append(v)
    def remap(a):
        if isinstance(a,int):return idx[a]
        return [remap(k) for k in a if not isinstance(k,int) or k not in skip]
    for k,f in enumerate(F):F[k]=tuple(remap(f))
    es={tuple(remap(e)) for e in creases if skip.isdisjoint(e)}
    creases.clear()
    creases.update(es)
    for k in sections:sections[k]=remap(sections[k])
    arms.paths[:]=remap(arms.paths)
    arms.digits[:]=remap(arms.digits)
compact()
ornaments()
ob=build()
me=ob.data
seat(me)
finish(me,work)
round_roll()
build(ob)
me['angles']=json.dumps(finish(me,work,True))
seat(me,False)
me.update()
comb(me)
stats=topology(me)


stats['digit_branch_sizes']=check_digits(me,arms.digits)

def dump():
    stats.update(marks=marks,parts=dict(Counter(parts[t.polygon_index] for t in me.loop_triangles)),lengths=arms.lengths)
    (work/'mesh.json').write_text(json.dumps(stats,indent=2))
    sections.update(paths=arms.paths,base=list(arms.base),axes=[list(u) for u in (arms.across,arms.normal,arms.h)])
    (work/'sections.json').write_text(json.dumps(sections))
    np.savez(work/'surface.npz',v=np.array([v.co[:] for v in me.vertices])*1000,tri=[list(t.vertices) for t in me.loop_triangles],
        normals=np.array([c.vector[:] for c in me.corner_normals])[[list(t.loops) for t in me.loop_triangles]],
        tag=[parts[t.polygon_index] for t in me.loop_triangles],tone=[me.materials[t.material_index].diffuse_color[0] for t in me.loop_triangles])
dump()

import wand
wand.make(work)
bpy.context.preferences.filepaths.save_version=0
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.overlay.show_overlays=False
        space.shading.color_type='MATERIAL'
        space.shading.show_cavity=True
        space.region_3d.view_distance=2.65
        space.region_3d.view_location=(0,0,.88)
        space.region_3d.view_rotation=Vector((.4,-1,.04)).to_track_quat('Z','Y')
        space.region_3d.view_perspective='ORTHO'
assert not bpy.data.armatures and not me.uv_layers
bpy.ops.wm.save_as_mainfile(filepath=str(work/'m426_astra.blend'))
