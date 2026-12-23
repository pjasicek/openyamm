"""Film strip that follows the sword hand: hand_strip.py <glb> <out.png> <tier> clip [frames]. Rows: whole body front, whole body from his right, hand from the front, hand from his right, hand from above-behind."""
from pathlib import Path
src = (Path(__file__).with_name('view.py')).read_text(); head = src[:src.index("for spec in a[3:]:")]; exec(compile(head, 'view_head', 'exec'))
clip = a[3]; n = int(a[4]) if len(a) > 4 else 8; lo_, hi_ = (int(a[5]), int(a[6])) if len(a) > 6 else (0, None); S = 300; sc.render.resolution_x = sc.render.resolution_y = S; sc.cycles.samples = 6; sc.cycles.max_bounces = 2
act = next(x for x in bpy.data.actions if x.name == clip or x.name.startswith(clip + '_')); arm.animation_data.action = act
if hasattr(arm.animation_data, 'action_slot') and act.slots: arm.animation_data.action_slot = act.slots[0]
N = [str(x) for x in g['names']]; ha = N.index('B_R_Hand'); pe = N.index('B_Spine'); R_, p_ = c[clip + '|R'], c[clip + '|p']; F = np.unique(np.linspace(lo_, len(R_) - 1 if hi_ is None else hi_, n).round().astype(int)); rows = []
VIEWS = [('b', 0, 5, 2.2), ('b', -90, 5, 2.2), ('h', 0, 5, .62), ('h', -90, 5, .62)]
grid = np.zeros((len(VIEWS) * S, len(F) * S, 4), 'f4')
for k, f in enumerate(F):
    sc.frame_set(int(act.frame_range[0]) + int(f)); R, p = R_[f, sw], p_[f, sw]; cut.matrix_world.identity(); cut.data.vertices.foreach_set('co', (cv @ R.T + p).ravel().astype('f4')); cut.data.update()
    for r, (w_, az, el, size) in enumerate(VIEWS):
        e, z = math.radians(el), math.radians(az); q = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); at = Vector(p_[f, ha]) if w_ == 'h' else Vector((p_[f, pe][0], p_[f, pe][1], .98)); cam.location = at + q * 5; cam.rotation_euler = (-q).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = size
        cam.data.clip_start = 4.2 if w_ == 'h' and 0 else .1; sd = Vector((math.sin(z - .7), -math.cos(z - .7), 1.1)); sun.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out + '.tmp.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(S * S * 4, 'f4'); im.pixels.foreach_get(x); bpy.data.images.remove(im); y = (len(VIEWS) - 1 - r) * S; grid[y:y + S, k * S:(k + 1) * S] = x.reshape(S, S, 4)
grid[..., 3] = 1; im = bpy.data.images.new('o', grid.shape[1], grid.shape[0]); im.pixels.foreach_set(grid.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); print('STRIP', out, 'frames', F.tolist())
