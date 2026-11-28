"""Ganglion: Meshy Smart Topology mesh -> game size, reduction, rig, weights and procedural clips (30 fps).

Args: <meshy glb>. Writes work/ganglion_rig.blend (mesh 'Ganglion', armature 'Ganglion_Rig') and work/ganglion_rig.json.

Size: origin on the floor under the knot; the root tendrils on the floor; the knot spans about 1.45-2.80 m (centre
2.13 m); the nerve cords rise to 5.3-5.9 m so every cord top is inside the 512-unit node room's ceiling.
Rig: Root (roots, cord tops), Knot (pulse, shrivel; bands and spikes rigid on it), KnotLive / KnotDead (the glowing knot
and its dark copy added at export: a scale swap at death). Stalk and cords blend from Root into Knot near the knot.
"""
import json
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
from common import HERE, args, out, reset, import_glb, mesh_objects, components, verts, set_verts, tri_count

FPS = 30
HEIGHT = 5.3
KNOT = (1.65, 3.0)            # knot band at HEIGHT before the remap (measured)
REDUCE = 0.62

reset()
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
import_glb(args()[0])
obj = mesh_objects()[0]
for o in list(bpy.data.objects):
    if o is not obj:
        bpy.data.objects.remove(o)
obj.parent = None
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
obj.name = obj.data.name = 'Ganglion'
tris0 = tri_count(obj)
dec = obj.modifiers.new('Dec', 'DECIMATE')
dec.ratio = REDUCE
dec.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier='Dec')
co = verts(obj)
co = co * (HEIGHT / np.ptp(co[:, 2]))
co[:, 0] -= (co[:, 0].max() + co[:, 0].min()) / 2
co[:, 1] -= (co[:, 1].max() + co[:, 1].min()) / 2
co[:, 2] -= co[:, 2].min()
z = co[:, 2].copy()
a, b = KNOT
lo = a * 0.88
z2 = np.where(z < a, z * 0.88, np.where(z < b, lo + (z - a), lo + (b - a) + (z - b) * 1.35))
co[:, 2] = z2
knot_lo, knot_hi = lo, lo + (b - a)
set_verts(obj, co)
out('tris', tris0, '->', tri_count(obj), 'bounds', co.min(0).round(2), co.max(0).round(2), 'knot', round(knot_lo, 2),
    round(knot_hi, 2))
comps = components(obj)
info_c = []
for i, c in enumerate(comps):
    p = co[c]
    ext = np.ptp(p[:, :2], axis=0).max()
    info_c.append((i, len(c), p.mean(0).round(2).tolist(), round(float(ext), 2)))
out('components', info_c[:20])
# The knot sphere: the component centred in the knot band with the widest horizontal extent whose vertical extent is
# inside the band (the cords component reaches far above it).
best = None
for i, c in enumerate(comps):
    p = co[c]
    if knot_lo - 0.2 < p[:, 2].min() and p[:, 2].max() < knot_hi + 0.45:
        ext = np.ptp(p[:, :2], axis=0).max()
        if ext > 1.0 and (best is None or ext > best[1]):
            best = (i, ext)
knot_piece = comps[best[0]]
kp = co[knot_piece]
K = Vector(((kp[:, 0].max() + kp[:, 0].min()) / 2, (kp[:, 1].max() + kp[:, 1].min()) / 2,
            (kp[:, 2].max() + kp[:, 2].min()) / 2))
out('knot piece', best[0], len(knot_piece), 'centre', tuple(round(v, 2) for v in K), 'width', round(best[1], 2))

