"""G1 preview: candidate Mixamo clips played on the Mixamo brute character (warrok, a hunched heavy like ours),
8 frames per clip from the party's three-quarter front view (camera facing the character). Writes
<out>/<clip>.png strips. Args: -- <out dir> <fbx>..."""
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
out, files = a[0], a[1:]
CHAR = '/home/pjasicek/github/OpenYAMM/anim_library/mixamo/characters/warrok_w_kurniawan.fbx'
os.makedirs(out, exist_ok=True)
from PIL import Image
for f in files:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=CHAR)
    char = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=f)
    clipArm = next(o for o in bpy.data.objects if o.type == 'ARMATURE' and o not in before)
    act = clipArm.animation_data.action
    if char.animation_data is None:
        char.animation_data_create()
    char.animation_data.action = act
    if hasattr(char.animation_data, 'action_slot') and act.slots:
        char.animation_data.action_slot = act.slots[0]
    for o in list(bpy.data.objects):
        if o == clipArm or (o.parent == clipArm):
            bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'STUDIO'; sc.display.shading.show_cavity = True
    sc.display.shading.background_type = 'VIEWPORT'; sc.display.shading.background_color = (0.82, 0.82, 0.8)
    sc.render.resolution_x, sc.render.resolution_y = 360, 420
    f0, f1 = [int(round(x)) for x in act.frame_range]
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.6
    # character faces +Y? find facing from the head bone vs hips at rest
    ang = math.radians(25)
    tiles = []
    for k in range(8):
        fr = f0 + round((f1 - f0) * k / 7)
        sc.frame_set(fr)
        hips = char.matrix_world @ char.pose.bones['mixamorig:Hips'].head
        d = 6.0
        cam.location = (hips.x + math.sin(ang) * d, hips.y + math.cos(ang) * d * 1.0, 1.0)
        cam.rotation_euler = (math.radians(90), 0, math.radians(180) - ang)
        sc.camera = cam
        p = os.path.join(out, f'_t{k}.png'); sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        tiles.append((Image.open(p).convert('RGB'), fr))
    W = Image.new('RGB', (360 * 8, 420), 'white')
    from PIL import ImageDraw
    for k, (im, fr) in enumerate(tiles):
        ImageDraw.Draw(im).text((6, 6), f'{(fr - f0) / sc.render.fps:.2f}s', fill=(0, 0, 0))
        W.paste(im, (360 * k, 0))
    W.save(os.path.join(out, os.path.splitext(os.path.basename(f))[0].replace(' ', '_') + '.png'))
    print('G1', f, f0, f1)
