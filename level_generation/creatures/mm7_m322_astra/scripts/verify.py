"""Reopen the model in a new Blender process. Check trial contacts independently with Blender BVHs."""
import json
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
W=Path(__file__).resolve().parents[1]/'work'
bpy.ops.wm.open_mainfile(filepath=str(W/'m322_astra.blend'),load_ui=False)
ob,=bpy.context.scene.objects
assert ob.type=='MESH' and ob.name=='Elf' and ob.animation_data is None
me=ob.data
assert not me.uv_layers and not ob.modifiers and not bpy.data.armatures and not bpy.data.actions
assert not ob.parent and ob.matrix_world.is_identity and not me.validate(verbose=True)
data=np.load(W/'surface.npz')
q=np.array([v.co[:] for v in me.vertices])*1000
error=abs(q-data['v']).max()
assert error<.0002,error
tri=np.array([t.vertices[:] for t in me.loop_triangles])
names=np.array([me.materials[t.material_index].name for t in me.loop_triangles])
assert np.array_equal(tri,data['tri']) and np.array_equal(names,data['tags'])
normals=np.array([n.vector[:] for n in me.corner_normals])
dn=abs(normals[np.array([t.loops[:] for t in me.loop_triangles])]-data['n']).max()
assert dn<.0002,dn
assert not any(e.use_edge_sharp and not any(q[k,0] for k in e.vertices) for e in me.edges)
assert len(np.unique(q.round(5),axis=0))==len(q)
trial=np.load(W/'trial.npz')
hand=BVHTree.FromPolygons(trial['q'].tolist(),trial['ht'].tolist(),all_triangles=True)
stick=BVHTree.FromPolygons(trial['pole'].tolist(),trial['pt'].tolist(),all_triangles=True)
assert not hand.overlap(stick)
ht=trial['ht']
assert not any(i<j and set(ht[i]).isdisjoint(ht[j]) for i,j in hand.overlap(hand))
result=dict(blender=bpy.app.version_string,object=ob.name,vertex_delta_mm=error,normal_delta=dn,
            topology_match=True,materials_match=True,uv_layers=0,armatures=0,actions=0,
            grip_staff_hits=0,grip_self_hits=0,staff_triangles=len(trial['pt']))
print(result)
(W/'verify.json').write_text(json.dumps(result,indent=2))