arm = bpy.data.armatures.new('Ganglion_Rig')
rig = bpy.data.objects.new('Ganglion_Rig', arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.edit_bones


def bone(name, head, tail, parent=None):
    e = eb.new(name)
    e.head, e.tail = Vector(head), Vector(tail)
    if parent:
        e.parent = eb[parent]
    return e


bone('Root', (0, 0, 0), (0, 0, 0.5))
bone('Knot', K, K + Vector((0, 0, 0.6)), 'Root')
bone('KnotLive', K, K + Vector((0, 0, 0.4)), 'Knot')
bone('KnotDead', K, K + Vector((0, 0, 0.4)), 'Knot')
bpy.ops.object.mode_set(mode='OBJECT')
names = [x.name for x in arm.bones]
col = {n: i for i, n in enumerate(names)}
W = np.zeros((len(co), len(names)))


def smooth(x, a0, b0):
    t = np.clip((x - a0) / (b0 - a0), 0, 1)
    return t * t * (3 - 2 * t)


in_knot = np.zeros(len(co), bool)
in_knot[knot_piece] = True
main = comps[0]
for ci, c in enumerate(comps):
    p = co[c]
    if ci == best[0]:
        W[c, col['KnotLive']] = 1
    elif p[:, 2].min() > knot_lo - 0.25 and p[:, 2].max() < knot_hi + 0.35:
        W[c, col['Knot']] = 1          # chitin bands and spikes on the knot
    else:
        zz = p[:, 2]
        k = smooth(zz, 0.35, knot_lo + 0.15) * (1 - smooth(zz, knot_hi - 0.05, knot_hi + 1.6))
        W[c, col['Knot']] = k
        W[c, col['Root']] = 1 - k
W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
for n in names:
    obj.vertex_groups.new(name=n)
for j, n in enumerate(names):
    vg = obj.vertex_groups[n]
    for v in np.nonzero(W[:, j] > 1e-4)[0]:
        vg.add([int(v)], float(W[v, j]), 'REPLACE')
mod = obj.modifiers.new('Armature', 'ARMATURE')
mod.object = rig
obj.parent = rig
out('weights', {n: int((W[:, col[n]] > 0.5).sum()) for n in names})
np.save(os.path.join(HERE, 'work', 'ganglion_knot_piece.npy'), knot_piece)

pb = rig.pose.bones


def ss(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def keyed(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = ss((t - t0) / (t1 - t0))
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def pulse(t, period):
    ph = t % period
    return math.exp(-((ph - 0.15) / 0.09) ** 2) + 0.6 * math.exp(-((ph - 0.42) / 0.09) ** 2)


def pose(sx=1.0, sz=1.0, rx=0.0, ry=0.0, dz=0.0, glow=1.0):
    for x in pb:
        x.rotation_mode = 'QUATERNION'
        x.matrix_basis = Matrix.Identity(4)
    # Knot bone points up (local Y = world Z): local x/z scale is the horizontal width, y the height.
    rot = (Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(ry, 4, 'Z'))
    pb['Knot'].matrix_basis = Matrix.Translation((0, dz, 0)) @ rot @ Matrix.Diagonal((sx, sz, sx, 1))
    g, h = max(glow, 0.001), max(1 - glow, 0.001)
    pb['KnotLive'].matrix_basis = Matrix.Diagonal((g, g, g, 1))
    pb['KnotDead'].matrix_basis = Matrix.Diagonal((h, h, h, 1))


report = {}


def key_action(name, seconds, fn, loop=False):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    rig.animation_data_create()
    rig.animation_data.action = act
    frames = int(round(seconds * FPS))
    for f in range(frames + 1):
        t = 0.0 if (loop and f == frames) else f / FPS
        fn(t)
        for x in pb:
            x.keyframe_insert('location', frame=f)
            x.keyframe_insert('rotation_quaternion', frame=f)
            x.keyframe_insert('scale', frame=f)
    report[name] = frames / FPS
    rig.animation_data.action = None


def standing(t):
    p = pulse(t, 1.5)
    pose(sx=1 + 0.06 * p, sz=1 + 0.04 * p, rx=0.015 * math.sin(2 * math.pi * t / 3.0),
         ry=0.02 * math.sin(2 * math.pi * t / 1.5))


def fidget(t):
    shiver = math.sin(2 * math.pi * 9 * t) * keyed([(0, 0), (0.3, 1), (1.5, 1), (2.0, 0), (2.4, 0)], t)
    p = pulse(t, 1.2)
    pose(sx=1 + 0.07 * p, sz=1 + 0.05 * p, rx=0.03 * shiver, ry=0.05 * shiver)


def hit(t):
    k = keyed([(0, 0), (0.1, 1), (0.7, 0)], t)
    pose(sx=1 - 0.08 * k, sz=1 + 0.05 * k, rx=-0.07 * k, ry=0.04 * k, dz=0.03 * k)


def death_state(t):
    spasm = keyed([(0, 0), (0.12, 1), (0.5, 0)], t) * math.sin(2 * math.pi * 7 * t)
    shrink = keyed([(0, 0), (0.35, 0), (2.1, 1), (2.6, 1)], t)
    glow = keyed([(0, 1), (0.55, 1), (0.62, 0), (2.6, 0)], t)
    return dict(sx=1 - 0.3 * shrink + 0.05 * spasm, sz=1 - 0.24 * shrink, rx=0.04 * spasm + 0.06 * shrink,
                ry=0.05 * spasm, dz=-0.18 * shrink, glow=glow)


key_action('Standing', 3.0, standing, loop=True)
key_action('Fidget', 2.4, fidget)
key_action('Hit', 0.7, hit)
key_action('Death', 2.6, lambda t: pose(**death_state(t)))
key_action('Dead', 1.0, lambda t: pose(**death_state(2.6)))
for x in pb:
    x.matrix_basis = Matrix.Identity(4)
rig.animation_data.action = bpy.data.actions['Standing']
bpy.context.scene.render.fps = FPS
json.dump({'knot_centre': list(K), 'knot_band': [knot_lo, knot_hi], 'clips': report, 'tris': tri_count(obj),
           'bounds': [co.min(0).tolist(), co.max(0).tolist()]},
          open(os.path.join(HERE, 'work', 'ganglion_rig.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'ganglion_rig.blend'))
out('saved work/ganglion_rig.blend', report)
for o in bpy.data.objects:
    o.select_set(o in (obj, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, 'work', 'ganglion_preview.glb'), use_selection=True,
                          export_format='GLB', export_yup=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_force_sampling=True, export_frame_step=1,
                          export_skins=True, export_all_influences=False, export_materials='NONE',
                          export_reset_pose_bones=True, export_anim_slide_to_zero=True)
out('preview exported')
