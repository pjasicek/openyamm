"""leadf_film.py: the lead's own film of a candidate, straight from the GLB, independent of the workers' boards.
blender -b --python leadf_film.py -- <body.glb> <out dir> <clip,clip|all> <step in 30 Hz frames> <views az:el,...> [held.glb node]
One sheet per clip and view: eight cells per row, 400 px high, camera fixed for the whole clip and fitted to it, dark floor at z = 0; prints the lowest point of every filmed frame.
Environment: FOCUS=<bone>:<metres> follows one bone (close-up), FRAMES=<a>-<b> only these frames."""
import bpy, math, os, sys
from pathlib import Path
from mathutils import Vector, Matrix
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; glb, out, clips, step, views = a[:5]; HELD = [('mm7_m398_sword_opus.glb', 'Sword'), ('mm7_m398_arrows_opus.glb', 'Arrows'), ('mm7_m398_arrows_flank_opus.glb', 'ArrowsFlank')]; out = Path(out); out.mkdir(parents=True, exist_ok=True); step = int(step)
views = [tuple(map(float, v.split(':'))) for v in views.split(',')]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30
bpy.ops.import_scene.gltf(filepath=glb); arm = next(o for o in S.objects if o.type == 'ARMATURE')
hidden = [o for o in S.objects if o.type == 'MESH' and (o.name.startswith('Icosphere') or any(k in o.name.upper() for k in ('LOD1', 'LOD2', 'LOD3', 'SHADOW')) or o.get('extras_lod', 0))]
for o in hidden: o.hide_render = True
body = [o for o in S.objects if o.type == 'MESH' and not o.hide_render]; print('MESHES', [o.name for o in body], 'hidden', [o.name for o in hidden])
for held in [(str(Path(__file__).resolve().parents[1] / 'work/export' / f), b) for f, b in HELD]:
    old = set(S.objects); bpy.ops.import_scene.gltf(filepath=held[0]); new = [o for o in S.objects if o not in old]; b = arm.pose.bones.get(held[1]); print('HELD', [o.name for o in new], b)
    for o in new:
        if o.parent is None and o.type != 'ARMATURE':
            e = bpy.data.objects.new('hold', None); S.collection.objects.link(e); c = e.constraints.new('COPY_TRANSFORMS'); c.target = arm; c.subtarget = held[1]
            r = bpy.data.objects.new('turn', None); S.collection.objects.link(r); r.parent = e; r.matrix_local = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))); m = o.matrix_world.copy(); o.parent = r; o.matrix_local = m
    body += [o for o in new if o.type == 'MESH' and not any(k in o.name.upper() for k in ('LOD1', 'LOD2', 'LOD3', 'SHADOW'))]
    for o in new:
        if o.type == 'MESH' and o not in body: o.hide_render = True
S.render.engine = 'BLENDER_WORKBENCH'; sh = S.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_backface_culling = True; S.display.render_aa = '8'; FOC = os.environ.get('FOCUS', '').split(':'); FR = os.environ.get('FRAMES', '').split('-')
for m in bpy.data.materials:
    n = next((x for x in (m.node_tree.nodes if m.node_tree else []) if x.type == 'BSDF_PRINCIPLED'), None)
    if n: m.diffuse_color = n.inputs[0].default_value[:]
w = bpy.data.worlds.new('w'); S.world = w; w.color = (.32, .36, .42); S.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; cam.data.type = 'ORTHO'
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -.0015)); fl = bpy.context.object; fm = bpy.data.materials.new('floor'); fm.diffuse_color = (.20, .23, .27, 1); fl.data.materials.append(fm)
H = 400; S.render.image_settings.file_format = 'PNG'
acts = {x.name.split('_' + arm.name)[0]: x for x in bpy.data.actions}; names = list(acts) if clips == 'all' else clips.split(','); arm.animation_data_create()
for t in arm.animation_data.nla_tracks: t.mute = True
def bounds():
    dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in body:
        e = o.evaluated_get(dg); m = e.to_mesh(); v = np.empty(len(m.vertices) * 3, 'f4'); m.vertices.foreach_get('co', v); M = np.array(e.matrix_world); P.append(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); e.to_mesh_clear()
    return np.concatenate(P)
for n in names:
    act = acts[n]; arm.animation_data.action = act
    if hasattr(arm.animation_data, 'action_slot') and act.slots: arm.animation_data.action_slot = act.slots[0]
    f0, f1 = map(float, FR) if len(FR) == 2 else act.frame_range; fr = list(np.arange(f0, f1 + .01, step)); pts, low = [], []
    for f in fr: S.frame_set(int(f), subframe=float(f % 1)); p = bounds(); pts.append(p[::7]); low.append(round(float(p[:, 2].min()) * 1000, 1))
    pts = np.concatenate(pts); print('CLIP', n, 'frames', f0, f1, 'lowest mm', min(low), max(low), low if min(low) < -3 or max(low) > 3 else '')
    for az, el in views:
        A, E = math.radians(az), math.radians(el); q = Vector((math.sin(A) * math.cos(E), -math.cos(A) * math.cos(E), math.sin(E))); cam.rotation_euler = q.to_track_quat('Z', 'Y').to_euler()
        R = np.array(cam.rotation_euler.to_matrix()); k = pts @ R; a0, a1 = k.min(0), k.max(0); w_, h_ = (a1 - a0)[:2] * 1.05; W = int(np.clip(H * w_ / h_, 200, 640)); S.render.resolution_x, S.render.resolution_y = W, H; cam.data.sensor_fit = 'VERTICAL'; cam.data.ortho_scale = float(max(h_, w_ * H / W)); cam.location = Vector(R @ np.array([(a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2, a1[2] + 8])); fl.hide_render = el < 1; cells = []
        for f in fr:
            S.frame_set(int(f), subframe=float(f % 1))
            if len(FOC) == 2: S.render.resolution_x = W = H; cam.data.ortho_scale = float(FOC[1]); cam.location = arm.matrix_world @ arm.pose.bones[FOC[0]].head + q * 8
            S.render.filepath = str(out / f'cell{os.getpid()}.png'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(S.render.filepath); px = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(px); bpy.data.images.remove(im); cells.append(px.reshape(H, W, 4))
        rows = -(-len(cells) // 8); sheet = np.ones((rows * H, 8 * W, 4), 'f4') * .1
        for i, x in enumerate(cells): r, cc = divmod(i, 8); sheet[(rows - 1 - r) * H:(rows - r) * H, cc * W:(cc + 1) * W] = x
        im = bpy.data.images.new('s', 8 * W, rows * H); im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = str(out / f'{n}_{int(az)}{"_" + FOC[0] if len(FOC) == 2 else ""}.png'); im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im); print('SHEET', out / f'{n}_{int(az)}.png', len(cells), 'cells')
