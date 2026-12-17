"""Rider rig v1, stage 'shots' (Blender, after 'pose'): review renders of the seated carry pose (Standing, 0 s) from
work/rider_rig_v1.blend, Workbench with vertex colours. Fingers are coloured per finger (thumb orange, index blue,
middle cyan, ring yellow, little magenta) so a finger through another shows.
  carry_*     the whole model: front (Maestro view 0), front three-quarter (view 1), right side (view 2), back
  handR_*     the right fist in its own frame: front (the curled fingers), back of the hand, palm side (fingertips and
              thumb), radial (thumb side, handle cut to the grip); scene cropped round the hand
  handL_*     the left hand on the saddle horn: front, top, outside, from the knuckles; cropped round the hand
  scimitar_*  the decimated prop flat-on and edge-on
Writes review/rider_v1/*.png. Args: none."""
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wr_common as W  # noqa: E402

OUT = W.p('review', 'rider_v1')
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=W.p('work', 'rider_rig_v1.blend'))
sc = W.setup_workbench(res=(1000, 1000))
rig = bpy.data.objects['MM9_Rig']
body = bpy.data.objects['Body']
sw = bpy.data.objects['Scimitar']
act = bpy.data.actions['Standing']
rig.animation_data.action = act
if hasattr(rig.animation_data, 'action_slot') and len(act.slots):
    rig.animation_data.action_slot = act.slots[0]
sc.frame_set(0)
bpy.context.view_layer.update()
me = body.data
nv = len(me.vertices)


def iattr(name):
    a = np.zeros(nv, int)
    me.attributes[name].data.foreach_get('value', a)
    return a


piece, group = iattr('piece'), iattr('group')
gi = {g.index: g.name for g in body.vertex_groups}
dom = np.array([max(((gi[g.group], g.weight) for g in v.groups if gi[g.group] != 'RIDER'), key=lambda t: t[1],
                    default=('', 0))[0] for v in me.vertices])
col = np.tile([0.45, 0.45, 0.48], (nv, 1))
col[group == 1] = (0.6, 0.55, 0.4)
col[group == 2] = (0.5, 0.33, 0.2)
col[(group == 2) & (piece == 2)] = (0.85, 0.3, 0.25)
rider = group == 3
col[rider] = (0.8, 0.7, 0.3)
col[rider & (piece == 4)] = (0.45, 0.7, 0.45)
col[rider & (piece == 0)] = (0.55, 0.4, 0.25)
FING = {'0': (1.0, 0.55, 0.1), '1': (0.25, 0.45, 1.0), '2': (0.2, 0.85, 0.95), '3': (0.95, 0.9, 0.2),
        '4': (0.9, 0.3, 0.9)}
for s in 'LR':
    for i, nm in enumerate(dom):
        if nm.startswith(f'B_{s}_Finger'):
            col[i] = FING[nm[len(f'B_{s}_Finger')]]
deps = bpy.context.evaluated_depsgraph_get()
pme = bpy.data.meshes.new_from_object(body.evaluated_get(deps))
posed = bpy.data.objects.new('Posed', pme)
sc.collection.objects.link(posed)
posed.matrix_world = body.matrix_world.copy()
W.set_vertex_colours(posed, 'shade', col)
body.hide_render = True
PV = np.array([v.co[:] for v in pme.vertices])
swV = np.array([v.co[:] for v in sw.data.vertices])
swM = np.array(sw.matrix_world)
W.set_vertex_colours(sw, 'shade', np.tile([0.92, 0.92, 0.95], (len(swV), 1)))


def crop_copy(src, keep, name):
    bm = bmesh.new()
    bm.from_mesh(src.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep[v.index]], context='VERTS')
    m2 = bpy.data.meshes.new(name)
    bm.to_mesh(m2)
    bm.free()
    ob = bpy.data.objects.new(name, m2)
    sc.collection.objects.link(ob)
    ob.matrix_world = src.matrix_world.copy()
    ca = m2.color_attributes
    if "shade" in ca:
        ca.active_color = ca["shade"]
        try:
            ca.render_color_index = list(ca).index(ca["shade"])
        except Exception:
            pass
    return ob


def shoot(name, pts, direction, up=(0, 0, 1), margin=1.15):
    cam = W.ortho_camera(pts, direction, up=up, margin=margin, res=(1000, 1000), name=name)
    W.render_to(os.path.join(OUT, name + '.png'), cam)
    W.remove_object(cam)
    print('SHOT', name)


