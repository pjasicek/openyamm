"""G1 preview: Mixamo clips played on the Mixamo pack's brute character (Warrok), front and side, N frames per clip,
written as one PNG per clip into review/g1/. Args: -- <out_dir> <frames> <fbx>[:<label>] ..."""
import bpy, sys, os, math
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:]
out_dir, nfr, clips = args[0], int(args[1]), args[2:]
CHAR = '/home/pjasicek/github/OpenYAMM/anim_library/mixamo/characters/warrok_w_kurniawan.fbx'
os.makedirs(out_dir, exist_ok=True)
for item in clips:
    fbx, _, label = item.partition(':')
    label = label or os.path.splitext(os.path.basename(fbx))[0]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=CHAR)
    char = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.abspath(fbx))
    src = next(o for o in bpy.data.objects if o.type == 'ARMATURE' and o not in before | {char})
    act = src.animation_data.action
    for o in set(bpy.data.objects) - before:
        bpy.data.objects.remove(o, do_unlink=True)
    char.animation_data_create(); char.animation_data.action = act
    if getattr(act, 'slots', None) is not None and len(act.slots):
        char.animation_data.action_slot = act.slots[0]
    f0, f1 = (int(x) for x in act.frame_range)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'SINGLE'
    sc.render.resolution_x, sc.render.resolution_y = 320, 400; sc.render.film_transparent = False
    sc.world = bpy.data.worlds.new('w'); sc.world.color = (0.5, 0.5, 0.5)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    # size from the rest pose bounds
    sc.frame_set(f0); bpy.context.view_layer.update()
    pts = [m.matrix_world @ Vector(c) for m in meshes for c in m.bound_box]
    h = max(p.z for p in pts) - min(p.z for p in pts)
    cam.data.ortho_scale = h * 1.6
    frames = [round(f0 + (f1 - f0) * k / max(1, nfr - 1)) for k in range(nfr)]
    tiles = []
    for view, (dx, dy) in (('front', (0, -1)), ('side', (1, 0))):
        for f in frames:
            sc.frame_set(f); bpy.context.view_layer.update()
            hips = char.matrix_world @ char.pose.bones[next(b.name for b in char.pose.bones if b.name.endswith('Hips'))].head
            c = Vector((hips.x, hips.y, h * 0.5))
            cam.location = c + Vector((dx, dy, 0)) * h * 4
            cam.rotation_euler = (math.pi / 2, 0, math.atan2(dx, -dy))
            p = os.path.join(out_dir, f'_{view}_{f:04d}.png'); sc.render.filepath = p
            bpy.ops.render.render(write_still=True); tiles.append(p)
    # contact sheet with Blender's image API
    W, H = 320, 400
    sheet = bpy.data.images.new('sheet', W * nfr, H * 2)
    px = [0.0] * (W * nfr * H * 2 * 4)
    for i, p in enumerate(tiles):
        im = bpy.data.images.load(p); d = list(im.pixels)
        row = 1 - i // nfr; col = i % nfr
        for y in range(H):
            s = (y * W) * 4; t = ((row * H + y) * W * nfr + col * W) * 4
            px[t:t + W * 4] = d[s:s + W * 4]
        os.remove(p)
    sheet.pixels = px
    sheet.filepath_raw = os.path.join(out_dir, label.replace(' ', '_') + '.png'); sheet.file_format = 'PNG'; sheet.save()
    print('G1', label, 'frames', f0, f1, 'fps', sc.render.fps, '->', sheet.filepath_raw)
