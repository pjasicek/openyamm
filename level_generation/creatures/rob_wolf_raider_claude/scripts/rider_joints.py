"""Rider joints in its own seated pose (G3, source-frame route: rest = the mesh's pose), no Blender, no auto-rig.
Two independent estimates per limb joint (rider_joints_parts.py), composed, symmetrised and checked to lie inside:
  A  ring centres: limb centrelines from plane sections; elbow = split of the arm centreline into two straight runs
     (closest approach of the two lines when the bend is over 20 degrees), wrist = the narrowest ring, knee = closest
     approach of the thigh and calf lines, ankle = the narrowest calf ring, shoulder = the upper-arm axis one radius
     above the armpit, hip = the thigh axis one thigh radius inside its root.
  B  landmarks: olecranon and kneecap (moved in by the joint's ring radius), the flat palm's start (wrist), the
     acromion (shoulder top, less one radius), the pelvis width (hip centres at 0.6 of the iliac half-width, one thigh
     radius above the seat), the calf and foot lines (ankle).
Composition: the mean of A and B (gaps are reported); shoulders and hips mirrored about the midline and averaged;
both sides' upper arms, forearms, thighs and calves get the mean length along their own direction. The trunk joints
(pelvis between the hips; spine and head at the RPG set's own proportions between pelvis and neck; neck = mean of
the source proportion from the shoulder line and the neck base where the trunk section shrinks) sit halfway between
the front and back skin at the midline. The left foot is not in the mesh (the leg ends in the wolf's flank above
the ankle): B_L_Foot continues the left calf at the right calf's length and the left toe mirrors the right one.
Writes work/rider_joints_v1.json and the X-ray review/rider_v1/xray_joints_{front,right,left,top}.png.
Args: none."""
import json
import os
import subprocess
import sys

import numpy as np

import rider_geom as G
import rider_joints_parts as JP

D = G.load_dump()
co, tris, piece, group = D['co'], D['tris'], D['piece'], D['group']
rider = group == 3
P4 = rider & (piece == 4)
P0 = rider & (piece == 0)
T4 = tris[P4[tris].all(1)]
T0 = tris[P0[tris].all(1)]
SRCP = G.p('work', 'source_rest.json')
if not os.path.exists(SRCP):
    SRCP = os.path.join(G.N, '..', 'mm8_m592_claude', 'work', 'source_rest.json')
SRC = json.load(open(SRCP))
S = {k: np.array(v['head']) for k, v in SRC.items()}
notes = []


def horiz(T, z):
    return G.section(co, T, np.array([0, 0, z]), np.array([0, 0, 1.0]))


mids = []
for z in np.arange(2.42, 2.70, 0.02):
    L = [l for l in horiz(T4, z) if l['closed'] and abs(l['centroid'][0]) < 0.2 and l['radius'] > 0.2]
    if L:
        pts = max(L, key=lambda l: l['radius'])['pts']
        mids.append((pts[:, 0].min() + pts[:, 0].max()) / 2)
x0 = float(np.median(mids))


def trunk_loop(z):
    """The trunk's section at height z: the largest loop near the midline, behind the hands and the horn."""
    L = [l for T in (T4, T0) for l in horiz(T, z)
         if l['closed'] and abs(l['centroid'][0] - x0) < 0.2 and l['centroid'][1] > 0.0 and l['radius'] > 0.12]
    return max(L, key=lambda l: l['radius']) if L else None


def trunk_centre(z):
    lp = trunk_loop(z)
    k = 1
    while lp is None and k < 12:
        # the gap between the trousers and the torso is under the belt (another piece): the nearest height with a
        # trunk section gives the depth
        lp = trunk_loop(z - 0.01 * k) or trunk_loop(z + 0.01 * k)
        k += 1
    if lp is None:
        raise RuntimeError(f'no trunk section near z {z:.3f}')
    band = lp['pts'][np.abs(lp['pts'][:, 0] - x0) < 0.08]
    return np.array([x0, (band[:, 1].min() + band[:, 1].max()) / 2, z])


