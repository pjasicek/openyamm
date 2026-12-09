"""Line C-20: the Decanting Bank (kr_decanting_bank_actor.glb), a prop-actor (rows 12350-12359 on Firstleaf, 12510-12521
on Lastleaf; 152 x 260, on the ground), built in Blender on Kore's rigid route (kr_shared/rigid.py, the Hung Hive's
prop-actor template). Run through `kr_shared/bl.sh kr_decanting_bank_actor_claude build_bank.py <version>`.

The look is b02's bank (`source/concept_crop.png`): a ceramic cabinet with six domed glass windows in two rows of
three, a young creature in each, cyan side lights and a cyan eye between the rows, bronze trims, a plinth with two
arches; p04's opening lid (`source/p04_crop.png`) for the Decant. Model units: 1.0 = 260 game units (binding scale 260),
1.20 wide (312: the row's radius 152 each side), 0.56 deep, faces -Y.

Bones (rigid, one per part; 8 with Root): Root, Body (the cabinet, the plinth, the frames, the niche plates, the eye,
the lights, the top pipe), Lid_1..6 (each window's glass dome, hinged at its foot: it swings down and out like p04's hatch; bank_v1 hinged
them at the top, so the open lids stood up like caps).
Materials: Bank_Body (painted) and Bank_Eye (the eye and the four side lights: emissive cyan, not painted).
Sockets: Socket_Tag (the bronze plaque under the lower row: lane P's fault tag hangs there), Socket_Eye.
Clips (24 fps): Standing 3.0 s (a faint hum, the lids settle), Decant 2.5 s (the six lids drop open from 0.15 s, lie
open 0.7-1.75 s, close by 2.5 s: lane W's script clip `decant`), Hit 0.5 s (a jolt, the lids rattle), Death 1.292 s (the
lids burst open and hang askew, the cabinet cracks forward and settles), Dead (Death's last pose held 1 s).
Writes work/<version>/: rigged.blend, bank_raw.glb, report.json, clay_<view>.png, clip_<clip>_<frame>_right.png.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import rigid as R  # noqa: E402

version = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'bank_v1'
work = PROJECT / 'work' / version
work.mkdir(parents=True, exist_ok=True)
R.reset()

FRONT = -0.24                                 # the cabinet's front face (y)
WINDOWS = [Vector((x, FRONT, z)) for z in (0.68, 0.36) for x in (-0.36, 0.0, 0.36)]
WIN_R = 0.135
HINGES = [w + Vector((0, -0.012, -WIN_R * 1.12)) for w in WINDOWS]   # bank_v2: hinged at the foot (p04)
EYE = Vector((0, FRONT - 0.064, 0.52))      # bank_v3: proud of the shelf on a round boss (v2's eye hid behind it)
TAG = Vector((0, FRONT - 0.03, 0.17))
parts = []


def box(name, size, centre, bevel=0.0):
    obj = R.cylinder(name, 1.0, 1.0, 1.0, segments=4)
    R.transform(obj, Matrix.Translation(centre) @ Matrix.Diagonal((size[0] / math.sqrt(2), size[1] / math.sqrt(2),
                                                                     size[2], 1)) @ R.rot('Z', 45))
    if bevel:
        R.bevel(obj, bevel, 1, angle=math.radians(30))
    return obj


def facing_front(obj, at, scale=(1.0, 1.0, 1.0)):
    """A cylinder (built along Z) turned to face -Y at a point; `scale` applies after the turn (z: its height)."""
    R.transform(obj, Matrix.Translation(at) @ Matrix.Diagonal((*scale, 1)) @ R.rot('X', 90))


def rod(name, start, end, radius, segments=8):
    length = (end - start).length
    obj = R.revolve(name, [(0.0, 0.0), (0.0, radius), (length, radius), (length, 0.0)], segments=segments)
    d = (end - start).normalized()
    side = d.cross(Vector((0, 0, 1)))
    side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
    R.transform(obj, R.frame(start, side, d))
    return obj


# Body: plinth, cabinet, side columns, cornice, the frames and niche plates, the eye, the lights, the plaque, the pipe.
parts.append((box('plinth', (1.20, 0.56, 0.10), Vector((0, 0, 0.05)), 0.015), 'Body', 0))
parts.append((box('cabinet', (1.08, 0.48, 0.80), Vector((0, 0, 0.50)), 0.02), 'Body', 0))
for side in (-1, 1):
    column = R.cylinder(f'column_{side}', 0.10, 0.10, 0.80, segments=14)
    R.transform(column, Matrix.Translation((side * 0.54, 0.0, 0.50)))
    parts.append((column, 'Body', 0))
    for z in (0.36, 0.68):
        parts.append((box(f'light_{side}_{z}', (0.035, 0.03, 0.17), Vector((side * 0.54, -0.095, z))), 'Body', 1))
parts.append((box('cornice', (1.20, 0.56, 0.06), Vector((0, 0, 0.93)), 0.015), 'Body', 0))
parts.append((box('crown', (1.00, 0.40, 0.05), Vector((0, 0, 0.985)), 0.012), 'Body', 0))
parts.append((box('shelf', (1.10, 0.06, 0.035), Vector((0, FRONT - 0.02, 0.52))), 'Body', 0))
for i, w in enumerate(WINDOWS):
    frame = R.torus(f'frame_{i + 1}', WIN_R + 0.012, 0.02, segments=20, ring=6)      # its hole along Y: faces front
    R.transform(frame, Matrix.Translation(w + Vector((0, -0.004, 0))) @ Matrix.Diagonal((1.0, 1.0, 1.12, 1)))
    parts.append((frame, 'Body', 0))
    plate = R.cylinder(f'niche_{i + 1}', WIN_R, WIN_R, 0.012, segments=20)
    facing_front(plate, w + Vector((0, 0.008, 0)), (1.0, 1.0, 1.12))
    parts.append((plate, 'Body', 0))
boss = R.cylinder('eye_boss', 0.075, 0.075, 0.04, segments=20)
facing_front(boss, Vector((0, FRONT - 0.04, EYE.z)))
parts.append((boss, 'Body', 0))
eye_rim = R.torus('eye_rim', 0.056, 0.013, segments=16, ring=6)
R.transform(eye_rim, Matrix.Translation(EYE + Vector((0, 0.004, 0))))
parts.append((eye_rim, 'Body', 0))
lens = R.sphere('lens', 0.046, 14, 8)
R.transform(lens, Matrix.Translation(EYE) @ Matrix.Diagonal((1, 0.5, 1, 1)))
parts.append((lens, 'Body', 1))
parts.append((box('plaque', (0.20, 0.03, 0.09), TAG + Vector((0, 0.015, 0)), 0.006), 'Body', 0))
pipe_y = 0.12
parts.append((rod('pipe', Vector((-0.48, pipe_y, 1.04)), Vector((0.48, pipe_y, 1.04)), 0.026), 'Body', 0))
for x in (-0.48, 0.48):
    parts.append((rod(f'riser_{x}', Vector((x, pipe_y, 1.0)), Vector((x, pipe_y, 1.065)), 0.034), 'Body', 0))

# Lids: each window's glass dome (a squashed half sphere), its pivot at the top of the window.
for i, w in enumerate(WINDOWS):
    dome = R.revolve(f'lid_{i + 1}', [(0.0, 0.0), (0.0, WIN_R), (0.03, WIN_R * 0.95), (0.055, WIN_R * 0.78),
                                      (0.075, WIN_R * 0.5), (0.085, 0.0)], segments=18)
    # The revolve runs along +Y: turned to bulge out of the front (-Y).
    R.transform(dome, Matrix.Translation(w + Vector((0, -0.006, 0))) @ Matrix.Diagonal((1.0, 1.0, 1.12, 1))
                @ R.rot('Z', 180))
    parts.append((dome, f'Lid_{i + 1}', 0))

BONES = {'Root': ((0, 0, 0), None), 'Body': ((0, 0, 0.05), 'Root')}
for i in range(6):
    BONES[f'Lid_{i + 1}'] = (tuple(HINGES[i]), 'Body')
rig, body = R.assemble('Bank', parts, BONES, material_names=('Bank_Body', 'Bank_Eye'))
tag = R.add_socket(rig, 'Socket_Tag', 'Body', TAG)
tag.scale = (1 / 260, 1 / 260, 1 / 260)       # lane P's tag is in game units: it keeps its size at scale 260
R.add_socket(rig, 'Socket_Eye', 'Body', EYE + Vector((0, -0.03, 0)))


# ------------------------------------------------------------------------------------------------ clips
def lid(i, angle):
    """A lid swung down and out about its foot hinge (positive degrees: open; 95 lies forward like p04's ramp)."""
    return R.about(HINGES[i], R.rot('X', angle))


def pose(body_pitch=0.0, body_roll=0.0, body_yaw=0.0, body_drop=0.0, lids=(0.0,) * 6):
    out = {'Body': R.about((0, 0, 0.05), R.rot('Z', body_yaw) @ R.rot('X', body_pitch) @ R.rot('Y', body_roll),
                           (0, 0, -body_drop))}
    for i in range(6):
        out[f'Lid_{i + 1}'] = lid(i, lids[i])
    return out


def standing(t):
    w = 2 * math.pi * t / 3.0
    return pose(lids=tuple(0.8 + 0.8 * math.sin(w + 1.1 * i) for i in range(6)))


def decant(t):
    k = R.keyed
    lids = tuple(k(t, [(0, 0), (0.15 + 0.05 * i, 0), (0.7 + 0.05 * i, 98), (0.8 + 0.05 * i, 90),
                       (1.75, 92), (2.35, 0), (2.5, 0)]) for i in range(6))
    hum = k(t, [(0, 0), (0.15, 0.6), (0.35, -0.4), (0.6, 0), (2.5, 0)])
    return pose(body_roll=hum, lids=lids)


def hit(t):
    k = R.keyed
    jolt = k(t, [(0, 0), (0.08, 1.0), (0.5, 0)])
    return pose(body_pitch=2.0 * jolt, body_yaw=1.5 * jolt * math.sin(30 * t),
                lids=tuple(10 * jolt * abs(math.sin(9 * t + i)) for i in range(6)))


def death(t):
    k = R.keyed
    burst = [k(t, [(0, 0), (0.1 + 0.03 * i, 0), (0.35 + 0.03 * i, 105 - 9 * i), (0.6, 96 - 12 * i),
                   (1.292, 90 - 14 * i)]) for i in range(6)]
    return pose(body_pitch=k(t, [(0, 0), (0.1, -1.5), (0.55, 4.0), (0.8, 6.5), (1.292, 6.0)]),
                body_roll=k(t, [(0, 0), (0.6, 2.0), (1.292, 2.5)]),
                body_drop=k(t, [(0, 0), (0.55, 0.01), (0.9, 0.035), (1.292, 0.03)]), lids=tuple(burst))


CLIPS = [
    {'name': 'Standing', 'seconds': 3.0, 'motion': standing, 'kind': 'living'},
    {'name': 'Decant', 'seconds': 2.5, 'motion': decant, 'kind': 'living'},
    {'name': 'Hit', 'seconds': 0.5, 'motion': hit, 'kind': 'living'},
    {'name': 'Death', 'seconds': 31 / 24, 'motion': death, 'kind': 'death', 'fall': 0.1, 'land': 0.9},
    {'name': 'Dead', 'seconds': 1.0, 'motion': death, 'kind': 'dead'},
]
reports, lift = R.key_clips(rig, body, CLIPS, fps=24, root='Root', living_rest='Standing')
triangles = len(body.data.polygons)
bpy.ops.wm.save_as_mainfile(filepath=str(work / 'rigged.blend'))
R.export_glb(work / 'bank_raw.glb', rig)
report = {'version': version, 'triangles': triangles, 'lift_m': round(lift, 4), 'clips': reports,
          'bones': {name: list(BONES[name][0]) for name in BONES}}
(work / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
print('BANK', json.dumps(report))

# ------------------------------------------------------------------------------------------------ review renders
for track in rig.animation_data.nla_tracks:
    track.mute = True
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
for name in ('Socket_Tag', 'Socket_Eye'):
    report[f'{name}_rest_m'] = [round(c, 4) for c in bpy.data.objects[name].matrix_world.translation]
(work / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
R.clay(body, glow=(0.37, 0.88, 0.90), glow_materials=('Bank_Eye',))
bpy.context.scene.frame_set(0)
R.render_views(str(work / 'clay'))
bpy.ops.mesh.primitive_plane_add(size=2.0, location=(0, 0, 0))
bpy.context.active_object.name = 'review_floor'
for clip in CLIPS:
    action = bpy.data.actions[clip['name']]
    rig.animation_data.action = action
    if hasattr(rig.animation_data, 'action_slot') and action.slots:
        rig.animation_data.action_slot = action.slots[0]
    frames = int(round(clip['seconds'] * 24))
    for f in sorted({round(frames * i / 5) for i in range(6)}):
        bpy.context.scene.frame_set(f)
        R.render_views(str(work / f"clip_{clip['name']}_{f:02d}"), views=('three_quarter',), size=(400, 400),
                       engine='WORKBENCH', centre=(0, 0, 0.55), radius=0.8, transparent=False)
print('RENDERS', work)
