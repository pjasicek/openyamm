"""Clay views of sculpted parts: look.py <out.png> <s_a.npz,s_b.npz|file.blend> views=front,tq,left zoom=head size=.. at=x,y,z res=.. persp=<metres> only=A,B mirror=1
persp gives a camera at that distance instead of an orthographic one."""
import bpy, sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; out, src = a[:2]; kw = dict(x.split('=', 1) for x in a[2:]); P = Path(__file__).resolve().parents[1]
COL = {'Throat': (.02, .017, .015), 'Skull': (.62, .52, .36), 'Cheek': (.50, .40, .26), 'Jaw': (.62, .52, .36), 'Teeth': (.55, .44, .25), 'Bone': (.60, .50, .35), 'Hand': (.60, .50, .35), 'Neck': (.50, .41, .28), 'Blade': (.56, .46, .32), 'Sinew': (.14, .07, .04), 'Crown': (.55, .33, .06), 'Pearl': (.62, .60, .68), 'Trim': (.55, .33, .06), 'Belt': (.50, .29, .05), 'BeltIn': (.03, .025, .02), 'Knot': (.42, .24, .04), 'Plate': (.34, .34, .38), 'Tier': (.34, .34, .38), 'Strap': (.30, .30, .34), 'Wing': (.36, .36, .40), 'WingIn': (.10, .10, .12), 'Niche': (.02, .018, .02), 'Cuff': (.32, .33, .38), 'CuffIn': (.03, .03, .035), 'Plug': (.02, .017, .015), 'Coif': (.16, .15, .22), 'CoifIn': (.03, .028, .04), 'CoifEdge': (.10, .09, .14), 'Dome': (.13, .125, .17), 'Skirt': (.16, .15, .22), 'SkirtIn': (.03, .028, .04), 'SkirtEdge': (.10, .09, .14), 'Sleeve': (.16, .15, .22), 'SleeveIn': (.03, .028, .04), 'SleeveEdge': (.10, .09, .14), 'Leg': (.03, .025, .025), 'Shoe': (.20, .19, .19), 'Staff': (.5, .3, .05), 'Stave': (.5, .3, .05)}
if src.endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=str(Path(src).resolve())); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type in ('LIGHT', 'CAMERA')]
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); from io_ import obj
    for f in src.split(','):
        z = np.load(P / 'work' / f)
        for n in map(str, z['names']):
            if 'only' in kw and n.split('.')[0] not in kw['only'].split(','): continue
            for k in ((1, -1) if n.endswith('.L') and kw.get('mirror', '1') == '1' else (1,)):
                fs = [[int(i) for i in (r if k == 1 else r[::-1]) if i >= 0] for r in z[n + '_f']]; obj(n if k == 1 else n[:-1] + 'R', z[n + '_v'] * [k, 1, 1], fs, COL.get(n.split('.')[0], (.5, .5, .5)), kw.get('flat') is None)
sc = bpy.context.scene; ZO = {'body': ((0, 0, .97), 2.05), 'head': ((0, -.01, 1.72), .52), 'face': ((0, -.04, 1.66), .30), 'torso': ((0, 0, 1.25), .80), 'hand': ((.56, -.05, .90), .30), 'legs': ((0, 0, .5), 1.05), 'boot': ((.13, -.03, .20), .46), 'arm': ((.40, 0, 1.2), .75), 'waist': ((0, 0, .95), .62)}
c, size = ZO[kw.get('zoom', 'body')]; c = tuple(map(float, kw['at'].split(','))) if 'at' in kw else c; size = float(kw.get('size', size)); res = int(kw.get('res', 700)); per = kw.get('persp')
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = kw.get('light', 'STUDIO'); sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.curvature_ridge_factor = 1.2; sh.curvature_valley_factor = 1.6; sh.color_type = kw.get('color', 'MATERIAL'); sh.show_shadows = True; sh.shadow_intensity = .45; sc.display.light_direction = (-.45, .5, .74); sh.show_object_outline = False; sc.display.render_aa = '8'; sh.show_backface_culling = kw.get('cull') == '1'
if kw.get('light') == 'MATCAP': sh.studio_light = kw.get('cap', 'clay_brown.exr')
sc.view_settings.view_transform = 'Standard'; sc.world = sc.world or bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.16, .175, .19)
if kw.get('wire'):
    for o in list(bpy.data.objects):
        if o.type == 'MESH':
            w = o.copy(); w.data = o.data.copy(); sc.collection.objects.link(w); m = w.modifiers.new('w', 'WIREFRAME'); m.thickness = float(kw['wire']); m.use_replace = True; m.offset = 1; k = bpy.data.materials.new('w'); k.diffuse_color = (0, 0, 0, 1); w.data.materials.clear(); w.data.materials.append(k)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; sc.render.resolution_x = sc.render.resolution_y = res; D = float(per) if per else 5
if per: cam.data.angle = 2 * math.atan(size / 2 / D)
else: cam.data.type = 'ORTHO'; cam.data.ortho_scale = size
VIEW = {'front': (0, 0), 'back': (180, 0), 'left': (90, 0), 'right': (-90, 0), 'tq': (35, 5), 'tqr': (-35, 5), 'top': (20, 40), 'btq': (145, 5), 'btqr': (-145, 5), 'low': (-25, -20), 'eye': (15, 12)}; ims = []
for v in kw.get('views', 'front,tq,left,back').split(','):
    az, el = VIEW[v] if v in VIEW else (float(x) for x in v.split('/')); az, el = math.radians(az), math.radians(el); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam.location = Vector(c) + d * D; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_start = .02; sc.render.filepath = f'{out}.{len(ims)}.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath); px = np.empty(res * res * 4, 'f4'); im.pixels.foreach_get(px); ims.append(px.reshape(res, res, 4)); Path(sc.render.filepath).unlink()
n = int(kw.get('cols', len(ims))); rows = [np.concatenate(ims[i:i + n] + [np.zeros_like(ims[0])] * (n - len(ims[i:i + n])), 1) for i in range(0, len(ims), n)]; g = np.concatenate(rows[::-1], 0); g[..., 3] = 1; im = bpy.data.images.new('o', g.shape[1], g.shape[0]); im.pixels.foreach_set(g.ravel()); im.filepath_raw = str(Path(out).resolve()); im.file_format = 'PNG'; im.save(); print('LOOK', out)
