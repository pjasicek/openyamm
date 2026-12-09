"""Line C-02: the Pruner (kr_pruner.glb), a flying shear drone of the Gardeners (b01), built in Blender: the pilot of
Kore's rigid route (kr_shared/rigid.py). Run through `kr_shared/bl.sh kr_pruner_claude build_pruner.py <version>`.

Parts (metres, faces -Y, left is +X), one bone each, rigid:
  Hull        the barrel shell, the cowl over the eye, the brass eye rim and nose knob, the belly eyelet
  Eye         the cyan lens (its own material Pruner_Eye: flat emissive, not painted)
  Wing_L/_R   two swept leaf wings on the cowl
  Tail        the fin under the tail
  Arm         the shear mount under the nose, with its hub
  Blade_Upper, Blade_Lower   the secateur blades, crossing on the hub's axis (X)
Clips (24 fps): Fly 1.0 s (the rest loop: bob, wing flutter, tail and blade play), Attack 0.917 s (wind-up, lunge,
the blades snap shut at 0.5 s), Hit 0.5 s, Death 1.29 s (wings fold, it rolls onto its side and falls; on the floor
from 0.85 s), Dead (Death's last pose held 1 s). Floor rules from rigid.key_clips.

Writes work/<version>/: rigged.blend (the layout input), pruner_raw.glb, report.json, clay_<view>.png (the five
master views, grey clay with a cyan lens) and clips_<clip>.png (frames on a floor plane).
"""
import json
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import rigid as R  # noqa: E402

version = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'pruner_v1'
work = PROJECT / 'work' / version
work.mkdir(parents=True, exist_ok=True)
R.reset()

H0 = 0.48                                     # hull axis height (the floor pass sets the final lift)
EYE = Vector((0, -0.402, H0 + 0.01))
J = Vector((0, -0.24, H0 - 0.125))            # arm's top joint
P = Vector((0, -0.34, H0 - 0.25))             # the blades' pivot (axis X)
WING_ROOT = {'L': Vector((0.06, -0.10, H0 + 0.150)), 'R': Vector((-0.06, -0.10, H0 + 0.150))}
TAIL_ROOT = Vector((0, 0.33, H0 - 0.035))

parts = []

# Hull: barrel (revolved, slightly flattened), cowl shell over its front half, eye rim, nose knob, belly eyelet.
barrel = R.revolve('barrel', [(-0.40, 0.088), (-0.392, 0.118), (-0.37, 0.140), (-0.31, 0.156), (-0.18, 0.163),
                              (-0.04, 0.160), (0.10, 0.148), (0.22, 0.124), (0.32, 0.092), (0.40, 0.055),
                              (0.43, 0.0)], segments=16, zscale=0.9)
R.transform(barrel, R.Matrix.Translation((0, 0, H0)))
parts.append((barrel, 'Hull', 0))
cowl = R.revolve('cowl', [(-0.43, 0.135), (-0.40, 0.150), (-0.33, 0.170), (-0.20, 0.180), (-0.06, 0.177),
                          (0.04, 0.170), (0.08, 0.158)], segments=14, zscale=0.92,
                 arc=(math.radians(-15), math.radians(195)))
R.solidify(cowl, 0.014, offset=-1.0)
R.bevel(cowl, 0.004, 1)
R.transform(cowl, R.Matrix.Translation((0, 0, H0)))
parts.append((cowl, 'Hull', 0))
rim = R.torus('eye_rim', 0.064, 0.012, segments=14, ring=6)
R.transform(rim, R.Matrix.Translation(EYE + Vector((0, -0.002, 0))))
parts.append((rim, 'Hull', 0))
knob = R.sphere('nose_knob', 0.032, 10, 6)
R.transform(knob, R.Matrix.Translation((0, -0.425, H0 - 0.072)) @ R.Matrix.Diagonal((1, 0.8, 1, 1)))
parts.append((knob, 'Hull', 0))
eyelet = R.torus('eyelet', 0.030, 0.007, segments=12, ring=6)
# Seated 1.5 cm into the barrel (the detached-parts audit, 2026-12-05; layout_v1 got it by seat_eyelet.py).
R.transform(eyelet, R.Matrix.Translation((0, 0.06, H0 - 0.150)) @ R.rot('Z', 90))
parts.append((eyelet, 'Hull', 0))

