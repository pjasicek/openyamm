"""Head-set input per tier (after rob_archpriest_claude/scripts/dump_head_ap.py): every triangle of the tier's faces at
rest (world, Blender space: front -y, up z) with its part and head flag, and per corner the smooth normal, the head
layout (HeadUV_AB for A and B, HeadUV_C for C) and the tier's body layout UV_<T>.
Head faces: tiers A and B the `head` attribute without C's helm (part 21); tier C the helm and face (part 21).
Args: <uv blend> <out dir>   (writes <out dir>/head_tris_<t>.npz for t in a, b, c)"""
import bpy, sys
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
TIERS = {'A': [1, 2, 19, 3, 4, 5, 6, 7, 9, 18, 20, 10], 'B': [1, 2, 19, 3, 5, 20, 14, 15, 16, 17],
         'C': [1, 5, 20, 21, 22, 23, 24]}
o = bpy.data.objects['Body']; me = o.data; rig = o.parent
if rig and rig.animation_data: rig.animation_data.action = None
if rig:
    for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
nf = len(me.polygons)
hd = np.zeros(nf, np.int32); me.attributes['head'].data.foreach_get('value', hd)
pt = np.zeros(nf, np.int32); me.attributes['part'].data.foreach_get('value', pt)
M = np.array(o.matrix_world); R = M[:3, :3]
co = np.array([tuple(v.co) for v in me.vertices]) @ R.T + M[:3, 3]
me.calc_loop_triangles() if hasattr(me, 'calc_loop_triangles') else None
vn = np.array([tuple(v.normal) for v in me.vertices]) @ R.T
vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
tri = np.array([list(p.vertices) for p in me.polygons]); loops = np.array([list(p.loop_indices) for p in me.polygons])


def uvs(name):
    d = np.zeros(len(me.loops) * 2); me.uv_layers[name].data.foreach_get('uv', d)
    return d.reshape(-1, 2)[loops]


for t, parts in TIERS.items():
    keep = np.isin(pt, parts)
    head = (pt == 21) if t == 'C' else ((hd > 0) & (pt != 21))
    np.savez_compressed(f'{a[1]}/head_tris_{t.lower()}.npz', p=co[tri][keep], n=vn[tri][keep],
                        hu=uvs('HeadUV_C' if t == 'C' else 'HeadUV_AB')[keep], bu=uvs(f'UV_{t}')[keep],
                        part=pt[keep], head=head[keep])
    print('HEADDUMP', t, int(keep.sum()), 'faces', int((head & keep).sum()), 'head')
