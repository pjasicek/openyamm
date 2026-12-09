"""Line C-10: the Archivist (kr_archivist.glb), D02's boss (row 12121, 160 x 420, stationary), built in Blender on
Kore's rigid route (kr_shared/rigid.py, the Pruner's and the Sower's template). Run through
`kr_shared/bl.sh kr_archivist_claude build_archivist.py <version>`.

The look is b04's (`source/concept_crop.png`): a squat bone-white dome with one cyan eye, a bronze lantern neck with a
cyan light in it, seven two-segment bronze arms round its hub, each holding a glass seed tube, hung from a bronze
trolley on the ceiling rail. In D02 it stands under the rail's east end (lane D, 2026-12-05: rail underside at 1,536,
the beam 192 wide and deep, along the room's x; floor point (14,208, -4,544, 0)): its tubes rest on the floor and a
hanger rises from the neck to the trolley clamped round the beam. Model units: 1.0 = 420 game units (binding scale
420); the hanger reaches 3.657 (1,536) and the trolley wraps the beam to 4.16. The trolley runs along the model's X
(left and right of its facing): the map places it facing across the rail.

Bones (rigid, one per part; 24 with Root):
  Root        static: the hanger and the trolley (material Archivist_Mast, flat bronze, not painted)
  Turn        the traverse (60 degrees a second, binding traverse_node): dome, rim, hub, eye, neck lantern
  Arm_k, Fore_k, Tube_k   k = 0..6 round the hub (0 forward, -Y): shoulder to elbow, elbow to wrist, the tube that
              hangs from the wrist and swings
The eye's lens and the lantern's core are their own material Archivist_Eye (emissive, not painted).
Sockets: Socket_Eye (Turn, the lens: the Ice Bolt's launch and its glow), Socket_Launch (Tube_0, the front tube's
middle: the cold canister it flings).
Clips (24 fps): Standing 3.0 s (the tubes sway), Fidget 2.0 s (a ripple round the arms), Attack 1.125 s (the front
arm winds back and flings its canister: release 0.708 s), Cast 1.25 s (the arms rise, the eye flares: release 0.75 s),
Hit 0.5 s, Death 1.292 s (the neck tears off the hanger, the dome drops onto its tubes and topples onto its side: a
boss's own death; the hanger and the trolley stay on the rail), Dead (Death's last pose held 1 s).
Writes work/<version>/: rigged.blend, archivist_raw.glb, report.json, clay_<view>.png, clip_<clip>_<frame>_right.png.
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

version = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'archivist_v1'
work = PROJECT / 'work' / version
work.mkdir(parents=True, exist_ok=True)
R.reset()

RAIL_UNDER = 1536 / 420                      # 3.657: the beam's underside
BEAM = 192 / 420                             # 0.457: the beam's width and depth
TURN = Vector((0, 0, 0.80))                  # the traverse pivot, the dome's crown
DOME_Z = 0.60
EYE = Vector((0, -0.284, 0.664))
NECK_Z = 0.78
ARMS = 7
AZ = [-90.0 + k * 360.0 / ARMS for k in range(ARMS)]
DIRS = [Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) for a in AZ]
SHOULDER = [0.13 * d + Vector((0, 0, 0.55)) for d in DIRS]
ELBOW = [0.34 * d + Vector((0, 0, 0.47)) for d in DIRS]
WRIST = [0.43 * d + Vector((0, 0, 0.335)) for d in DIRS]
TUBE_LEN = 0.33                              # cap to cap: the tube's foot rests on the floor at rest
parts = []


def vertical(obj, at):
    R.transform(obj, Matrix.Translation(at) @ R.rot('X', 90))


def along(obj, start, end):
    d = (end - start).normalized()
    side = d.cross(Vector((0, 0, 1)))
    side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
    R.transform(obj, R.frame(start, side, d))


def box(name, size, centre):
    """An axis-aligned box from a four-sided cylinder."""
    obj = R.cylinder(name, 1.0, 1.0, 1.0, segments=4)
    R.transform(obj, Matrix.Translation(centre) @ Matrix.Diagonal((size[0] / math.sqrt(2), size[1] / math.sqrt(2),
                                                                     size[2], 1)) @ R.rot('Z', 45))
    return obj


def rod(name, start, end, radius, segments=8):
    obj = R.revolve(name, [(0.0, 0.0), (0.0, radius), ((end - start).length, radius), ((end - start).length, 0.0)],
                    segments=segments)
    along(obj, start, end)
    return obj


# Turn: the dome, its rim band, the hub under it, the eye and its rim, the lantern neck.
dome = R.revolve('dome', [(0.0, 0.0), (0.0, 0.24), (0.03, 0.30), (0.09, 0.285), (0.15, 0.20), (0.18, 0.08),
                          (0.185, 0.0)], segments=24)
vertical(dome, Vector((0, 0, DOME_Z)))
parts.append((dome, 'Turn', 0))
rim = R.torus('dome_rim', 0.292, 0.018, segments=24, ring=6)
R.transform(rim, Matrix.Translation((0, 0, DOME_Z + 0.012)) @ R.rot('X', 90))   # torus hole along Y -> Z
parts.append((rim, 'Turn', 0))
hub = R.revolve('hub', [(0.0, 0.0), (0.0, 0.07), (0.03, 0.115), (0.07, 0.14), (0.10, 0.13), (0.10, 0.0)],
                segments=16)
vertical(hub, Vector((0, 0, DOME_Z - 0.10)))
parts.append((hub, 'Turn', 0))
knob = R.sphere('hub_knob', 0.055, 12, 8)
R.transform(knob, Matrix.Translation((0, 0, DOME_Z - 0.10)))
parts.append((knob, 'Turn', 0))
eye_rim = R.torus('eye_rim', 0.052, 0.013, segments=16, ring=6)
R.transform(eye_rim, Matrix.Translation(EYE + Vector((0, -0.004, 0))))           # its hole along Y: faces front
parts.append((eye_rim, 'Turn', 0))
lens = R.sphere('lens', 0.046, 12, 8)
R.transform(lens, Matrix.Translation(EYE) @ Matrix.Diagonal((1, 0.5, 1, 1)))
parts.append((lens, 'Turn', 1))
for z, name in ((NECK_Z + 0.02, 'neck_ring_low'), (NECK_Z + 0.18, 'neck_ring_high')):
    ring = R.torus(name, 0.068, 0.016, segments=16, ring=6)
    R.transform(ring, Matrix.Translation((0, 0, z)) @ R.rot('X', 90))
    parts.append((ring, 'Turn', 0))
collar = R.revolve('neck_collar', [(0.0, 0.0), (0.0, 0.10), (0.025, 0.085), (0.03, 0.0)], segments=16)
vertical(collar, Vector((0, 0, NECK_Z - 0.005)))
parts.append((collar, 'Turn', 0))
cap = R.revolve('neck_cap', [(0.0, 0.0), (0.0, 0.075), (0.025, 0.06), (0.04, 0.03), (0.045, 0.0)], segments=16)
vertical(cap, Vector((0, 0, NECK_Z + 0.19)))
parts.append((cap, 'Turn', 0))
for k in range(4):
    a = math.radians(45 + 90 * k)
    p = Vector((0.064 * math.cos(a), 0.064 * math.sin(a), 0))
    parts.append((rod(f'neck_strut_{k}', p + Vector((0, 0, NECK_Z + 0.02)), p + Vector((0, 0, NECK_Z + 0.19)),
                      0.009, 6), 'Turn', 0))
core = R.sphere('lantern_core', 0.05, 12, 8)
R.transform(core, Matrix.Translation((0, 0, NECK_Z + 0.105)) @ Matrix.Diagonal((1, 1, 1.3, 1)))
parts.append((core, 'Turn', 1))

# Root: the hanger to the rail and the trolley wrapped round the beam (along X).
top = NECK_Z + 0.23
parts.append((rod('hanger', Vector((0, 0, top - 0.02)), Vector((0, 0, RAIL_UNDER - 0.04)), 0.02, 8), 'Root', 2))
parts.append((box('bracket', (0.30, BEAM + 0.10, 0.04), Vector((0, 0, RAIL_UNDER - 0.02))), 'Root', 2))
half = BEAM / 2
parts.append((box('trolley_top', (0.70, BEAM + 0.10, 0.05), Vector((0, 0, RAIL_UNDER + BEAM + 0.025))), 'Root', 2))
for side in (-1, 1):
    parts.append((box(f'trolley_side_{side}', (0.70, 0.03, BEAM + 0.09),
                      Vector((0, side * (half + 0.035), RAIL_UNDER + BEAM / 2 + 0.005))), 'Root', 2))
    for x in (-0.2, 0.2):
        wheel = R.cylinder(f'wheel_{side}_{x}', 0.075, 0.075, 0.03, segments=12)
        R.transform(wheel, Matrix.Translation((x, side * (half + 0.065), RAIL_UNDER + BEAM * 0.72)) @ R.rot('X', 90))
        parts.append((wheel, 'Root', 2))

# The arms and their tubes.
for k in range(ARMS):
    s, e, w = SHOULDER[k], ELBOW[k], WRIST[k]
    ball = R.sphere(f'shoulder_{k}', 0.034, 10, 6)
    R.transform(ball, Matrix.Translation(s))
    parts.append((ball, f'Arm_{k}', 0))
    upper = R.revolve(f'upper_{k}', [(0.0, 0.0), (0.0, 0.024), ((e - s).length * 0.5, 0.027), ((e - s).length, 0.02),
                                     ((e - s).length, 0.0)], segments=8)
    along(upper, s, e)
    parts.append((upper, f'Arm_{k}', 0))
    elbow = R.sphere(f'elbow_{k}', 0.03, 10, 6)
    R.transform(elbow, Matrix.Translation(e))
    parts.append((elbow, f'Fore_{k}', 0))
    fore = R.revolve(f'fore_{k}', [(0.0, 0.0), (0.0, 0.02), ((w - e).length, 0.017), ((w - e).length, 0.0)], segments=8)
    along(fore, e, w)
    parts.append((fore, f'Fore_{k}', 0))
    wrist = R.sphere(f'wrist_{k}', 0.026, 10, 6)
    R.transform(wrist, Matrix.Translation(w))
    parts.append((wrist, f'Tube_{k}', 0))
    neck = R.revolve(f'tube_neck_{k}', [(0.0, 0.0), (0.0, 0.012), (0.035, 0.012), (0.035, 0.0)], segments=8)
    vertical(neck, w - Vector((0, 0, 0.035)))
    parts.append((neck, f'Tube_{k}', 0))
    tube = R.revolve(f'tube_{k}', [(0.0, 0.0), (0.0, 0.05), (0.035, 0.05), (0.04, 0.042), (TUBE_LEN - 0.04, 0.042),
                                   (TUBE_LEN - 0.035, 0.05), (TUBE_LEN, 0.05), (TUBE_LEN, 0.0)], segments=12)
    vertical(tube, w - Vector((0, 0, 0.035 + TUBE_LEN)))
    parts.append((tube, f'Tube_{k}', 0))

BONES = {'Root': ((0, 0, 0), None), 'Turn': (tuple(TURN), 'Root')}
for k in range(ARMS):
    BONES[f'Arm_{k}'] = (tuple(SHOULDER[k]), 'Turn')
    BONES[f'Fore_{k}'] = (tuple(ELBOW[k]), f'Arm_{k}')
    BONES[f'Tube_{k}'] = (tuple(WRIST[k]), f'Fore_{k}')
rig, body = R.assemble('Archivist', parts, BONES, material_names=('Archivist_Body', 'Archivist_Eye',
                                                                   'Archivist_Mast'))
R.add_socket(rig, 'Socket_Eye', 'Turn', EYE + Vector((0, -0.04, 0)))
R.add_socket(rig, 'Socket_Launch', 'Tube_0', WRIST[0] - Vector((0, 0, 0.035 + TUBE_LEN / 2)))


# ------------------------------------------------------------------------------------------------ clips
def tangent(k):
    """The horizontal axis about which arm k lifts (positive degrees: the arm rises)."""
    return Vector((-DIRS[k].y, DIRS[k].x, 0))


def arm(k, lift=0.0, fore=0.0, swing=0.0, tube=(0.0, 0.0)):
    """Arm k's three local motions: lift (degrees, up), the forearm's own lift, a swing round the hub (degrees),
    and the tube's pendulum (degrees about the arm's tangent, about its radial)."""
    t_axis = tangent(k)
    upper = R.about(SHOULDER[k], Matrix.Rotation(math.radians(swing), 4, 'Z')
                    @ Matrix.Rotation(math.radians(-lift), 4, t_axis))
    forearm = R.about(ELBOW[k], Matrix.Rotation(math.radians(-fore), 4, t_axis))
    pendulum = R.about(WRIST[k], Matrix.Rotation(math.radians(tube[0]), 4, t_axis)
                       @ Matrix.Rotation(math.radians(tube[1]), 4, DIRS[k]))
    return upper, forearm, pendulum


def pose(turn_pitch=0.0, turn_roll=0.0, turn_lift=0.0, turn_drop=0.0, arms=None):
    out = {'Turn': R.about(TURN, R.rot('X', turn_pitch) @ R.rot('Y', turn_roll), (0, 0, turn_lift - turn_drop))}
    for k in range(ARMS):
        lift, fore, swing, tube = (arms[k] if arms else (0.0, 0.0, 0.0, (0.0, 0.0)))
        # The tube stays plumb under the arm's and forearm's lifts (its pendulum is added on top).
        upper, forearm, pendulum = arm(k, lift, fore, swing, (tube[0] + lift + fore, tube[1]))
        out[f'Arm_{k}'], out[f'Fore_{k}'], out[f'Tube_{k}'] = upper, forearm, pendulum
    return out


def standing(t):
    w = 2 * math.pi * t / 3.0
    arms = [(1.5 * math.sin(w + 0.9 * k), 0.0, 0.0, (4.0 * math.sin(2 * w + 0.9 * k), 3.0 * math.cos(w + 0.6 * k)))
            for k in range(ARMS)]
    return pose(turn_lift=0.004 * math.sin(w), arms=arms)


def fidget(t):
    arms = []
    for k in range(ARMS):
        u = t / 2.0 - k / (ARMS * 1.6)
        bump = math.sin(math.pi * min(1.0, max(0.0, u * 2.2))) if 0 <= u <= 1 / 2.2 else 0.0
        arms.append((14 * bump, -6 * bump, 0.0, (-10 * bump, 0.0)))
    return pose(arms=arms)


def attack(t):
    k = R.keyed
    arms = [(0.0, 0.0, 0.0, (2.0 * math.sin(2 * math.pi * t + k_), 0.0)) for k_ in range(ARMS)]
    # archivist_v2 (stint 8): a smaller elbow fold and tube swing; v1's (lift 38, fold 30, swing -60) parted the
    # forearm 16 mm at the elbow and lifted the tube 39 mm off its wrist in the throw (detached audit).
    arms[0] = (k(t, [(0, 0), (0.45, 34), (0.62, 20), (0.70, -5), (0.85, 3), (1.125, 0)]),
               k(t, [(0, 0), (0.45, 18), (0.62, 6), (0.70, -10), (0.85, -3), (1.125, 0)]),
               0.0,
               (k(t, [(0, 0), (0.45, 14), (0.66, -34), (0.78, -20), (1.0, 4), (1.125, 0)]), 0.0))
    for side in (1, ARMS - 1):
        arms[side] = (k(t, [(0, 0), (0.45, 8), (0.7, -3), (1.125, 0)]), 0.0, 0.0, (0.0, 0.0))
    return pose(turn_pitch=k(t, [(0, 0), (0.45, 6), (0.70, -7), (0.9, -2), (1.125, 0)]), arms=arms)


def cast(t):
    k = R.keyed
    rise = k(t, [(0, 0), (0.55, 24), (0.75, 30), (0.95, 18), (1.25, 0)])
    arms = [(rise, -rise * 0.4, 0.0, (3.0 * math.sin(4 * math.pi * t + j), 0.0)) for j in range(ARMS)]
    return pose(turn_pitch=k(t, [(0, 0), (0.55, 4), (0.75, -5), (1.25, 0)]),
                turn_lift=k(t, [(0, 0), (0.6, 0.02), (1.25, 0)]), arms=arms)


def hit(t):
    k = R.keyed
    jolt = k(t, [(0, 0), (0.1, 1.0), (0.5, 0)])
    arms = [(10 * jolt, -4 * jolt, 0.0, (-16 * jolt * math.cos(j), 10 * jolt * math.sin(j))) for j in range(ARMS)]
    return pose(turn_pitch=-8 * jolt, turn_roll=k(t, [(0, 0), (0.12, 4), (0.5, 0)]), arms=arms)


def death(t):
    k = R.keyed
    drop = k(t, [(0, 0), (0.12, -0.02), (0.45, 0.30), (0.62, 0.27), (1.292, 0.30)])
    arms = []
    for j in range(ARMS):
        limp = k(t, [(0, 0), (0.15, 6), (0.55, -18), (1.0, -28), (1.292, -30)])
        arms.append((limp + 8 * math.sin(j), -limp * 0.6, 0.0, (k(t, [(0, 0), (0.5, 20), (1.292, 35)])
                                                           * math.cos(j * 1.3), 25 * math.sin(j * 0.7))))
    return pose(turn_pitch=k(t, [(0, 0), (0.15, -10), (0.5, 8), (0.95, 62), (1.1, 56), (1.292, 58)]),
                turn_roll=k(t, [(0, 0), (0.3, 6), (0.9, 18), (1.292, 16)]), turn_drop=drop, arms=arms)


CLIPS = [
    {'name': 'Standing', 'seconds': 3.0, 'motion': standing, 'kind': 'living'},
    {'name': 'Fidget', 'seconds': 2.0, 'motion': fidget, 'kind': 'living'},
    {'name': 'Attack', 'seconds': 27 / 24, 'motion': attack, 'kind': 'living'},
    {'name': 'Cast', 'seconds': 30 / 24, 'motion': cast, 'kind': 'living'},
    {'name': 'Hit', 'seconds': 0.5, 'motion': hit, 'kind': 'living'},
    {'name': 'Death', 'seconds': 31 / 24, 'motion': death, 'kind': 'death', 'fall': 0.1, 'land': 0.95},
    {'name': 'Dead', 'seconds': 1.0, 'motion': death, 'kind': 'dead'},
]
reports, lift = R.key_clips(rig, body, CLIPS, fps=24, root='Turn', living_rest='Standing')
triangles = len(body.data.polygons)
bpy.ops.wm.save_as_mainfile(filepath=str(work / 'rigged.blend'))
R.export_glb(work / 'archivist_raw.glb', rig)
report = {'version': version, 'triangles': triangles, 'lift_m': round(lift, 4), 'clips': reports,
          'events': {'attack_release_s': round(17 / 24, 4), 'cast_release_s': 0.75},
          'bones': {name: list(BONES[name][0]) for name in BONES}}
(work / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
print('ARCHIVIST', json.dumps(report))

# ------------------------------------------------------------------------------------------------ review renders
for track in rig.animation_data.nla_tracks:
    track.mute = True
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
for name in ('Socket_Eye', 'Socket_Launch'):
    report[f'{name}_rest_m'] = [round(c, 4) for c in bpy.data.objects[name].matrix_world.translation]
(work / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
R.clay(body, glow=(0.37, 0.88, 0.90), glow_materials=('Archivist_Eye',))
bpy.context.scene.frame_set(0)
# The masters frame the body (the hanger runs out of the picture, as in b04's crop).
R.render_views(str(work / 'clay'), centre=(0, 0, 0.62), radius=0.72)
bpy.ops.mesh.primitive_plane_add(size=1.8, location=(0, 0, 0))
bpy.context.active_object.name = 'review_floor'
for clip in CLIPS:
    action = bpy.data.actions[clip['name']]
    rig.animation_data.action = action
    if hasattr(rig.animation_data, 'action_slot') and action.slots:
        rig.animation_data.action_slot = action.slots[0]
    frames = int(round(clip['seconds'] * 24))
    for f in sorted({round(frames * i / 5) for i in range(6)}):
        bpy.context.scene.frame_set(f)
        R.render_views(str(work / f"clip_{clip['name']}_{f:02d}"), views=('right',), size=(400, 400),
                       engine='WORKBENCH', centre=(0, 0, 0.55), radius=0.75, transparent=False)
print('RENDERS', work)
