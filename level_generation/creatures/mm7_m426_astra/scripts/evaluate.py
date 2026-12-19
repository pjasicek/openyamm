"""Reopen the saved master and evaluate real, disposable Blender armatures. Never save a rig."""
from pathlib import Path
import bpy,json,sys
import numpy as np
from collections import Counter
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
w=P/'work'
bpy.ops.wm.open_mainfile(filepath=str(w/'m426_astra.blend'))
scene=bpy.context.scene
ob=scene.objects['M426']
assert not ob.modifiers and not bpy.data.armatures and not ob.data.uv_layers
src=np.load(w/'surface.npz')
V,T,tag=src['v'],src['tri'],src['tag']
assert np.allclose([p.co[:] for p in ob.data.vertices],V*.001)
assert np.array_equal(T,[list(t.vertices) for t in ob.data.loop_triangles])
wand=np.load(w/'wand.npz')
staff=scene.objects['Staff']
assert not staff.modifiers and not staff.data.uv_layers
assert np.allclose([p.co[:] for p in staff.data.vertices],wand['v']*.001)
assert np.array_equal(wand['tri'],[list(t.vertices) for t in staff.data.loop_triangles])
def pose(ctrl):
    arm=bpy.data.armatures.new('Study')
    rig=bpy.data.objects.new('Study',arm)
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig
    bpy.ops.object.mode_set(mode='EDIT')
    for key,(_,_,a,b,R) in ctrl.items():
        bone=arm.edit_bones.new(key)
        bone.head=Vector(a)/1000
        bone.tail=bone.head+Vector((0,.024,0))
    bpy.ops.object.mode_set(mode='OBJECT')
    modifier=ob.modifiers.new('Trial','ARMATURE')
    modifier.object=rig
    for key,(ids,weights,a,b,R) in ctrl.items():
        group=ob.vertex_groups.new(name=key)
        if max(weights)==min(weights):group.add(ids,weights[0],'REPLACE')
        else:
            for i,f in zip(ids,weights):group.add([i],f,'REPLACE')
        rig.pose.bones[key].matrix=Matrix.Translation(Vector(b)/1000)@Matrix(R).to_4x4()
    bpy.context.view_layer.update()
    posed=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    q=np.array([p.co[:] for p in posed.data.vertices])*1000
    ob.modifiers.remove(modifier)
    ob.vertex_groups.clear()
    bpy.data.objects.remove(rig,do_unlink=True)
    bpy.data.armatures.remove(arm)
    return q
report={}
cases=json.loads((w/'controls.json').read_text())
for name,entry in cases.items():
    q=pose(entry['controls'])
    v,tri,labels=q,T,tag
    if 'wand' in entry:
        v=np.vstack((q,entry['wand']))
        tri=np.vstack((T,len(q)+wand['tri']))
        labels=np.r_[tag,wand['tag']]
    tree=BVHTree.FromPolygons(v.tolist(),tri.tolist(),all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(tri[i])&set(tri[j])]
    kinds=Counter(' / '.join(sorted([labels[i],labels[j]])) for i,j in hits)
    print(name,len(hits),dict(kinds),flush=True)
    report[name]=dict(intersections=len(hits),by_pair=dict(kinds))
    np.savez(w/(name+'.npz'),v=q,contacts=np.array(hits,dtype=int).reshape(-1,2))
(P/'review/contacts.json').write_text(json.dumps(report,indent=2))
