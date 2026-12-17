"""Dump LOD0 vertices (rest pose): position, normal, uv, base-colour sample, dominant group and weight of Head/neck.
Usage: run_creature_blender.sh ... dump_head.py -- <glb> <out.npz>"""
import bpy, sys
import numpy as np

args = sys.argv[sys.argv.index('--') + 1:]
glb, out = args[0], args[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if arm.animation_data:
    arm.animation_data.action = None
for b in arm.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.data.name == 'Cleric.005')
me = body.data
n = len(me.vertices)
co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
nor = np.array([tuple(v.normal) for v in me.vertices])
uv = np.zeros((n, 2))
uvl = me.uv_layers.active.data
for p in me.polygons:
    for li in p.loop_indices:
        uv[me.loops[li].vertex_index] = uvl[li].uv
mat = body.active_material
img = next(nd.image for nd in mat.node_tree.nodes if nd.type == 'TEX_IMAGE' and 'basecolor' in nd.image.name)
w, h = img.size
px = np.array(img.pixels[:]).reshape(h, w, 4)
xi = np.clip((uv[:, 0] % 1.0) * w, 0, w - 1).astype(int)
yi = np.clip((uv[:, 1] % 1.0) * h, 0, h - 1).astype(int)
col = px[yi, xi, :3]
names = [g.name for g in body.vertex_groups]
dom = np.zeros(n, int); wh = np.zeros(n); wn = np.zeros(n)
hi = names.index('Head'); ni = names.index('neck')
hf = names.index('headfront') if 'headfront' in names else -1
for v in me.vertices:
    if v.groups:
        dom[v.index] = max(v.groups, key=lambda x: x.weight).group
    for g in v.groups:
        if g.group in (hi, hf):
            wh[v.index] += g.weight
        if g.group == ni:
            wn[v.index] = g.weight
tris = np.array([[me.loops[li].vertex_index for li in p.loop_indices] for p in me.polygons if len(p.loop_indices) == 3])
np.savez(out, co=co, nor=nor, uv=uv, col=col, dom=dom, wh=wh, wn=wn, names=np.array(names), tris=tris,
         img=(px[::2, ::2, :3] * 255).astype(np.uint8))
print('DUMPED', n, img.name, w, h)