def pb_head(nm):
    return np.array((rig.matrix_world @ rig.pose.bones[nm].head)[:])


def unit(v):
    return v / np.linalg.norm(v)


# ------------------------------------------------------------------ overview
sw_world = (np.c_[swV, np.ones(len(swV))] @ swM.T)[:, :3]
allp = np.vstack([PV[(PV[:, 2] > 1.0)], sw_world])
for nm, d in (('carry_front', (0, -1, 0.05)), ('carry_tq', (-0.64, -0.77, 0.15)), ('carry_right', (-1, 0, 0.05)),
              ('carry_back', (0, 1, 0.1))):
    shoot(nm, allp, d, margin=1.05)

# ------------------------------------------------------------------ right fist
posed.hide_render = True
sw.hide_render = True
wr = pb_head('B_R_Hand')
kn = np.mean([pb_head(f'B_R_Finger{i}') for i in range(1, 5)], 0)
h = unit(kn - wr)
a = pb_head('B_R_Finger1') - pb_head('B_R_Finger4')
a = unit(a - h * (a @ h))
n = unit(np.cross(a, h))
ctr = kn + n * 0.04
hand = crop_copy(posed, np.linalg.norm(PV - ctr, axis=1) < 0.30, 'cropR')
ys = swV[:, 1]
hilt = crop_copy(sw, ys < 0.45, 'hiltR')
grip = crop_copy(sw, (ys > -0.17) & (ys < 0.17), 'gripR')
gripR_pts = PV[np.linalg.norm(PV - ctr, axis=1) < 0.17]
grip.hide_render = True
for nm, d, up in (('handR_front', h, a), ('handR_back', -n, a), ('handR_palm', n, a)):
    shoot(nm, gripR_pts, d, up=up, margin=1.25)
hilt.hide_render = True
grip.hide_render = False
shoot('handR_radial', gripR_pts, a, up=h, margin=1.25)
for ob in (hand, hilt, grip):
    W.remove_object(ob)

# ------------------------------------------------------------------ left hand on the horn
wl = pb_head('B_L_Hand')
knl = np.mean([pb_head(f'B_L_Finger{i}') for i in range(1, 5)], 0)
hl = unit(knl - wl)
ctrl = knl + hl * 0.02
handl = crop_copy(posed, np.linalg.norm(PV - ctrl, axis=1) < 0.30, 'cropL')
ptsl = PV[np.linalg.norm(PV - ctrl, axis=1) < 0.17]
for nm, d, up in (('handL_front', (0, -1, 0.3), (0, 0, 1)), ('handL_top', (0, 0, 1), (0, 1, 0)),
                  ('handL_outside', (1, 0, 0.2), (0, 0, 1)), ('handL_knuckles', tuple(hl), (0, 0, 1)),
                  ('handL_inside', (-1, -0.3, 0.2), (0, 0, 1))):
    shoot(nm, ptsl, d, up=up, margin=1.25)
W.remove_object(handl)
# rider and horn only (no saddle, no wolf): the knuckles and the fingers under the horn
near = np.linalg.norm(PV - ctrl, axis=1) < 0.30
handl = crop_copy(posed, near & (rider | ((group == 2) & (piece == 2))), 'cropL2')
for nm, d, up in (('handL_knuckles_bare', tuple(hl), (0, 0, 1)), ('handL_under_bare', (0.2, -0.6, -1), (0, 1, 0)),
                  ('handL_front_bare', (0, -1, 0.1), (0, 0, 1))):
    shoot(nm, ptsl, d, up=up, margin=1.25)
W.remove_object(handl)

# ------------------------------------------------------------------ scimitar alone
sw.hide_render = False
X, Z = unit(swM[:3, 0]), unit(swM[:3, 2])
Y = unit(swM[:3, 1])
shoot('scimitar_profile', sw_world, Z, up=Y, margin=1.05)
shoot('scimitar_edge', sw_world, X, up=Y, margin=1.05)
lo = sw_world[(swV[:, 1] < 0.45)]
shoot('scimitar_hilt_profile', lo, Z, up=Y, margin=1.15)
shoot('scimitar_hilt_edge', lo, X, up=Y, margin=1.15)
print('SHOTS done')