# Eye: the lens, a flattened half-buried sphere in the front face.
lens = R.sphere('lens', 0.058, 12, 8)
R.transform(lens, R.Matrix.Translation(EYE) @ R.Matrix.Diagonal((1, 0.45, 1, 1)))
parts.append((lens, 'Eye', 1))

# Wings: leaf blades swept back 55 degrees and raised 25 from the cowl.
WING = [(u * 1.1, v * 1.15) for u, v in [(0.0, -0.018), (0.04, -0.026), (0.12, -0.030), (0.24, -0.026),
                                         (0.34, -0.014), (0.405, 0.0), (0.35, 0.030), (0.26, 0.050), (0.15, 0.058),
                                         (0.06, 0.045), (0.0, 0.022)]]
for side, sign in (('L', 1), ('R', -1)):
    sweep, raise_ = math.radians(55), math.radians(25)
    d = Vector((sign * math.cos(sweep) * math.cos(raise_), math.sin(sweep) * math.cos(raise_), math.sin(raise_)))
    up = Vector((0, 0, 1))
    n = (up - up.dot(d) * d).normalized()
    width = n.cross(d) if sign > 0 else d.cross(n)
    width = Vector((width.x, width.y, width.z))
    # leading edge (+v) forward: flip if the width axis points backwards
    if width.y > 0:
        width = -width
    wing = R.leaf(f'wing_{side}', WING, 0.012)
    R.bevel(wing, 0.003, 1)
    R.transform(wing, R.frame(WING_ROOT[side], d, width))
    parts.append((wing, f'Wing_{side}', 0))

# Tail fin: a leaf pointing back and down under the tail, in the body's plane.
tail = R.leaf('tail_fin', [(0.0, -0.03), (0.08, -0.042), (0.17, -0.032), (0.245, 0.0), (0.18, 0.026),
                           (0.09, 0.034), (0.0, 0.026)], 0.012)
R.bevel(tail, 0.003, 1)
td = Vector((0, math.cos(math.radians(40)), -math.sin(math.radians(40))))
R.transform(tail, R.frame(TAIL_ROOT, td, Vector((0, 0, 1)).cross(td).cross(td) * -1))
parts.append((tail, 'Tail', 0))

# Arm: a strut from the joint ball under the nose to the hub on the blades' axis.
strut_len = (P - J).length
strut = R.cylinder('strut', 0.022, 0.020, strut_len, 8)
axis = (P - J).normalized()
R.transform(strut, R.Matrix.Translation((J + P) / 2) @ axis.to_track_quat('Z', 'Y').to_matrix().to_4x4())
parts.append((strut, 'Arm', 0))
ball = R.sphere('joint', 0.034, 10, 6)
R.transform(ball, R.Matrix.Translation(J))
parts.append((ball, 'Arm', 0))
hub = R.cylinder('hub', 0.036, 0.036, 0.05, 10)
R.transform(hub, R.Matrix.Translation(P) @ R.rot('Y', 90))
parts.append((hub, 'Arm', 0))

# Blades: scimitars in the YZ plane from the pivot, a 40 degree V, the tips curving towards each other.
L_BLADE, K_BEND = 0.34, 0.8


def blade_outline():
    s_values = [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.29, 0.325]
    width = lambda s: 0.058 * (1 - (s / (L_BLADE + 0.01)) ** 1.3) + 0.004
    back = [(s, K_BEND * s * s - width(s) * 0.6) for s in s_values]
    inner = [(s, K_BEND * s * s + width(s) * 0.4) for s in s_values]
    tip = [(L_BLADE + 0.005, K_BEND * L_BLADE * L_BLADE + 0.012)]
    tang = [(-0.03, 0.022), (-0.042, 0.0), (-0.03, -0.024)]
    return back + tip + list(reversed(inner)) + tang