z_neck_base = None
for z in np.arange(2.95, 3.3, 0.01):
    lp = trunk_loop(z)
    if lp is not None and lp['radius'] < 0.2:
        z_neck_base = float(z)
        break
neck_r = np.array([(z, trunk_loop(z)['radius']) for z in np.arange(z_neck_base, z_neck_base + 0.25, 0.01)])
z_neck_narrow = float(neck_r[np.argmin(neck_r[:, 1]), 0])

ARM = {s: JP.arm(co, T4, x0, sg) for s, sg in (('R', -1), ('L', 1))}
LEG = {s: JP.leg(co, T0, x0, sg, co[P0]) for s, sg in (('R', -1), ('L', 1))}
# hips: A on the thigh axis one thigh radius inside its root; B at 0.6 of the pelvis half-width, one thigh radius
# above the seat skin under it
hw = []
for z in np.arange(2.15, 2.36, 0.02):
    lp = trunk_loop(z)
    if lp is not None:
        hw.append(float(np.abs(lp['pts'][:, 0] - x0).max()))
pelvis_hw = float(max(hw))
for s, sg in (('R', -1), ('L', 1)):
    L_ = LEG[s]
    # A: the centre of the leg's sagittal section through the thigh root (where the thigh merges into the pelvis)
    root = L_['thigh_root']
    lps = [l for l in G.section(co, T0, root, np.array([1.0, 0, 0])) if l['closed']]
    L_['hipA'] = min(lps, key=lambda l: np.linalg.norm(l['centroid'] - root))['centroid']
    # B: the pelvis width landmark (hip centres at 0.6 of the iliac half-width), one thigh radius above the seat
    xh = x0 + sg * 0.6 * pelvis_hw
    yh = L_['hipA'][1]
    col = co[P0][(np.abs(co[P0][:, 0] - xh) < 0.06) & (np.abs(co[P0][:, 1] - yh) < 0.06)]
    seat = col[np.argmin(col[:, 2])]
    L_['seat'] = seat
    L_['hipB'] = np.array([xh, yh, seat[2] + L_['r_thigh']])


def mirror(v):
    return np.array([2 * x0 - v[0], v[1], v[2]])


def mean2(a, b):
    return (np.asarray(a) + np.asarray(b)) / 2


J, EST, GAPS = {}, {}, {}
for s in 'RL':
    A_, L_ = ARM[s], LEG[s]
    pairs = [('UpperArm', A_['shoulderA'], A_['shoulderB']), ('Forearm', A_['elbowA'], A_['elbowB']),
             ('Hand', A_['wristA'], A_['wristB']), ('Thigh', L_['hipA'], L_['hipB']),
             ('Calf', L_['kneeA'], L_['kneeB'])]
    if 'ankleA' in L_:
        pairs.append(('Foot', L_['ankleA'], L_['ankleB']))
    for nm, a, b in pairs:
        EST[f'B_{s}_{nm}'] = {'A': a, 'B': b}
        GAPS[f'B_{s}_{nm}'] = round(float(np.linalg.norm(a - b)), 4)
        J[f'B_{s}_{nm}'] = mean2(a, b)
for nm in ('UpperArm', 'Thigh'):
    J[f'B_R_{nm}'] = mean2(J[f'B_R_{nm}'], mirror(J[f'B_L_{nm}']))
    J[f'B_L_{nm}'] = mirror(J[f'B_R_{nm}'])
before = {}
CHAIN = {'Forearm': ['Hand'], 'Hand': [], 'Calf': ['Foot']}
for a, b in (('UpperArm', 'Forearm'), ('Forearm', 'Hand'), ('Thigh', 'Calf')):
    La = float(np.linalg.norm(J[f'B_R_{b}'] - J[f'B_R_{a}']))
    Lb = float(np.linalg.norm(J[f'B_L_{b}'] - J[f'B_L_{a}']))
    before[a] = [round(La, 4), round(Lb, 4)]
    m = (La + Lb) / 2
    for s in 'RL':
        old = J[f'B_{s}_{b}'].copy()
        J[f'B_{s}_{b}'] = J[f'B_{s}_{a}'] + G.unit(old - J[f'B_{s}_{a}']) * m
        for c in CHAIN[b]:
            if f'B_{s}_{c}' in J:
                J[f'B_{s}_{c}'] = J[f'B_{s}_{c}'] + (J[f'B_{s}_{b}'] - old)
