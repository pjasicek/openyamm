"""Line C-03: the Hung Hive (kr_hung_hive_actor.glb), row 12560: a prop-actor that hangs 512 over the ground from a
bough in the Blossom Orchards (proof P12 on kr_p1.odm). Kore's first prop-actor (the template for C-20, C-36, C-41,
C-42, C-43). Built in Blender (kr_shared/rigid.py); Meshy only paints. Run through
`kr_shared/bl.sh kr_hung_hive_actor_claude build_hive.py <version>`.

Look: a small cousin of the Apiary's comb spires (f04_apiary): an amber honeycomb lantern held by six bone-white
ceramic ribs under a ceramic cap, a ceramic finial at its tip, hanging on a verdigris stalk with a ring.
Size: 1.6 m tall, 0.47 m in radius (binding scale 100: 160 x 47, inside the row's 160 x 70). Origin at the bottom
tip (the actor's position, 512 over the ground); the ring at the top meets the bough.

Bones: Root (origin) -> Stalk (the stem and ring; stays on the bough when the hive falls) and Hive (pivot at the hang
point under the stalk: it sways from there) -> Half_L, Half_R (the comb, ribs, cap and finial split along x = 0, each
pivoting on its outer bottom edge so the halves fall apart on landing) and Tag (carries Socket_Tag).
Socket_Tag: lane P's kr_fault_tag_hung.glb (game units, 192 tall: a 64 cord over a 128 plate, origin at its bottom)
is bound as an attachment here, so the node sits 1.92 m under the tip and carries a scale of 0.01 (attachments take
the actor's binding scale, 100): the cord meets the tip and the plate hangs 64 under it (C_WORKLIST C-03).
Clips (24 fps, no floor rules: a hung body): Standing 3 s (a slow sway and twist from the hang point), Hit 0.5 s (a
jolt), Death 1.0 s (the tag goes out, the hive drops 5.12 m = 512 units with gravity, lands at 0.55 s, splits in
two and settles), Dead (Death's last pose). The anchored row stays where it is placed in death (the engine's
`anchored`), so the fall is the clip's.

Writes work/<version>/: rigged.blend, hive_raw.glb, report.json, clay_<view>.png, clip frames.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Euler
from mathutils import Matrix, Vector

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import rigid as R  # noqa: E402

version = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'hive_v1'
work = PROJECT / 'work' / version
work.mkdir(parents=True, exist_ok=True)
R.reset()

UP = R.rot('X', 90)            # revolve() builds about +Y; this stands it on +Z: (x, y, z) -> (x, -z, y)
HANG = Vector((0, 0, 1.50))    # under the stalk: the hive sways from here
DROP = 5.12                    # the hang height, 512 units at scale 100
TAG_Z = -1.92                  # kr_fault_tag_hung's origin: 192 units under the tip

COMB = [(0.08, 0.06), (0.14, 0.15), (0.26, 0.28), (0.42, 0.38), (0.62, 0.45), (0.84, 0.47), (1.04, 0.44),
        (1.20, 0.37), (1.32, 0.27), (1.40, 0.17)]
CAP = [(1.36, 0.215), (1.42, 0.205), (1.47, 0.16), (1.50, 0.09), (1.51, 0.0)]
FINIAL = [(0.0, 0.0), (0.03, 0.035), (0.09, 0.07), (0.11, 0.05)]
HALVES = {'Half_L': (math.radians(-90), math.radians(90)), 'Half_R': (math.radians(90), math.radians(270))}


def half_shell(name, profile, arc, segments, offset=0.0):
    """An open half of a surface of revolution about Z, closed by a flat face in the cut plane x = 0."""
    shell = R.revolve(name, [(z, r + offset) for z, r in profile], segments=segments, arc=arc)
    R.transform(shell, UP)
    return shell


def cut_face(name, profile, half):
    """The flat face closing a half along x = 0: the profile on both cut edges (y = +r and y = -r)."""
    inner = [(z, r) for z, r in profile if r > 0]
    points = [(0.0, profile[0][0])] + [(-r, z) for z, r in inner] + [(0.0, profile[-1][0])] \
        + [(r, z) for z, r in reversed(inner)]
    face = R.leaf(name, points, 0.004)
    # leaf(): outline in its XY plane, thickness along Z. Put u -> world Y, v -> world Z, thickness along X.
    x = 0.002 if half == 'Half_L' else -0.002
    R.transform(face, R.frame((x, 0, 0), (0, 1, 0), (0, 0, 1)))
    return face


parts = []
for half, arc in HALVES.items():
    comb = half_shell(f'comb_{half}', COMB, arc, 8)
    parts.append((comb, half, 0))
    parts.append((cut_face(f'core_{half}', [(0.08, 0.0)] + COMB[1:-1] + [(1.40, 0.0)], half), half, 0))
    cap = half_shell(f'cap_{half}', CAP, arc, 8)
    parts.append((cap, half, 0))
    if half == 'Half_L':
        finial = R.revolve('finial', FINIAL, segments=10)
        R.transform(finial, UP)
        parts.append((finial, half, 0))
    # three ribs per half, proud of the comb, at -60/0/60 (L) and 120/180/240 (R) degrees
    centre = (arc[0] + arc[1]) / 2
    for k in (-1, 0, 1):
        a = centre + k * math.radians(60)
        rib = R.revolve(f'rib_{half}_{k}', [(z, r + 0.012) for z, r in COMB[1:]] + [(1.38, 0.20)], segments=2,
                        arc=(a - math.radians(5), a + math.radians(5)))
        R.solidify(rib, 0.022, offset=1.0)
        R.transform(rib, UP)
        parts.append((rib, half, 0))
stalk = R.cylinder('stalk', 0.022, 0.018, 0.08, 8)
R.transform(stalk, Matrix.Translation((0, 0, 1.53)))
parts.append((stalk, 'Stalk', 0))
ring = R.torus('ring', 0.032, 0.008, segments=12, ring=6)
R.transform(ring, Matrix.Translation((0, 0, 1.555)) @ R.rot('Z', 90))
parts.append((ring, 'Stalk', 0))

BONES = {
    'Root': ((0, 0, 0), None),
    'Stalk': ((0, 0, 1.50), 'Root'),
    'Hive': (tuple(HANG), 'Root'),
    'Half_L': ((0.0, 0, 0.0), 'Hive'),
    'Half_R': ((0.0, 0, 0.0), 'Hive'),
    'Tag': ((0, 0, 0.0), 'Hive'),
}
rig, body = R.assemble('Hive', parts, BONES, material_names=('Hive_Body',))
socket = R.add_socket(rig, 'Socket_Tag', 'Tag', (0, 0, TAG_Z))
socket.scale = (0.01, 0.01, 0.01)
# A quarter turn about the up axis so the tag's plate faces the actor's front (scripts/fix_socket.py, 2026-12-05).
socket.rotation_quaternion = socket.rotation_quaternion @ Euler((0.0, 0.0, math.pi / 2), 'XYZ').to_quaternion()


def pose(sway_x=0.0, sway_y=0.0, twist=0.0, drop=0.0, tilt=0.0, split=0.0, tag=1.0):
    hive = R.about(HANG, R.rot('Z', twist) @ R.rot('X', sway_x) @ R.rot('Y', sway_y))
    fall = Matrix.Translation((0, 0, -drop)) @ R.about((0, 0, 0), R.rot('X', tilt))
    out = {'Hive': fall @ hive}
    # Lying on its side (tilted about X, its rest -Y side down), the halves fall open outward about the line
    # under the cut (x = 0, y = -0.40, along the hive's axis).
    out['Half_L'] = R.about((0, -0.40, 0.7), R.rot('Z', -28 * split))
    out['Half_R'] = R.about((0, -0.40, 0.7), R.rot('Z', 28 * split))
    out['Tag'] = R.about((0, 0, 0), Matrix.Diagonal((tag, tag, tag, 1.0)))
    return out


def standing(t):
    w = 2 * math.pi * t / 3.0
    return pose(sway_x=2.2 * math.sin(w), sway_y=1.6 * math.sin(w + 1.3), twist=3.0 * math.sin(w + 0.4))


def hit(t):
    k = R.keyed
    return pose(sway_x=k(t, [(0, 0), (0.1, -7), (0.28, 4), (0.5, 0)]), sway_y=k(t, [(0, 0), (0.1, 5), (0.5, 0)]),
                twist=k(t, [(0, 0), (0.12, 8), (0.5, 0)]))


def death(t):
    k = R.keyed
    falling = min(1.0, max(0.0, (t - 0.1) / 0.45))
    return pose(sway_x=k(t, [(0, 0), (0.1, -10), (0.55, -4)]), twist=k(t, [(0, 0), (0.55, 25)]),
                drop=DROP * falling * falling, tilt=k(t, [(0, 0), (0.55, 10), (0.78, 84), (0.9, 80), (1.0, 82)]),
                split=k(t, [(0, 0), (0.6, 0), (0.85, 1.0), (1.0, 0.9)]),
                tag=1e-4 if t >= 0.1 else 1.0)


CLIPS = [
    {'name': 'Standing', 'seconds': 3.0, 'motion': standing, 'kind': 'living'},
    {'name': 'Hit', 'seconds': 0.5, 'motion': hit, 'kind': 'living'},
    {'name': 'Death', 'seconds': 1.0, 'motion': death, 'kind': 'death', 'fall': 0.5, 'land': 0.56, 'ground': -DROP},
    {'name': 'Dead', 'seconds': 1.0, 'motion': death, 'kind': 'dead', 'ground': -DROP},
]
reports, _ = R.key_clips(rig, body, CLIPS, fps=24, root='Root', living_rest=None)
bpy.ops.wm.save_as_mainfile(filepath=str(work / 'rigged.blend'))
R.export_glb(work / 'hive_raw.glb', rig)
for track in rig.animation_data.nla_tracks:
    track.mute = True
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
report = {'version': version, 'triangles': len(body.data.polygons), 'clips': reports,
          'socket_tag_rest_m': [round(c, 4) for c in socket.matrix_world.translation],
          'socket_tag_scale': [round(c, 4) for c in socket.matrix_world.to_scale()]}
(work / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
print('HIVE', json.dumps(report))
R.clay(body)
R.render_views(str(work / 'clay'), size=(1024, 1024))
bpy.ops.mesh.primitive_plane_add(size=3.0, location=(0, 0, -DROP))
for clip in CLIPS:
    action = bpy.data.actions[clip['name']]
    rig.animation_data.action = action
    if hasattr(rig.animation_data, 'action_slot') and action.slots:
        rig.animation_data.action_slot = action.slots[0]
    frames = int(round(clip['seconds'] * 24))
    for f in sorted({round(frames * i / 4) for i in range(5)}):
        bpy.context.scene.frame_set(f)
        R.render_views(str(work / f"clip_{clip['name']}_{f:02d}"), views=('front',), size=(300, 600),
                       engine='WORKBENCH', centre=(0, 0, -1.8), radius=3.6, transparent=False)
print('RENDERS', work)
