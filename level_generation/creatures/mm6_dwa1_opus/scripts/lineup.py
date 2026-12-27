"""Line-up with the two finished dwarves at game scale, front and three-quarter: lineup.py -> review/a_lineup.png. Reads installed GLBs, changes nothing."""
import bpy, math, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; A = P.parents[2] / 'assets_dev/worlds/mm7/models'; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; tops = []
LIST = [(P / 'work/clay.glb', 101.658), (A / 'mm7_m190.glb', 104.69), (A / 'mm7_m312.glb', 73.21)]
for r, turn in enumerate((0, -35)):
    for k, (path, sca) in enumerate(LIST):
        old, acts = set(bpy.data.objects), set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=str(path)); new = [o for o in bpy.data.objects if o not in old]; arm = next(o for o in new if o.type == 'ARMATURE'); st = next(a for a in bpy.data.actions if a not in acts and a.name.startswith('Standing'))
        for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
        arm.animation_data.action = st
        if hasattr(arm.animation_data, 'action_slot') and arm.animation_data.action_slot is None: arm.animation_data.action_slot = st.slots[0]
        sc.frame_set(1); e = bpy.data.objects.new('e', None); sc.collection.objects.link(e); e.scale = (sca / 100,) * 3; e.rotation_euler = (0, 0, math.radians(turn)); e.location = (k * 1.5, 0, -r * 1.8)
        for o in new:
            if o.parent is None: o.parent = e
            if o.type == 'MESH' and (any(x in o.name for x in ('LOD1', 'LOD2', 'LOD3', 'Shadow', 'shadow', 'Icosphere'))): o.hide_render = True
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); z = [(o.name, round(max((o.matrix_world @ v.co).z for v in o.evaluated_get(dg).data.vertices) + r * 1.8, 3)) for o in new if o.type == 'MESH' and not o.hide_render]
        if r == 0: print('LINE', path.name, z)
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (.62, .60, .57); sh.show_cavity = True; sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1); sc.view_settings.view_transform = 'Standard'; sc.display.render_aa = '8'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 4.6; cam.location = (1.5, -20, -.2); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.clip_end = 60; sc.render.resolution_x, sc.render.resolution_y = 1840, 1480; sc.render.filepath = str(P / 'review/a_lineup.png'); bpy.ops.render.render(write_still=True)