for name, degrees, x_offset in (('Blade_Upper', 12, 0.008), ('Blade_Lower', 52, -0.008)):
    a = math.radians(degrees)
    direction = Vector((0, -math.cos(a), -math.sin(a)))
    towards = Vector((0, math.sin(a), -math.cos(a))) if name == 'Blade_Upper' \
        else Vector((0, -math.sin(a), math.cos(a)))
    outline = blade_outline()
    blade = R.leaf(name.lower(), outline, 0.012)
    R.transform(blade, R.frame(P + Vector((x_offset, 0, 0)), direction, towards))
    parts.append((blade, name, 0))

BONES = {
    'Root': ((0, 0, 0), None),
    'Hull': ((0, 0, H0), 'Root'),
    'Eye': (tuple(EYE), 'Hull'),
    'Wing_L': (tuple(WING_ROOT['L']), 'Hull'),
    'Wing_R': (tuple(WING_ROOT['R']), 'Hull'),
    'Tail': (tuple(TAIL_ROOT), 'Hull'),
    'Arm': (tuple(J), 'Hull'),
    'Blade_Upper': (tuple(P), 'Arm'),
    'Blade_Lower': (tuple(P), 'Arm'),
}
rig, body = R.assemble('Pruner', parts, BONES, material_names=('Pruner_Body', 'Pruner_Eye'))
R.add_socket(rig, 'Socket_Eye', 'Eye', EYE + Vector((0, -0.03, 0)))


# ------------------------------------------------------------------------------------------------ clips
def pose(t, hull=(0, 0, 0), pitch=0.0, roll=0.0, flap=0.0, fold=0.0, tail=0.0, arm=0.0, open_=0.0):
    """Local motions from the parameters (degrees; hull translation in metres)."""
    out = {'Hull': R.about((0, 0, H0), R.rot('X', pitch) @ R.rot('Y', roll), hull)}
    for side, sign in (('L', 1), ('R', -1)):
        folded = R.rot('X', -25 * fold) @ R.rot('Z', sign * 35 * fold)
        out[f'Wing_{side}'] = R.about(WING_ROOT[side], R.rot('Y', -sign * flap) @ folded)
    out['Tail'] = R.about(TAIL_ROOT, R.rot('Z', tail))
    out['Arm'] = R.about(J, R.rot('X', arm))
    out['Blade_Upper'] = R.about(P, R.rot('X', -open_))
    out['Blade_Lower'] = R.about(P, R.rot('X', open_))
    return out


def fly(t):
    w = 2 * math.pi * t
    return pose(t, hull=(0, 0, 0.022 * math.sin(w)), pitch=2.5 * math.sin(w + 0.8), roll=1.8 * math.sin(w + 2.0),
                flap=16 * math.sin(4 * w), tail=6 * math.sin(w + 1.0), arm=4 * math.sin(w + 2.2),
                open_=4 * math.sin(2 * w))


def attack(t):
    k = R.keyed
    return pose(t, hull=(0, k(t, [(0, 0), (0.30, 0.06), (0.48, -0.17), (0.62, -0.15), (0.917, 0)]),
                         k(t, [(0, 0), (0.30, 0.03), (0.48, -0.035), (0.62, -0.03), (0.917, 0)])),
                pitch=k(t, [(0, 0), (0.30, -9), (0.48, 11), (0.62, 9), (0.917, 0)]),
                flap=22 * math.sin(2 * math.pi * 5 * t),
                tail=k(t, [(0, 0), (0.30, -8), (0.5, 6), (0.917, 0)]),
                arm=k(t, [(0, 0), (0.30, -6), (0.48, -20), (0.62, -16), (0.917, 0)]),
                open_=k(t, [(0, 0), (0.30, 17), (0.44, 19), (0.50, -21), (0.62, -21), (0.917, 0)]))


