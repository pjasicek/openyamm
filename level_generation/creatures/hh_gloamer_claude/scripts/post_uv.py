"""After the layout (work/uv.blend): dump the rest-pose triangles of the skinned mesh and of every attachment object
(UV, 3D position, dominant bone, material id; attachments get material id 100 + their index) to work/uv3d.npz, then
bake the short-range AO of the joined rest shapes (claude_shared/bake_creature_ao.py, reach 6 cm, 2K) into
textures/<stem>_ao_2k.png. The blend is not saved.
Args: -- <mesh> <rig> <stem> [attachment objects...]"""
import bpy, os, sys, runpy
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
MESH, RIG, STEM, ATT = a[0], a[1], a[2], a[3:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'uv.blend'))
rig = bpy.data.objects[RIG]; rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
U, X, B, M = [], [], [], []
bones = []
for oi, name in enumerate([MESH] + ATT):
    ob = bpy.data.objects[name]; me = ob.data
    names = [g.name for g in ob.vertex_groups]
    me.calc_loop_triangles(); uv = me.uv_layers.active.data
    for t in me.loop_triangles:
        U.append([tuple(uv[l].uv) for l in t.loops])
        X.append([tuple(ob.matrix_world @ me.vertices[v].co) for v in t.vertices])
        v0 = me.vertices[t.vertices[0]]
        if oi == 0 and v0.groups:
            bn = names[max(v0.groups, key=lambda g: g.weight).group]
        else:
            bn = name if oi else 'none'
        if bn not in bones: bones.append(bn)
        B.append(bones.index(bn))
        M.append(t.material_index if oi == 0 else 100 + oi - 1)
np.savez(os.path.join(HERE, 'work', 'uv3d.npz'), uv=np.array(U, np.float32), xyz=np.array(X, np.float32),
         part=np.zeros(len(U), np.int32), bone=np.array(B, np.int32), bones=np.array(bones), mpart=np.array(M, np.int32),
         materials=np.array([m.name for m in bpy.data.objects[MESH].data.materials]))
print('DUMPED', len(U), 'tris', len(bones), 'bones')
# AO on one joined copy (attachments occlude and receive)
objs = [bpy.data.objects[n] for n in [MESH] + ATT]
copies = []
for o in objs:
    c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c)
    c.modifiers.clear() if o.name != MESH else None
    copies.append(c)
for o in bpy.data.objects: o.select_set(o in copies)
bpy.context.view_layer.objects.active = copies[0]
# apply the armature at rest on the body copy, then join
for m in list(copies[0].modifiers):
    bpy.ops.object.modifier_apply(modifier=m.name)
copies[0].parent = None
bpy.ops.object.join()
copies[0].name = 'AOJoined'
sys.argv = ['blender', '--', 'AOJoined', os.path.join(HERE, 'textures', f'{STEM}_ao_2k.png'), '0.06', '2048']
runpy.run_path(os.path.join(os.path.dirname(HERE), 'claude_shared', 'bake_creature_ao.py'), run_name='__main__')
print('AO baked')
