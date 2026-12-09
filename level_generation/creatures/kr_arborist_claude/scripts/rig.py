#!/usr/bin/env python3
"""C-07 Arborist: the separate-piece rig and the G1 clips (lanes/C.md 6.1; the skeleton route of the humanoid
playbook, as mm6_ske_claude: every piece wholly on one joint, no skin stretch).

The Smart Topology return is a machine of 278 rigid pieces (plates, rods, ball joints, moss) facing +z, 1.0 tall.
Joints sit in the ball pieces (hips, knees, ankles, shoulders, elbows, wrists) and the spine rings. The skeleton is
the RPG humanoid set's (B_* names, anim_library/humanoid_set): each bone's rest frame is the set's rest frame turned
by the least swing that lays the set's bone along ours, so a world rotation copy puts every limb where the set puts
its own (playbook G3). The set faces -z, ours +z: the set is turned 180 degrees about y first. Its pelvis path scales
by the leg ratio (our hip height over the set's 1.33 m).

Clips (CLIP_CHOICE.md "G1 result"): Walking = StaffWalkSlowWithStaff (in place), Attack = 2HandAxeAttack1, Throw =
StaffCastLAttack3, Hit = StaffGetHitF1, Death = StaffDeath1, Dead = Death's last pose held; Standing = RelaxIdle (the
set's upright idle) with the walk's mean right arm, the pole carry (refined once the pole exists: author_carry).

    rig.py <mesh glb> <out glb> [<smart topology glb>] [--layout <layout.npz> --textures <dir>]
        writes the rigged GLB and <out>.json (joints, labels, sockets). With the Smart Topology return as the third
        argument, <mesh glb> is a reduced copy (reduce.py): its pieces take the bone of the original pieces nearest
        to them (the labels below name the original's pieces). Without --layout the body is untextured (the input of
        layout.py); with it, the layout's UVs (faces in this script's order: body, then the eye) and the composed maps
        (base.png, orm.png, normal.png) go on the `Arborist` material.

Sockets (nodes under bones, for attachments and release points):
    Socket_Saw        under B_R_Hand: the pole saw's grip (saw.py's origin, its pole +y). The set's right-hand grip is
                      read from its own curled fingers (a circle through each finger's three joints; the axis through
                      the four centres, toward the index finger), in the hand's glTF frame, which our hand copies in
                      every pose; the centre is scaled by our hand's length. Its roll puts the saw's hinged arm
                      (+z) forward and to the right (SAW_FORWARD) in the Standing carry.
    Socket_Palm_Left  under B_L_Hand: the left hand's centre, the disc throw's release.
    Socket_Eye        under B_Head: the cyan lens.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve()
CREATURES = HERE.parents[2]
REPO = HERE.parents[4]
sys.path.insert(0, str(CREATURES / 'claude_shared/floor'))
sys.path.insert(0, str(HERE.parent))
import fingers  # noqa: E402
import glb_pose  # noqa: E402
from parts import components, load  # noqa: E402
sys.path.insert(0, str(CREATURES / 'kr_shared'))
from winding import inward_faces  # noqa: E402

SET = REPO / 'anim_library/humanoid_set'
FPS_OUT = None   # keep the source keys

# Our joints in the Smart Topology's own coordinates (piece centres from work/parts/parts.json; knees and elbows
# between their two balls). Facing +z, so the creature's right is -x.
JOINTS = {
    'B_Pelvis': (-0.0065, 0.110, 0.000),
    'B_Spine': (-0.004, 0.190, 0.010),
    'B_Spine1': (-0.004, 0.215, 0.016),
    'B_Spine2': (-0.004, 0.250, 0.012),
    'B_Neck': (-0.008, 0.420, 0.000),
    'B_Head': (-0.006, 0.445, 0.015),
    'B_R_Clavicle': (-0.035, 0.300, -0.005),
    'B_R_UpperArm': (-0.127, 0.276, -0.009),
    'B_R_Forearm': (-0.184, 0.193, -0.026),
    'B_R_Hand': (-0.291, 0.037, 0.020),
    'B_L_Clavicle': (0.030, 0.300, -0.005),
    'B_L_UpperArm': (0.117, 0.271, -0.004),
    'B_L_Forearm': (0.170, 0.180, -0.026),
    'B_L_Hand': (0.281, 0.005, 0.005),
    'B_R_Thigh': (-0.072, 0.103, 0.001),
    'B_R_Calf': (-0.086, -0.126, -0.038),
    'B_R_Foot': (-0.126, -0.408, -0.039),
    'B_R_Toe0': (-0.133, -0.463, 0.008),
    'B_L_Thigh': (0.059, 0.101, -0.003),
    'B_L_Calf': (0.075, -0.130, -0.048),
    'B_L_Foot': (0.114, -0.410, -0.056),
    'B_L_Toe0': (0.125, -0.462, -0.011),
}
PARENT = {
    'B_Pelvis': 'Motion', 'B_Spine': 'B_Pelvis', 'B_Spine1': 'B_Spine', 'B_Spine2': 'B_Spine1',
    'B_Neck': 'B_Spine2', 'B_Head': 'B_Neck',
    'B_R_Clavicle': 'B_Spine2', 'B_R_UpperArm': 'B_R_Clavicle', 'B_R_Forearm': 'B_R_UpperArm',
    'B_R_Hand': 'B_R_Forearm',
    'B_L_Clavicle': 'B_Spine2', 'B_L_UpperArm': 'B_L_Clavicle', 'B_L_Forearm': 'B_L_UpperArm',
    'B_L_Hand': 'B_L_Forearm',
    'B_R_Thigh': 'B_Pelvis', 'B_R_Calf': 'B_R_Thigh', 'B_R_Foot': 'B_R_Calf', 'B_R_Toe0': 'B_R_Foot',
    'B_L_Thigh': 'B_Pelvis', 'B_L_Calf': 'B_L_Thigh', 'B_L_Foot': 'B_L_Calf', 'B_L_Toe0': 'B_L_Foot',
}
# The limb each bone lies along (its child joint), for the swing of the set's frame onto ours.
AIM = {
    'B_Spine': 'B_Spine1', 'B_Spine1': 'B_Spine2', 'B_Spine2': 'B_Neck', 'B_Neck': 'B_Head',
    'B_R_Clavicle': 'B_R_UpperArm', 'B_R_UpperArm': 'B_R_Forearm', 'B_R_Forearm': 'B_R_Hand',
    'B_L_Clavicle': 'B_L_UpperArm', 'B_L_UpperArm': 'B_L_Forearm', 'B_L_Forearm': 'B_L_Hand',
    'B_R_Thigh': 'B_R_Calf', 'B_R_Calf': 'B_R_Foot', 'B_R_Foot': 'B_R_Toe0',
    'B_L_Thigh': 'B_L_Calf', 'B_L_Calf': 'B_L_Foot', 'B_L_Foot': 'B_L_Toe0',
}
HAND_AIM_SOURCE = {'B_R_Hand': 'B_R_Finger2', 'B_L_Hand': 'B_L_Finger2'}
BONES = ['Motion'] + list(JOINTS)

# Pieces named by bone (parts.json numbers); pieces not listed go to the nearest listed piece (moss, bolts, rings).
LABELS = {
    'B_Head': [76, 82, 88],
    'B_Spine2': [40, 100],
    'B_Spine1': [80, 85],
    'B_Spine': [79],
    'B_Pelvis': [75],
    'B_R_Clavicle': [23],
    'B_L_Clavicle': [128, 116, 135],
    'B_R_UpperArm': [35, 20, 19],
    'B_L_UpperArm': [150, 151, 171, 177, 214],
    'B_R_Forearm': [17, 14, 13],
    'B_L_Forearm': [222, 229],
    'B_R_Thigh': [58, 52, 61],
    'B_L_Thigh': [101, 110, 126],
    'B_R_Calf': [60, 27],
    'B_L_Calf': [127, 125],
    'B_R_Foot': [25, 21, 22],
    'B_L_Foot': [147, 153, 141],
}
HAND_BELOW_Y = 0.05      # every piece past |x| 0.25 under this height is a hand piece (fingers rigid on the hand)
HAND_X = 0.25

CLIPS = [
    # out name, set file, set clip
    ('Walking', '2Hand Staff.glb', 'StaffWalkSlowWithStaff'),
    ('Attack', '2Hand Axe.glb', '2HandAxeAttack1'),
    ('Throw', '2Hand Staff.glb', 'StaffCastLAttack3'),
    ('Hit', '2Hand Staff.glb', 'StaffGetHitF1'),
    ('Death', '2Hand Staff.glb', 'StaffDeath1'),
]
STANDING = ('Relax.glb', 'RelaxIdle')
CARRY_FROM = ('2Hand Staff.glb', 'StaffWalkSlowWithStaff')
CARRY_BONES = ['B_R_Clavicle', 'B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand']
LEFT_GRIP_FROM = ('2Hand Axe.glb', '2HandAxeAttack1', 0.5)   # the left hand on the haft in the chop
DEAD_SECONDS = 1.0
TURN = np.diag([-1.0, 1.0, -1.0])      # 180 degrees about y: the set faces -z, ours +z
SAW_FORWARD = np.array([-0.5, 0.0, 0.866])   # the saw arm in the carry: forward, out to the right (ours: right is -x)
EYE_MAX_TRIANGLES = 30                       # the lens: the most forward small piece on the head


def circle_centre(points):
    """Centre of the circle through three or more points (least squares in their plane)."""
    c = points.mean(0)
    e1, e2 = np.linalg.svd(points - c)[2][:2]
    xy = np.stack([(points - c) @ e1, (points - c) @ e2], 1)
    sol = np.linalg.lstsq(np.column_stack([2 * xy, np.ones(len(xy))]), (xy ** 2).sum(1), rcond=None)[0]
    return c + sol[0] * e1 + sol[1] * e2


def set_grip(side='R', file=None, clip=None, time=None):
    """The set's grip in its hand's frame: (centre in set units, unit axis toward the index finger, the
    hand-to-middle-finger length). The right hand holds the same curl in every clip (read on the walk's first key);
    the left is read where it holds the axe's haft (LEFT_GRIP_FROM)."""
    file, clip = file or CARRY_FROM[0], clip or CARRY_FROM[1]
    source = Source.get(file)
    model, nodes = source.model, source.glb.json['nodes']
    index = {nodes[j].get('name'): j for j in range(len(nodes))}
    world = model.world(model.sample(clip, source.times(clip)[0] if time is None else time))

    def at(name):
        return TURN @ world[index[name]][:3, 3]
    f = f'B_{side}_Finger'
    centres = np.array([circle_centre(np.array([at(f'{f}{i}'), at(f'{f}{i}1'), at(f'{f}{i}2')])) for i in (1, 2, 3, 4)])
    mean = centres.mean(0)
    axis = np.linalg.svd(centres - mean)[2][0]
    if np.dot(at(f'{f}1') - at(f'{f}4'), axis) < 0:
        axis = -axis
    hand = TURN @ rotation_part(world[index[f'B_{side}_Hand']])
    return hand.T @ (mean - at(f'B_{side}_Hand')), hand.T @ axis, float(np.linalg.norm(at(f'{f}2') - at(f'B_{side}_Hand')))


def frame_world_rotation(rotations, bone):
    """World rotation of one of our bones from a frame's local rotations."""
    chain = []
    while bone != 'Motion':
        chain.append(bone)
        bone = PARENT[bone]
    result = np.eye(3)
    for name in reversed(chain):
        result = result @ rotations[name]
    return result


def eye_piece(P, T, tri_comp, bone_of):
    head = [k for k, b in bone_of.items() if b == 'B_Head' and (tri_comp == k).sum() <= EYE_MAX_TRIANGLES]
    return max(head, key=lambda k: P[np.unique(T[tri_comp == k])][:, 2].mean())


def rotation_part(matrix):
    linear = matrix[:3, :3]
    return linear / np.linalg.norm(linear, axis=0, keepdims=True)


def swing(a, b):
    """The least rotation taking unit a to unit b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v = np.cross(a, b)
    c = float(np.dot(a, b))
    if np.linalg.norm(v) < 1e-9:
        if c > 0:
            return np.eye(3)
        axis = np.cross(a, [1.0, 0.0, 0.0])
        axis = axis if np.linalg.norm(axis) > 1e-6 else np.cross(a, [0.0, 1.0, 0.0])
        axis /= np.linalg.norm(axis)
        return 2 * np.outer(axis, axis) - np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k * (1 / (1 + c))


def quat(m):
    q = glb_pose.matrix_quaternion(np.vstack([np.hstack([m, [[0], [0], [0]]]), [0, 0, 0, 1]]))
    return np.asarray(q, dtype=np.float64)


class Source:
    """One set file: its rest frames and posed frames, turned to face +z."""
    cache = {}

    def __init__(self, name):
        self.glb = glb_pose.Glb(SET / name)
        self.model = glb_pose.Model(self.glb)
        nodes = self.glb.json['nodes']
        self.index = {nodes[j]['name']: j for j in self.model.joints}

    @classmethod
    def get(cls, name):
        if name not in cls.cache:
            cls.cache[name] = Source(name)
        return cls.cache[name]

    def frames(self, local):
        world = self.model.world(local)
        rotations = {name: TURN @ rotation_part(world[j]) for name, j in self.index.items()}
        positions = {name: TURN @ world[j][:3, 3] for name, j in self.index.items()}
        return rotations, positions

    def rest(self):
        return self.frames({})

    def times(self, clip):
        return self.model.clip_times(clip)

    def pose(self, clip, time):
        return self.frames(self.model.sample(clip, time))


ATTACK_IN = 0.233     # the chop's wind-up passes the upright carry here (pole pitch 81): blend from Standing into it
ATTACK_OUT = 1.3      # from the guard after the blow back to the Standing carry by the clip's end
POLE_SPAN = (-0.36, 0.44)    # where the left hand may hold the pole (saw.py: -0.4 .. 0.5 around the right grip)
HOLD_FULL, HOLD_NONE = 0.12, 0.19    # left palm off the pole: within the first the IK holds the haft, past the second not


def smoothstep(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def slerp_matrix(a, b, t):
    qa, qb = quat(a), quat(b)
    if qa @ qb < 0:
        qb = -qb
    return glb_pose.quaternion_matrix(glb_pose.slerp(qa, qb, t))[:3, :3]


def blend_frames(a, b, t):
    return {bone: slerp_matrix(a[0][bone], b[0][bone], t) for bone in a[0]}, a[1] + (b[1] - a[1]) * t


def forward(frame, rest_local):
    """World rotations and joint positions of our bones in a frame (the pelvis at its keyed translation)."""
    rotations, pelvis = frame
    world_rot, world_pos = {'Motion': np.eye(3)}, {'Motion': np.zeros(3)}
    for bone in JOINTS:
        parent = PARENT[bone]
        world_rot[bone] = world_rot[parent] @ rotations[bone]
        world_pos[bone] = pelvis if bone == 'B_Pelvis' else world_pos[parent] + world_rot[parent] @ rest_local[bone][0]
    return world_rot, world_pos


def two_bone(shoulder, elbow, wrist, target):
    """New elbow for a wrist target, keeping the arm's bend plane (shoulder, target, old elbow)."""
    a, b = np.linalg.norm(elbow - shoulder), np.linalg.norm(wrist - elbow)
    direction = target - shoulder
    d = np.clip(np.linalg.norm(direction), abs(a - b) + 1e-4, a + b - 1e-4)
    direction /= np.linalg.norm(direction)
    bend = elbow - shoulder
    bend -= (bend @ direction) * direction
    bend = bend / np.linalg.norm(bend) if np.linalg.norm(bend) > 1e-6 else np.cross(direction, [0, 0, 1])
    along = (a * a - b * b + d * d) / (2 * d)
    return shoulder + along * direction + np.sqrt(max(a * a - along * along, 0.0)) * bend, \
        shoulder + d * direction


def attack_from_carry(animations, rest_local, sockets, curls):
    """The chop starts and ends in the Standing carry, and the left hand holds the haft while it is near it."""
    names = [a[0] for a in animations]
    _, _, stand = animations[names.index('Standing')]
    index = names.index('Attack')
    _, times, frames = animations[index]
    carry = stand[0]
    entry = frames[int(np.argmin([abs(t - ATTACK_IN) for t in times]))]
    end = times[-1]
    out = []
    for time, frame in zip(times, frames):
        if time < ATTACK_IN:
            frame = blend_frames(carry, entry, smoothstep(time / ATTACK_IN))
        elif time > ATTACK_OUT:
            frame = blend_frames(frame, carry, smoothstep((time - ATTACK_OUT) / (end - ATTACK_OUT)))
        out.append(hold_haft(frame, rest_local, sockets, curls['L']))
    animations[index] = ('Attack', times, out)
    # Every other frame: the right hand closed on the pole, the left open.
    for name, times, frames in animations:
        for rotations, _ in frames:
            for side, c in curls.items():
                for r, bone in enumerate(c['names']):
                    if bone not in rotations:
                        rotations[bone] = fingers.rotation(c['curl_axis'], c['angles'][r] if side == 'R' else 0.0)


def hold_haft(frame, rest_local, sockets, left):
    _, saw_t, saw_r = sockets['Socket_Saw']
    _, palm_t, _ = sockets['Socket_Grip_Left']
    world_rot, world_pos = forward(frame, rest_local)
    hand = world_rot['B_R_Hand']
    grip = world_pos['B_R_Hand'] + hand @ saw_t
    axis = hand @ saw_r[:, 1]
    palm = world_pos['B_L_Hand'] + world_rot['B_L_Hand'] @ palm_t
    along = np.clip((palm - grip) @ axis, *POLE_SPAN)
    closest = grip + along * axis
    off = np.linalg.norm(palm - closest)
    weight = smoothstep((HOLD_NONE - off) / (HOLD_NONE - HOLD_FULL))
    rotations = dict(frame[0])
    for r, bone in enumerate(left['names']):
        rotations[bone] = fingers.rotation(left['curl_axis'], weight * left['angles'][r])
    if weight <= 0:
        return rotations, frame[1]
    target_palm = palm + weight * (closest - palm)
    shoulder, elbow, wrist = world_pos['B_L_UpperArm'], world_pos['B_L_Forearm'], world_pos['B_L_Hand']
    target_wrist = target_palm - (palm - wrist)
    new_elbow, new_wrist = two_bone(shoulder, elbow, wrist, target_wrist)
    upper = swing(elbow - shoulder, new_elbow - shoulder) @ world_rot['B_L_UpperArm']
    moved_wrist = new_elbow + swing(elbow - shoulder, new_elbow - shoulder) @ (wrist - elbow)
    fore = swing(moved_wrist - new_elbow, new_wrist - new_elbow) @ swing(elbow - shoulder, new_elbow - shoulder) \
        @ world_rot['B_L_Forearm']
    rotations['B_L_UpperArm'] = world_rot['B_L_Clavicle'].T @ upper
    rotations['B_L_Forearm'] = upper.T @ fore
    rotations['B_L_Hand'] = fore.T @ world_rot['B_L_Hand']
    return rotations, frame[1]


def finger_bones(P, T, tri_comp, bone_of, joints, rest_rot):
    """Three finger-row bones per hand (fingers.py); adds them to BONES, PARENT, joints, rest_rot and the labels.
    Returns per side: names, axis (hand-local), closed angles, the pole's centre (hand-local) and the solve's numbers."""
    curls = {}
    for side, palm, source in (('R', 1.0, CARRY_FROM + (None,)), ('L', -1.0, LEFT_GRIP_FROM)):
        hand = f'B_{side}_Hand'
        _, axis, _ = set_grip(side, *source)
        axis = axis / np.linalg.norm(axis)
        pieces = [k for k, b in bone_of.items() if b == hand]
        local = (P - joints[hand]) @ rest_rot[hand]
        rows = fingers.rows_of(local, tri_comp, T, pieces, palm)
        vertices = np.unique(T[np.isin(tri_comp, pieces)])
        vertex_row = np.full(len(P), -1)
        for k, r in rows.items():
            if r is not None:
                vertex_row[np.unique(T[tri_comp == k])] = r
        row0 = local[vertex_row == 0]
        half = float(np.median([np.ptp(local[np.unique(T[tri_comp == k])][:, 2]) for k, r in rows.items()
                                if r is not None])) / 2
        _, angles, centre, row_joints, inside, gaps = fingers.solve(local[vertices], vertex_row[vertices], axis,
                                                                    row0[:, 1].min(), row0[:, 2].mean(), half, palm)
        names = [f'B_{side}_{row}' for row in fingers.ROWS]
        for i, name in enumerate(names):
            PARENT[name] = hand if i == 0 else names[i - 1]
            BONES.append(name)
            joints[name] = joints[hand] + rest_rot[hand] @ row_joints[i]
            rest_rot[name] = rest_rot[hand]
        for k, r in rows.items():
            if r is not None:
                bone_of[k] = names[r]
        curls[side] = {'names': names, 'axis': axis, 'curl_axis': palm * axis, 'angles': angles, 'centre': centre, 'inside': inside,
                       'gaps': gaps}
        print(f'{side} fingers: closed {np.degrees(angles).round(1)} degrees, pole centre {np.round(centre, 4)}, '
              f'inside {inside}, gaps {np.round(np.array(gaps) * 320, 2)} units')
    return curls


def label_pieces(P, T, tri_comp, count):
    vertex_comp = np.zeros(len(P), np.int64)
    vertex_comp[T.reshape(-1)] = np.repeat(tri_comp, 3)
    bone_of = {}
    for bone, pieces in LABELS.items():
        for piece in pieces:
            bone_of[piece] = bone
    centres = {k: P[np.unique(T[tri_comp == k])].mean(0) for k in range(count)}
    for k, c in centres.items():
        if k not in bone_of and abs(c[0]) > HAND_X and c[1] < HAND_BELOW_Y:
            bone_of[k] = 'B_R_Hand' if c[0] < 0 else 'B_L_Hand'
    named = np.array(sorted(bone_of))
    named_vertices = np.flatnonzero(np.isin(vertex_comp, named))
    tree = cKDTree(P[named_vertices])
    for k in range(count):
        if k in bone_of:
            continue
        verts = np.unique(T[tri_comp == k])
        distance, nearest = tree.query(P[verts])
        bone_of[k] = bone_of[int(vertex_comp[named_vertices[nearest[int(distance.argmin())]]])]
    return bone_of


def transfer_labels(P, T, tri_comp, count, reference):
    """Each piece of a reduced mesh takes the bone most of its vertices are nearest to on the original."""
    RP, RT = load(reference)
    r_comp, r_count = components(RP, RT)
    r_bone = label_pieces(RP, RT, r_comp, r_count)
    vertex_bone = np.empty(len(RP), dtype=object)
    for k, bone in r_bone.items():
        vertex_bone[np.unique(RT[r_comp == k])] = bone
    used = np.unique(RT.reshape(-1))
    tree = cKDTree(RP[used])
    bone_of = {}
    for k in range(count):
        verts = np.unique(T[tri_comp == k])
        _, nearest = tree.query(P[verts])
        names, votes = np.unique(vertex_bone[used[nearest]].astype(str), return_counts=True)
        bone_of[k] = str(names[int(votes.argmax())])
    return bone_of


def main():
    args, options = [], {}
    argv = sys.argv[1:]
    while argv:
        item = argv.pop(0)
        if item.startswith('--'):
            options[item[2:]] = argv.pop(0)
        else:
            args.append(item)
    source_path, out = args[0], Path(args[1])
    P, T = load(source_path)
    tri_comp, count = components(P, T)
    if len(args) > 2:
        bone_of = transfer_labels(P, T, tri_comp, count, args[2])
        floor = load(args[2])[0][:, 1].min()
    else:
        bone_of = label_pieces(P, T, tri_comp, count)
        floor = P[:, 1].min()
    # Put the floor at y = 0 and the pelvis over the origin.
    shift = np.array([-JOINTS['B_Pelvis'][0], -floor, -JOINTS['B_Pelvis'][2]])
    P = P + shift
    joints = {name: np.array(p) + shift for name, p in JOINTS.items()}
    joints['Motion'] = np.zeros(3)
    hand_centre = {}
    for side, bone in (('R', 'B_R_Hand'), ('L', 'B_L_Hand')):
        pieces = [k for k, b in bone_of.items() if b == bone]
        hand_centre[bone] = P[np.unique(T[np.isin(tri_comp, pieces)])].mean(0)

    staff = Source.get('2Hand Staff.glb')
    src_rot, src_pos = staff.rest()
    rest_rot = {'Motion': np.eye(3)}
    for bone in JOINTS:
        if bone in AIM:
            ours = joints[AIM[bone]] - joints[bone]
            theirs = src_pos[AIM[bone]] - src_pos[bone]
        elif bone in HAND_AIM_SOURCE:
            ours = hand_centre[bone] - joints[bone]
            theirs = src_pos[HAND_AIM_SOURCE[bone]] - src_pos[bone]
        else:
            rest_rot[bone] = src_rot[bone]
            continue
        rest_rot[bone] = swing(theirs, ours) @ src_rot[bone]
    hip_ratio = joints['B_Pelvis'][1] / src_pos['B_Pelvis'][1]
    curls = finger_bones(P, T, tri_comp, bone_of, joints, rest_rot)

    # Rest locals.
    rest_local = {}
    for bone in BONES:
        if bone == 'Motion':
            rest_local[bone] = (np.zeros(3), np.eye(3))
            continue
        parent = PARENT[bone]
        rest_local[bone] = (rest_rot[parent].T @ (joints[bone] - joints[parent]), rest_rot[parent].T @ rest_rot[bone])

    def locals_from(rotations, positions, pelvis_shift=None):
        """Local rotations of our bones from the set's world frames; the pelvis translation from its path."""
        out_rot = {}
        for bone in JOINTS:
            parent = PARENT[bone]
            parent_world = np.eye(3) if parent == 'Motion' else rotations[parent]
            out_rot[bone] = parent_world.T @ rotations[bone]
        pelvis = positions['B_Pelvis'] * hip_ratio
        return out_rot, pelvis

    animations = []

    def sample_clip(source, clip):
        times = source.times(clip)
        t0 = times[0]
        frames = []
        for time in times:
            rotations, positions = source.pose(clip, time)
            frames.append(locals_from(rotations, positions))
        return [t - t0 for t in times], frames

    for name, file, clip in CLIPS:
        times, frames = sample_clip(Source.get(file), clip)
        animations.append((name, times, frames))
        if name == 'Death':
            last = frames[-1]
            animations.append(('Dead', [0.0, DEAD_SECONDS], [last, last]))
    # Standing: the upright idle with the walk's mean right arm (the pole carried at the chest).
    walk_times, walk_frames = sample_clip(Source.get(CARRY_FROM[0]), CARRY_FROM[1])
    carry = {}
    for bone in CARRY_BONES:
        quats = np.array([quat(frame[0][bone]) for frame in walk_frames])
        quats *= np.sign(quats @ quats[0])[:, None]
        mean = quats.mean(0)
        carry[bone] = glb_pose.quaternion_matrix(mean / np.linalg.norm(mean))[:3, :3]
    stand_times, stand_frames = sample_clip(Source.get(STANDING[0]), STANDING[1])
    for rotations, _ in stand_frames:
        rotations.update(carry)
    animations.insert(0, ('Standing', stand_times, stand_frames))

    # Sockets (docstring): bone, local translation, local rotation.
    grip_axis = curls['R']['axis']
    stand_hand = frame_world_rotation(stand_frames[0][0], 'B_R_Hand')
    y = grip_axis / np.linalg.norm(grip_axis)
    z = stand_hand.T @ SAW_FORWARD
    z = z - (z @ y) * y
    z /= np.linalg.norm(z)
    sockets = {'Socket_Saw': ('B_R_Hand', curls['R']['centre'], np.column_stack([np.cross(y, z), y, z])),
               'Socket_Grip_Left': ('B_L_Hand', curls['L']['centre'], np.eye(3))}
    eye = eye_piece(P, T, tri_comp, bone_of)
    eye_centre = P[np.unique(T[tri_comp == eye])].mean(0)
    for name, bone, point in (('Socket_Palm_Left', 'B_L_Hand', hand_centre['B_L_Hand']),
                              ('Socket_Eye', 'B_Head', eye_centre)):
        sockets[name] = (bone, rest_rot[bone].T @ (point - joints[bone]), rest_rot[bone].T)
    attack_from_carry(animations, rest_local, sockets, curls)
    eye_faces = tri_comp == eye
    P = seat_chips(P, T, tri_comp, bone_of, eye)
    write_glb(out, P, T, eye_faces, tri_comp, bone_of, joints, rest_rot, rest_local, animations, source_path, sockets,
              options)
    report = {'joints': {k: np.round(v, 4).tolist() for k, v in joints.items()}, 'hip_ratio': hip_ratio,
              'labels': {str(k): v for k, v in sorted(bone_of.items())}, 'eye_piece': int(eye),
              'fingers': {side: {'closed_degrees': np.degrees(c['angles']).round(1).tolist(), 'inside': c['inside'],
                                 'gaps': np.round(c['gaps'], 4).tolist()} for side, c in curls.items()},
              'sockets': {name: {'bone': bone, 'translation': np.round(t, 5).tolist()}
                          for name, (bone, t, _) in sockets.items()},
              'clips': {name: round(times[-1], 4) for name, times, _ in animations}}
    out.with_suffix('.json').write_text(json.dumps(report, indent=1))
    print('wrote', out, {name: round(times[-1], 3) for name, times, _ in animations})


def seat_chips(P, T, tri_comp, bone_of, eye, small=60, tiny=16, gap=0.006, reach=0.02):
    """Chips and tufts (pieces under `small` triangles, not the eye, not on a hand, finger or foot bone) that sit on
    the wrong bone or float free (the detached-parts audit, 2026-12-05). A chip within `gap` (6 mm on the 1.0-tall
    body) of a large piece of its own bone, or of any large piece, keeps its bone (giving such a chip the bone of the
    surface it touched moved two right-shoulder plates onto the chest, and the audit then found the whole right arm
    floating 30-90 mm off the body); a tiny one
    (`tiny` triangles or fewer) farther than `reach` (2 cm) from its own bone's surface is collapsed to its centre,
    unseen (its faces and layout corners stay: the paid layout's face count). A tuft hovering under 2 cm over its own
    bone rides it and stays. (Taking the nearest bone within 2 cm for every chip pulled elbow plates off the arm.)"""
    sizes = np.bincount(tri_comp)
    large_faces = np.flatnonzero(sizes[tri_comp] >= small)
    # The large pieces' surface, sampled densely (a 6 x 6 barycentric grid per triangle), so the gap is to the surface
    # and not to its sparse vertices.
    grid = np.array([(i, j) for i in range(7) for j in range(7 - i)], float) / 6
    bary = np.column_stack([grid, 1 - grid.sum(1)])
    samples = np.einsum('sk,fkd->fsd', bary, P[T[large_faces]]).reshape(-1, 3)
    sample_bone = np.repeat(np.array([bone_of[int(k)] for k in tri_comp[large_faces]]), len(bary))
    tree = cKDTree(samples)
    own_trees = {bone: cKDTree(samples[sample_bone == bone]) for bone in np.unique(sample_bone)}
    P = P.copy()
    hidden = []
    for k in np.flatnonzero(sizes < small):
        bone = bone_of[k]
        if k == eye or any(word in bone for word in ('Hand', 'Fing', 'Foot', 'Toe')):
            continue
        vertices = np.unique(T[tri_comp == k])
        own = own_trees[bone].query(P[vertices])[0].min() if bone in own_trees else np.inf
        if own <= gap:
            continue
        distance = tree.query(P[vertices])[0]
        if distance.min() <= gap:
            continue                  # rebinding these (shoulder plates touching the chest) cut the right arm loose
        if sizes[k] <= tiny and own > reach:
            P[vertices] = P[vertices].mean(0)
            hidden.append(f'{k} ({sizes[k]} t, {distance.min() * 1000:.0f} mm, {bone})')
    print(f'chips: {len(hidden)} tiny free ones collapsed ({", ".join(hidden)})')
    return P


def write_glb(out, P, T, eye_faces, tri_comp, bone_of, joints, rest_rot, rest_local, animations, source_path, sockets,
              options):
    source = glb_pose.Glb(source_path)
    primitive = source.json['meshes'][0]['primitives'][0]
    normals = source.accessor(primitive['attributes']['NORMAL']) if 'NORMAL' in primitive['attributes'] else None
    bone_index = {bone: i for i, bone in enumerate(BONES)}
    vertex_bone = np.zeros(len(P), np.int64)
    for k, bone in bone_of.items():
        vertex_bone[np.unique(T[tri_comp == k])] = bone_index[bone]
    doc = {'asset': {'version': '2.0', 'generator': 'kr_arborist_claude/scripts/rig.py'}, 'scene': 0,
           'scenes': [{'nodes': [0]}], 'nodes': [], 'meshes': [], 'skins': [], 'animations': [], 'accessors': [],
           'bufferViews': [], 'buffers': [{'byteLength': 0}],
           'materials': [{'name': 'Arborist', 'pbrMetallicRoughness': {'baseColorFactor': [0.82, 0.8, 0.74, 1.0],
                                                                      'metallicFactor': 0.0,
                                                                      'roughnessFactor': 0.7}},
                         # The lens: signal cyan #5ee0e6 (linear 0.11, 0.75, 0.79), self-lit (emission.py adds the pulse).
                         {'name': 'Arborist_Eye', 'pbrMetallicRoughness': {'baseColorFactor': [0.11, 0.75, 0.79, 1.0],
                                                                          'metallicFactor': 0.0,
                                                                          'roughnessFactor': 0.3},
                          'emissiveFactor': [0.11, 0.75, 0.79]}]}
    blob = bytearray()

    def accessor(values, kind, component=5126, target=None, minmax=False):
        values = np.ascontiguousarray(values)
        blob.extend(b'\0' * (-len(blob) % 4))
        view = {'buffer': 0, 'byteOffset': len(blob), 'byteLength': values.nbytes}
        if target:
            view['target'] = target
        doc['bufferViews'].append(view)
        blob.extend(values.tobytes())
        entry = {'bufferView': len(doc['bufferViews']) - 1, 'componentType': component, 'count': len(values),
                 'type': kind}
        if minmax:
            flat = values.reshape(len(values), -1)
            entry['min'] = flat.min(0).tolist()
            entry['max'] = flat.max(0).tolist()
        doc['accessors'].append(entry)
        return len(doc['accessors']) - 1

    # Nodes: 0 root, 1 mesh, 2.. bones.
    doc['nodes'].append({'name': 'Arborist', 'children': [1, 2]})
    doc['nodes'].append({'name': 'Arborist_Body', 'mesh': 0, 'skin': 0})
    node_of = {bone: 2 + i for i, bone in enumerate(BONES)}
    socket_of = {name: 2 + len(BONES) + i for i, name in enumerate(sockets)}
    for bone in BONES:
        translation, rotation = rest_local[bone]
        node = {'name': bone, 'translation': translation.tolist(), 'rotation': quat(rotation).tolist()}
        children = [node_of[b] for b in BONES if b != 'Motion' and PARENT[b] == bone]
        children += [socket_of[name] for name, (carrier, _, _) in sockets.items() if carrier == bone]
        if children:
            node['children'] = children
        doc['nodes'].append(node)
    for name, (_, translation, rotation) in sockets.items():
        doc['nodes'].append({'name': name, 'translation': np.asarray(translation).tolist(),
                             'rotation': quat(rotation).tolist()})
    # Closed parts that wind inward (three 6-8 triangle chips of the reduction, volume about 0) turn outward, their
    # layout corners with them, so check_winding passes; the face count and order stay the layout's.
    flip = inward_faces(P, T, tri_comp)
    T = T.copy()
    T[flip] = T[flip][:, ::-1]
    # Faces in this order: the body, then the eye (layout.py builds its mesh the same way).
    groups = [T[~eye_faces], T[eye_faces]]
    uv = None
    if 'layout' in options:
        layout = np.load(options['layout'])
        uv = layout['uv'].copy()
        if len(uv) != len(T):
            raise ValueError(f'layout has {len(uv)} faces, the mesh {len(T)}')
        flip_in_order = np.concatenate([flip[~eye_faces], flip[eye_faces]])
        uv[flip_in_order] = uv[flip_in_order][:, ::-1]
        uv = [uv[:len(groups[0])], uv[len(groups[0]):]]
        textures = Path(options['textures'])
        material = doc['materials'][0]
        material['pbrMetallicRoughness'] = {'baseColorTexture': {'index': 0}, 'metallicRoughnessTexture': {'index': 1},
                                            'metallicFactor': 1.0, 'roughnessFactor': 1.0}
        material['normalTexture'] = {'index': 2}
        doc['samplers'] = [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}]
        doc['images'], doc['textures'] = [], []
        for i, name in enumerate(('base', 'orm', 'normal')):
            data = (textures / f'{name}.png').read_bytes()
            blob.extend(b'\0' * (-len(blob) % 4))
            doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(data)})
            blob.extend(data)
            doc['images'].append({'name': f'Arborist_{name}', 'mimeType': 'image/png',
                                  'bufferView': len(doc['bufferViews']) - 1})
            doc['textures'].append({'sampler': 0, 'source': i})
    primitives = []
    for g, (faces, material) in enumerate(zip(groups, (0, 1))):
        if uv is None:
            used, local = np.unique(faces.reshape(-1), return_inverse=True)
            corners_uv = None
        else:
            key = np.column_stack([faces.reshape(-1), np.round(uv[g].reshape(-1, 2) * 2 ** 20)])
            _, first, local = np.unique(key, axis=0, return_index=True, return_inverse=True)
            used = faces.reshape(-1)[first]
            corners_uv = uv[g].reshape(-1, 2)[first]
        attributes = {'POSITION': accessor(P[used].astype(np.float32), 'VEC3', target=34962, minmax=True)}
        if normals is not None:
            attributes['NORMAL'] = accessor(normals[used].astype(np.float32), 'VEC3', target=34962)
        if corners_uv is not None:
            attributes['TEXCOORD_0'] = accessor(corners_uv.astype(np.float32), 'VEC2', target=34962)
        joints_attr = np.zeros((len(used), 4), np.uint16)
        joints_attr[:, 0] = vertex_bone[used]
        weights = np.zeros((len(used), 4), np.float32)
        weights[:, 0] = 1.0
        attributes['JOINTS_0'] = accessor(joints_attr, 'VEC4', component=5123, target=34962)
        attributes['WEIGHTS_0'] = accessor(weights, 'VEC4', target=34962)
        indices = accessor(local.reshape(-1).astype(np.uint32), 'SCALAR', component=5125, target=34963)
        primitives.append({'attributes': attributes, 'indices': indices, 'material': material})
    doc['meshes'].append({'name': 'Arborist_Body', 'primitives': primitives})
    inverse = []
    for bone in BONES:
        world = np.eye(4)
        world[:3, :3] = rest_rot[bone]
        world[:3, 3] = joints[bone]
        inverse.append(np.linalg.inv(world).T.reshape(-1))
    doc['skins'].append({'joints': [node_of[b] for b in BONES], 'skeleton': node_of['Motion'],
                         'inverseBindMatrices': accessor(np.array(inverse, np.float32), 'MAT4')})
    for name, times, frames in animations:
        animation = {'name': name, 'channels': [], 'samplers': []}
        time_accessor = accessor(np.array(times, np.float32).reshape(-1, 1), 'SCALAR', minmax=True)
        for bone in BONES[1:]:
            quats = np.array([quat(frame[0][bone]) for frame in frames])
            for i in range(1, len(quats)):
                if quats[i] @ quats[i - 1] < 0:
                    quats[i] = -quats[i]
            animation['samplers'].append({'input': time_accessor, 'output': accessor(quats.astype(np.float32), 'VEC4'),
                                          'interpolation': 'LINEAR'})
            animation['channels'].append({'sampler': len(animation['samplers']) - 1,
                                          'target': {'node': node_of[bone], 'path': 'rotation'}})
        pelvis = np.array([frame[1] for frame in frames], np.float32)
        animation['samplers'].append({'input': time_accessor, 'output': accessor(pelvis, 'VEC3'),
                                      'interpolation': 'LINEAR'})
        animation['channels'].append({'sampler': len(animation['samplers']) - 1,
                                      'target': {'node': node_of['B_Pelvis'], 'path': 'translation'}})
        doc['animations'].append(animation)
    blob.extend(b'\0' * (-len(blob) % 4))
    doc['buffers'][0]['byteLength'] = len(blob)
    glb = glb_pose.Glb.__new__(glb_pose.Glb)
    glb.json, glb.bin = doc, blob
    out.parent.mkdir(parents=True, exist_ok=True)
    glb.write(out)


if __name__ == '__main__':
    main()
