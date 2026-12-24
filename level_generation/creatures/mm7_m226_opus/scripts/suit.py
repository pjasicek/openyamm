"""Step 1b0: an even, closed skin around the body to cut the garments from. Pushing the body out 30 mm, remeshing and pulling it
back closes the navel, the crease of the seat and other hollows that cloth spans. Writes work/suit.blend ('Suit')."""
import bpy, bmesh
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/body.blend')); body = bpy.data.objects['Body']
def suit(name, OUT, VX, IT, TF):
    o = body.copy(); o.data = body.data.copy(); o.name = name; bpy.context.scene.collection.objects.link(o); o.vertex_groups.clear()
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(o.data); bm.free()
    bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    def app(kind, **k):
        m = o.modifiers.new('m', kind)
        for a, b in k.items(): setattr(m, a, b)
        bpy.ops.object.modifier_apply(modifier='m')
    app('DISPLACE', strength=OUT, mid_level=0); app('REMESH', mode='VOXEL', voxel_size=VX); app('SMOOTH', factor=.5, iterations=IT)
    app('DISPLACE', strength=-OUT + .004, mid_level=0); app('SMOOTH', factor=.5, iterations=IT // 2); app('REMESH', mode='VOXEL', voxel_size=VX); app('SMOOTH', factor=.5, iterations=IT // 2)
    r = bpy.ops.object.quadriflow_remesh(mode='FACES', target_faces=TF, use_mesh_symmetry=False, seed=1); print('quadriflow', r)
    me = o.data; e = np.array([(me.vertices[a].co - me.vertices[b].co).length for a, b in me.edge_keys]); print('SUIT', name, len(me.vertices), len(me.polygons), 'edge mm', (np.percentile(e, [5, 50, 95]) * 1000).round(1))
suit('Suit', .030, .010, 12, 9000)
suit('Legs', .007, .006, 8, 14000)      # breeches: 30 mm would close the gap between the thighs down to the middle of the thigh
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/suit.blend'))