Lcalf = float(np.linalg.norm(J['B_R_Foot'] - J['B_R_Calf']))
before['Calf'] = [round(Lcalf, 4), None]
J['B_L_Foot'] = J['B_L_Calf'] + LEG['L']['calf_dir'] * Lcalf
notes.append('left foot not in the mesh (the left leg ends in the wolf flank at z %.2f): B_L_Foot continues the left '
             'calf at the right calf length' % LEG['L']['calf_end'][2])


def calf_frame(s):
    """x = +X made normal to the calf, z down the calf, y = z cross x (the same handedness on both sides)."""
    zc = G.unit(J[f'B_{s}_Foot'] - J[f'B_{s}_Calf'])
    xc = G.unit(np.array([1.0, 0, 0]) - zc * zc[0])
    return np.column_stack([xc, np.cross(zc, xc), zc])


tipR = LEG['R']['toe_tip']
J['B_R_Toe0'] = J['B_R_Foot'] + (tipR - J['B_R_Foot']) * 0.7
loc = calf_frame('R').T @ (J['B_R_Toe0'] - J['B_R_Foot'])
loc[0] = -loc[0]
J['B_L_Toe0'] = J['B_L_Foot'] + calf_frame('L') @ loc
toe_tip_local = calf_frame('R').T @ (tipR - J['B_R_Foot'])
# trunk
J['B_Pelvis'] = mean2(J['B_R_Thigh'], J['B_L_Thigh'])
J['B_Pelvis'][1] = trunk_centre(J['B_Pelvis'][2])[1]
zp = J['B_Pelvis'][2]
zs = {k: S[k][2] for k in ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head', 'B_L_UpperArm')}
f = {k: (zs[k] - zs['B_Pelvis']) / (zs['B_Neck'] - zs['B_Pelvis']) for k in zs}
z_sh = J['B_R_UpperArm'][2]
zneckA = zp + (z_sh - zp) / f['B_L_UpperArm']
zneckB = z_neck_base
EST['B_Neck'] = {'A': trunk_centre(zneckA), 'B': trunk_centre(zneckB)}
GAPS['B_Neck'] = round(float(abs(zneckA - zneckB)), 4)
zn = (zneckA + zneckB) / 2
for k in ('B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head'):
    J[k] = trunk_centre(zp + f[k] * (zn - zp))
for s in 'RL':
    sh = J[f'B_{s}_UpperArm']
    kcl = abs(S['B_L_Clavicle'][0]) / abs(S['B_L_UpperArm'][0])
    J[f'B_{s}_Clavicle'] = np.array([x0 + (sh[0] - x0) * kcl, sh[1], sh[2]])
seat_z = float(min(LEG['R']['seat'][2], LEG['L']['seat'][2]))
J['B_Rider'] = np.array([x0, J['B_Pelvis'][1], seat_z])

# checks
inside = {}
for k, v in J.items():
    # limbs against their own piece; trunk joints against both trunk pieces (torso over trousers)
    if any(x in k for x in ('Thigh', 'Calf', 'Foot', 'Toe')):
        w = G.winding(v[None], co, T0)[0]
    elif any(x in k for x in ('Arm', 'Forearm', 'Hand')):
        w = G.winding(v[None], co, T4)[0]
    else:
        w = max(G.winding(v[None], co, T0)[0], G.winding(v[None], co, T4)[0])
    inside[k] = round(float(w), 3)
sym = {k[4:]: round(float(np.linalg.norm(mirror(J[k]) - J[k.replace('_R_', '_L_')])), 4) for k in J if '_R_' in k}
lengths = {}
for s in 'RL':
    for a, b in (('Clavicle', 'UpperArm'), ('UpperArm', 'Forearm'), ('Forearm', 'Hand'), ('Thigh', 'Calf'),
                 ('Calf', 'Foot'), ('Foot', 'Toe0')):
        lengths[f'{s}_{a}'] = round(float(np.linalg.norm(J[f'B_{s}_{b}'] - J[f'B_{s}_{a}'])), 4)
lean = float(np.degrees(np.arctan2(-(J['B_Neck'][1] - J['B_Pelvis'][1]), J['B_Neck'][2] - J['B_Pelvis'][2])))
BONES = [('B_Rider', 'B_Pelvis'), ('B_Pelvis', 'B_Spine'), ('B_Spine', 'B_Spine1'), ('B_Spine1', 'B_Spine2'),
         ('B_Spine2', 'B_Neck'), ('B_Neck', 'B_Head')]
for s in 'RL':
    BONES += [('B_Spine2', f'B_{s}_Clavicle'), (f'B_{s}_Clavicle', f'B_{s}_UpperArm'),
              (f'B_{s}_UpperArm', f'B_{s}_Forearm'), (f'B_{s}_Forearm', f'B_{s}_Hand'),
              ('B_Pelvis', f'B_{s}_Thigh'), (f'B_{s}_Thigh', f'B_{s}_Calf'), (f'B_{s}_Calf', f'B_{s}_Foot'),
              (f'B_{s}_Foot', f'B_{s}_Toe0')]
rnd = lambda v: [round(float(x), 4) for x in v]  # noqa: E731
arms = {}
for s in 'RL':
    A_ = ARM[s]
    arms[s] = {'r_upper': round(A_['r_up'], 4), 'r_elbow': round(A_['r_elbow'], 4), 'bend_deg': round(A_['bend_deg'], 1),
               'wrist_radius': round(float(A_['radius'][A_['wrist_i']]), 4),
               'up_dir': rnd(A_['up_dir']), 'fore_dir': rnd(A_['fore_dir']), 'hand_dir': rnd(A_['hand_dir']),
               'hand_end': rnd(A_['hand_end']), 'olecranon': rnd(A_['olecranon']),
               'shoulder_top': rnd(A_['shoulder_top']),
               'trace': [rnd(c) + [round(float(r), 4), round(float(a), 3) if i >= A_['wrist_i'] else None]
                         for i, (c, r, a) in enumerate(zip(A_['trace'], A_['radius'],
                                                           [0] * A_['wrist_i'] + list(A_['aspect'])))]}
legs = {}
for s in 'RL':
    L_ = LEG[s]
    legs[s] = {k: rnd(v) for k, v in L_.items() if isinstance(v, np.ndarray) and v.ndim == 1}
    legs[s].update({k: round(float(v), 4) for k, v in L_.items() if isinstance(v, float)})
out = {'joints': {k: rnd(v) for k, v in J.items()}, 'bones': BONES,
       'alt': {f'{k}_{e}': rnd(v) for k, d in EST.items() for e, v in d.items()},
       'estimate_gap': GAPS, 'inside_winding': inside, 'mirror_error': sym, 'lengths': lengths,
       'segment_lengths_before_equalising': before, 'trunk_lean_forward_deg': round(lean, 1),
       'midline_x': round(x0, 4), 'pelvis_halfwidth': round(pelvis_hw, 4),
       'neck': {'base_z': round(z_neck_base, 3), 'narrowest_z': round(z_neck_narrow, 3)},
       'arms': arms, 'legs': legs, 'right_toe_tip_calf_local': rnd(toe_tip_local), 'notes': notes,
       'source': os.path.relpath(SRCP, G.N)}
json.dump(out, open(G.p('work', 'rider_joints_v1.json'), 'w'), indent=1)
print('JOINTS', json.dumps({k: out[k] for k in ('estimate_gap', 'inside_winding', 'mirror_error', 'lengths',
                                                'segment_lengths_before_equalising', 'trunk_lean_forward_deg',
                                                'neck', 'notes')}))
for s in 'RL':
    print('ARM', s, {k: v for k, v in arms[s].items() if k != 'trace'})
HERE = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, os.path.join(HERE, 'rider_plot.py'), G.p('review', 'rider_v1', 'xray_joints'),
                G.p('work', 'rider_joints_v1.json'), '--pieces=4,0', '--scale=300', '--views=front,right,left,top'],
               check=True)