def hit(t):
    k = R.keyed
    return pose(t, hull=(0, k(t, [(0, 0), (0.12, 0.07), (0.5, 0)]), 0),
                pitch=k(t, [(0, 0), (0.12, -10), (0.5, 0)]), roll=k(t, [(0, 0), (0.12, 16), (0.30, -5), (0.5, 0)]),
                flap=8 * math.sin(2 * math.pi * 4 * t), open_=k(t, [(0, 0), (0.12, 12), (0.5, 0)]))


def death(t):
    k = R.keyed
    return pose(t, hull=(0, k(t, [(0, 0), (0.2, 0.05), (0.85, 0.12)]), k(t, [(0, 0), (0.2, 0.04), (0.6, -0.05)])),
                pitch=k(t, [(0, 0), (0.2, -12), (0.6, 14), (0.85, 8), (1.29, 6)]),
                roll=k(t, [(0, 0), (0.2, 25), (0.55, 70), (0.85, 88), (1.0, 93), (1.29, 90)]),
                flap=k(t, [(0, 16), (0.3, 8), (0.6, 0)]) * math.sin(2 * math.pi * 4 * t),
                fold=k(t, [(0, 0), (0.25, 0), (0.7, 1.0)]),
                tail=k(t, [(0, 0), (0.6, 14), (1.29, 10)]),
                arm=k(t, [(0, 0), (0.85, 12), (1.0, 16)]),
                open_=k(t, [(0, 0), (0.3, 10), (0.85, 26), (1.29, 24)]))


CLIPS = [
    {'name': 'Fly', 'seconds': 1.0, 'motion': fly, 'kind': 'living'},
    {'name': 'Attack', 'seconds': 22 / 24, 'motion': attack, 'kind': 'living'},
    {'name': 'Hit', 'seconds': 0.5, 'motion': hit, 'kind': 'living'},
    {'name': 'Death', 'seconds': 31 / 24, 'motion': death, 'kind': 'death', 'fall': 0.2, 'land': 0.85},
    {'name': 'Dead', 'seconds': 1.0, 'motion': death, 'kind': 'dead'},
]
reports, lift = R.key_clips(rig, body, CLIPS, fps=24, root='Root', living_rest='Fly')
triangles = len(body.data.polygons)
bpy.ops.wm.save_as_mainfile(filepath=str(work / 'rigged.blend'))
R.export_glb(work / 'pruner_raw.glb', rig)
socket = bpy.data.objects['Socket_Eye']
report = {'version': version, 'triangles': triangles, 'lift_m': round(lift, 4), 'clips': reports,
          'socket_eye_rest_m': [round(c, 4) for c in socket.matrix_world.translation],
          'bones': {name: list(BONES[name][0]) for name in BONES}}
(work / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
print('PRUNER', json.dumps(report))

# ------------------------------------------------------------------------------------------------ review renders
for track in rig.animation_data.nla_tracks:
    track.mute = True
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
report['socket_eye_rest_m'] = [round(c, 4) for c in bpy.data.objects['Socket_Eye'].matrix_world.translation]
(work / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
print('SOCKET_REST', report['socket_eye_rest_m'])
R.clay(body, glow=(0.37, 0.88, 0.90), glow_materials=('Pruner_Eye',))
bpy.context.scene.frame_set(0)
R.render_views(str(work / 'clay'))
# Clip frames on a floor plane, three-quarter view, Workbench.
bpy.ops.mesh.primitive_plane_add(size=1.6, location=(0, -0.1, 0))
floor = bpy.context.active_object
floor.name = 'review_floor'
for clip in CLIPS:
    action = bpy.data.actions[clip['name']]
    rig.animation_data.action = action
    if hasattr(rig.animation_data, 'action_slot') and action.slots:
        rig.animation_data.action_slot = action.slots[0]
    frames = int(round(clip['seconds'] * 24))
    picks = sorted({round(frames * i / 5) for i in range(6)})
    for f in picks:
        bpy.context.scene.frame_set(f)
        R.render_views(str(work / f"clip_{clip['name']}_{f:02d}"), views=('right',), size=(400, 400),
                       engine='WORKBENCH', centre=(0, -0.1, 0.38), radius=0.62, transparent=False)
print('RENDERS', work)
