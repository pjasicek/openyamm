"""V-C2b-court: writes the motion_fix_court.py specs per descriptor group (motion_fix_court_<group>.json, npz in court/).
One npz per group (disjoint clips); scripts/court_build.sh solves and applies them in order.

    court_specs.py <polish json (relative to the project)>
"""
import json
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[1]
POL = sys.argv[1] if len(sys.argv) > 1 else 'work/grip_polish_court_v1.json'
gates = {p['name']: p for p in json.loads((P / 'gates.json').read_text())['props']}
WHOLE = [0.0, 10.0]


POLMAP = {}                     # later polish rounds per hand key ('name side' -> json), when that file holds the key
for extra in ('work/grip_polish_court_v4.json',):   # court3: v4 = v2 + scripts/web_relax.py (Ssekh web stretch)
    if (P / extra).exists():
        for k in json.loads((P / extra).read_text()):
            POLMAP[k] = extra
# court4: v5 = v1 + scripts/web_relax.py on the cleaver and rifle fists (thumb included, palm_gap, move_x); only these
# two keys come from it (v5 also carries v1's other keys unchanged, which must not shadow v4's Ssekh fists)
if (P / 'work/grip_polish_court_v5.json').exists():
    for k in ('phase_cleaver R', 'storm_rifle R'):
        POLMAP[k] = 'work/grip_polish_court_v5.json'
# court9 (ruling 21): the rifle re-seated (v7 turn of the rifle in the fist, then the hand moved off the comb bar and
# re-polished: grip_polish_court_v8.json + web_relax_court_v8.json; README court9)
if (P / 'work/grip_polish_court_v8.json').exists():
    POLMAP['storm_rifle R'] = 'work/grip_polish_court_v8.json'


def held(name, side, extra=None):
    p = gates[name]
    return dict({'side': side, 'mode': 'polished', 'ref': None, 'surface': p['grip_surface'], 'grip_point': [0, 0, 0],
                 'polish': POLMAP.get(f'{name} {side}', POL), 'move': 'prop'}, **(extra or {}))


def prop(name, hands):
    p = gates[name]
    return {'name': name, 'file': p['file'], 'node': p['node'], 'hands': hands}


def fa(side, body=True, **kw):
    return dict({'side': side, 'clear_body': body}, **kw)


PHI25 = {'phi': 25, 'phi_step': 2.5, 'w_phi': 0.2}
LARM = ['B_L_Clavicle', 'B_L_UpperArm', 'B_L_UpperArmTwist', 'B_L_Forearm', 'B_L_ForearmTwist', 'B_L_Hand']

GROUPS = {
    'noble': {
        'clips': ['Noble_AttackMelee', 'Noble_AttackRanged', 'Noble_Cast', 'Noble_Dead', 'Noble_Death', 'Noble_Flight',
                  'Noble_Hit'],
        'props': [prop('noble_fang', [held('noble_fang', 'R')])],
        'head_fix': {'Noble_Cast': {'window': WHOLE, 'target_mm': 7.0}},   # corpses: scripts/corpse_head.py
        'free_arm': {'Noble_AttackMelee': [fa('L'), fa('R', body=False)],
                     'Noble_AttackRanged': [fa('L', cfg={'phi': 25, 'phi_step': 2.5, 'w_phi': 0.2}), fa('R', body=False)],
                     'Noble_Cast': [fa('R')]},          # Cast L: the rebuild flipped the forearm twist (roll step 127)
        # forearm brushing the chest after the rebuild: eased elbow swivel (tools/swtest.py: 3.7 -> 1.4, 0.35 -> 0.27)
        'swivel_after': {'Noble_AttackRanged': [['R', 0.15, 0.45, 30]]},
        # the R wrist cuts the R wing membrane at 0.77 s: the wing folds back 10 deg (tools/wingtest.py: 2.34 -> 0)
        'local_bump': {'Noble_AttackMelee': [['B_Wing_R_Arm', 0.5625, 0.979, [0, -1, 0], 10]]},
    },
    'ssekh': {
        'clips': ['Ssekh_AttackMelee', 'Ssekh_AttackRanged', 'Ssekh_Cast', 'Ssekh_Dead', 'Ssekh_Death', 'Ssekh_Dive',
                  'Ssekh_Flight', 'Ssekh_Hit'],
        'props': [prop('ssekh_fang_r', [held('ssekh_fang_r', 'R')]), prop('ssekh_fang_l', [held('ssekh_fang_l', 'L')])],
        # court2: Cast/Dive free arms kept within +-25 deg of the authored elbow (c2 flipped the forearm twists)
        'free_arm': {'Ssekh_AttackMelee': [fa('L'), fa('R')],
                     # court3: Cast L rebuilt flipped the forearm twist in c2 and c6 (roll step 111-114): authored
                     # court3: L authored (c2/c6 rebuild: forearm-twist flip; c8 with share 0: wrist roll step 108,
                     # the hinge normal flips near full extension); its elbow plane 10.1 by scripts/elbow_plane_fix.py
                     'Ssekh_Cast': [fa('R', cfg=PHI25)],
                     'Ssekh_Dive': [fa('L', cfg=PHI25), fa('R', cfg=PHI25)]},
        # court3: the L forearm stays 7 mm in the chest at 0.33 s after the free arm: elbow swivel out
        # (tools/armscan.py on c7: +35 deg 2.0 mm, +45 0.4, +55 0)
        'swivel_after': {'Ssekh_Dive': [['L', 0.1, 0.6, 50]]},
    },
    'mraal': {
        'clips': ['Mraal_AttackMelee', 'Mraal_AttackRanged', 'Mraal_Cast', 'Mraal_Cleave', 'Mraal_Dead', 'Mraal_Death',
                  'Mraal_Hit', 'Mraal_Running', 'Mraal_Standing', 'Mraal_Walking'],
        'props': [prop('phase_cleaver', [held('phase_cleaver', 'R')])],
        'lift': {c: {'floor': 0.0, 'margin': 0.0015, 'sigma': 3} for c in
                 ('Mraal_AttackMelee', 'Mraal_AttackRanged', 'Mraal_Cleave', 'Mraal_Hit', 'Mraal_Running',
                  'Mraal_Walking')},
        'head_fix': {'Mraal_Death': {'window': WHOLE, 'target_mm': 7.0}},
        # court4: free arms kept within +-25 deg of the authored elbow (c1's unconstrained rebuilds flipped the L
        # rolls); Mraal_Dead keeps its authored arms (no arm-in-body row at base0; corpse clear_body did not converge)
        'free_arm': dict({c: [fa('L', cfg=PHI25), fa('R', cfg=PHI25)] for c in
                          ('Mraal_AttackMelee', 'Mraal_AttackRanged', 'Mraal_Cast', 'Mraal_Cleave', 'Mraal_Death',
                           'Mraal_Hit', 'Mraal_Running', 'Mraal_Standing', 'Mraal_Walking')},
                         # court8: the rebuilt AttackMelee L arm also keeps its hand out of the cleaver's sweep
                         Mraal_AttackMelee=[fa('L', cfg=PHI25, clear_prop='phase_cleaver', body_margin=0.008, body_rounds=6),
                                            fa('R', cfg=PHI25)],
                         # c22: Death L 2.3-13.9 after the default clear_body
                         Mraal_Death=[fa('L', cfg=PHI25, body_margin=0.012, body_rounds=8), fa('R', cfg=PHI25)]),
        # court8 (ruling 19): the free L arm is rebuilt from a clear library pose (tools/posefrom_scan.py on c16):
        # Cleave (L forearm 54 mm across the hips from frame 0, the cleaver in it): the L arm of Mraal_Running at
        # 0.2 s over the whole clip (arm 54.4 -> 0, cleaver-in-limb 18.9 -> 0); AttackRanged (L hand into the R hand,
        # the cleaver in the L forearm): Mraal_Walking 0.2 s (15.2 -> 0, 4.1 -> 0); AttackMelee (the cleaver's
        # follow-through crosses the L arm at 0.9-1.05 s): Walking 0.2 s plus the upper arm 25 deg back (local y)
        # (cleaver-in-limb 27.0 -> 0; arm 11.5 at 0.83 s left to the free arm's clear_body)
        'pose_from': {c: [[src, ts_, LARM, t0, t1, rp]] for c, src, ts_, t0, t1, rp in (
            ('Mraal_Cleave', 'Mraal_Running', 0.2, -5.0, 5.0, 0.2),
            ('Mraal_AttackRanged', 'Mraal_Walking', 0.2, -0.01, 1.8, 0.25),
            # court8 c20 gate: the L hand back in the body (17.0) and the cleaver in the L fingers (10.6) at 1.67-1.71 s
            # as the plateau ramped back to the authored arm: the rebuilt arm holds to the clip's end
            ('Mraal_AttackMelee', 'Mraal_Walking', 0.2, -5.0, 5.0, 0.25))},   # c21: from the start (17.0 at 0.08 s in the ramp)
        # court8: AttackRanged R upper arm 31 mm in the L thigh at 1.29 s: elbow swivel -30 deg over 1.0-1.8 s
        # (tools/armscan.py on c16: 19.8 -> 0 in that window; the hand and cleaver stay)
        'swivel_after': {'Mraal_AttackRanged': [['R', 1.0, 1.8, -30]], 'Mraal_Cleave': [['R', 0.45, 0.95, -30]]},
        # court6: the L hand away from the L calf in Cast and from the cleaver/L hip in Running (tools/armscan.py,
        # propscan.py on c11: Cast arm L 7.7 -> 0; Running arm L 6.1 -> 0, cleaver into the L fingers 8.8 -> 0)
        'local_bump': {'Mraal_Cast': [['B_L_UpperArm', 0.1, 0.65, [1, 0, 0], 15]],
                       'Mraal_Running': [['B_L_UpperArm', 0.0, 0.42, [0, 0, 1], 12],
                                         ['B_L_UpperArm', 0.35, 0.8, [1, 0, 0], 15],
                                         # court6 c16 gate: cleaver 3.1 mm in the L fingers at 0.54 s (propscan on
                                         # c16: + z 8 deg over 0.35-0.8 s -> 0)
                                         ['B_L_UpperArm', 0.35, 0.8, [0, 0, 1], 8],
                                         # court8 c21: an L arm y+20 traded the cleaver row for the L fingers in the L
                                         # thigh (8.4); the blade turns instead: R wrist y+20 over 0.3-0.85 s
                                         # (xc8/m7: cleaver 0, arm 0)
                                         ['B_R_Hand', 0.1, 0.85, [0, 1, 0], 20, 0.2]],   # c22: 3.1 at 0.33 s with 0.3-0.85
                       'Mraal_AttackMelee': [['B_L_UpperArm', -5.0, 5.0, [0, 1, 0], 13, 0.25],   # c22: 25 put the L arm 7.2 in the body (m8: 13 -> 4.2, the blade clear)
                                             # c23: L arm 3.1 at 1.58 s: upper arm x+8 from 1.3 s to the end (m9: -> 0)
                                             ['B_L_UpperArm', 1.3, 5.0, [1, 0, 0], 8, 0.2],
                                             # c21: the follow-through blade in the L fingers (9.0 at 1.06 s):
                                             # R wrist y+25 over 0.75-1.15 s (xc8/m7: -> 0; every L arm move
                                             # that clears it puts the arm in the body, m5/m6)
                                             ['B_R_Hand', 0.75, 1.15, [0, 1, 0], 25]],
                       # court8 (scans xc8/m2-m4 on c20, tools/armscan.py / propscan.py): Cleave's chop ends with the
                       # cleaver in the R calf (10.9 at 1.02 s): the wrist turns 30 deg (local -z) over 0.7-1.21 s
                       # (-> 0); Death: the falling L forearm in the L thigh (27.9) turns out (upper arm x+30, z-8,
                       # forearm z-20: 4.9, the rest to clear_body) and the R arm/cleaver out of the R calf/foot
                       # (upper arm z+25, wrist x-40: arm 34.4 -> 0, cleaver 32.8 -> 0); AttackRanged R forearm in the
                       # L thigh at 1.4 s (6.3): upper arm x-12; Running: cleaver in the L fingers at 0.56 s: L upper
                       # arm y+20 (-> 0)
                       'Mraal_Cleave': [['B_R_Hand', 0.7, 1.21, [0, 0, 1], -30, 0.15],
                                        # c21: R forearm in the pelvis (6.2): R upper arm x-10 over the clip; the
                                        # blade's end in the L fingers (4.5 at 1.15 s): L upper arm x+12 over
                                        # 0.9-1.3 s (xc8/m5, m6: arm 0, cleaver 0)
                                        ['B_R_UpperArm', -5.0, 5.0, [1, 0, 0], -10, 0.2],
                                        ['B_L_UpperArm', 0.9, 1.3, [1, 0, 0], 12, 0.12],
                                        # c23: the blade end in the L fingers again (3.3 at 1.15 s): z+10 (m9: -> 0)
                                        ['B_L_UpperArm', 0.9, 1.3, [0, 0, 1], 10, 0.12],
                                        # c22: the blade in the pelvis at 0.71 s (4.4): wrist z-15 over 0.45-0.85 s (m8)
                                        ['B_R_Hand', 0.45, 0.85, [0, 0, 1], -15]],
                       'Mraal_Death': [['B_L_UpperArm', 0.45, 1.5, [1, 0, 0], 30], ['B_L_Forearm', 0.45, 1.5, [0, 0, 1], -20],   # c22: -25 gave 13.9
                                       ['B_L_UpperArm', 0.45, 1.5, [0, 0, 1], -8],
                                       # c23: the L thumb 3.5 mm in the pelvis at 0.98 s (the fall): hand z+20 (m10: 2.9)
                                       ['B_L_Hand', 0.75, 1.25, [0, 0, 1], 20],
                                       ['B_R_UpperArm', 0.5, 1.45, [0, 0, 1], 30], ['B_R_Hand', 0.5, 1.45, [1, 0, 0], -40]],   # c21: 2.9 with z+25
                       'Mraal_AttackRanged': [['B_R_UpperArm', 1.0, 1.8, [1, 0, 0], -12]]},
    },
    'xith': {
        'clips': ['Xith_AttackMelee', 'Xith_AttackRanged', 'Xith_Cast', 'Xith_ChargedShot', 'Xith_Dead', 'Xith_Death',
                  'Xith_Flight', 'Xith_Hit'],
        'props': [prop('storm_rifle', [held('storm_rifle', 'R')])],
        # court9: no corpse head_fix (see bone_bump)
        # court6: free arms kept within +-25 deg of the authored elbow (as Mraal court4: unconstrained rebuilds flipped
        # the forearm twists on this body); rifle fist from work/grip_polish_court_v5.json (POLMAP)
        'free_arm': {c: [fa('L', cfg=PHI25), fa('R', cfg=PHI25)] for c in
                     ('Xith_AttackMelee', 'Xith_AttackRanged', 'Xith_Cast', 'Xith_ChargedShot', 'Xith_Flight',
                      'Xith_Hit')},
        # court9: AttackMelee's free L arm swings up beside the head into the chop (c25 gate: L arm 5.2 at 0.6 s, the
        # crest against the L arm 2.3): the L arm held in Xith_Flight's pose at 0.0 s over the whole clip (as Mraal's
        # court8 L arms; xc9/rd12 on c25 at 48 Hz: L 0, rifle 0, crest 0; an L upper-arm y+30 over 0.3-0.9 s left 5.2)
        'pose_from': {'Xith_AttackMelee': [['Xith_Flight', 0.0, LARM, -5.0, 5.0, 0.25]]},
        # court9 (rulings 18, 20; scans output/hesper_hive/V-C2/court/xc9/cr2, rd2-rd5 with tools/clipscan.py on the
        # v8-seat proxy xc9/p8.glb, crest = the back-arc cut): the crest's last contacts are the wing-root membranes
        # (Dead, Death: the corpse's wings turn 30/20 deg about the chest's forward axis, away from the head: 11.9 /
        # 15.5 -> 0), the L wing's leading edge in Hit (the head snap damped toward the first frame: 13.5 -> 0) and the
        # Spine2-weighted wing root in AttackMelee (head/neck damped 0.7 over the swing: 9.1 -> 0 at 24 Hz)
        # c25 gate (the corpse head_fix re-pitched the neck: Dead 5.4, Death 12.5): head_fix dropped for the corpses
        # (with the wings turned their head rows were 7.6 / 8.5 before the fix, limit 10) and the wing/head turns
        # re-fitted on the authored clips by tools/crestfit.py (coordinate descent, xc9/cf1, cf2, all crest vertices,
        # Dead and Death together, the gate's head_penetration kept <= 9 mm: c26 without it had head 14.6/14.8):
        # L wing root 52 / arm 20 and R root 45 / arm 5 deg about the chest's forward axis, the L root 15 deg about
        # the chest's up axis, the L wing's Finger3 30 deg, the head turned 22 deg (local -z), the neck 15 deg (local -x)
        'bone_bump': {c: [['B_Wing_L_Root', -5.0, 5.0, 0, 52, 0.2], ['B_Wing_L_Arm', -5.0, 5.0, 0, 20, 0.2],
                          ['B_Wing_R_Root', -5.0, 5.0, 0, -45, 0.2], ['B_Wing_R_Arm', -5.0, 5.0, 0, -5, 0.2],
                          ['B_Wing_L_Root', -5.0, 5.0, 2, 15, 0.2]]
                      for c in ('Xith_Dead', 'Xith_Death')},
        'damp': {'Xith_Hit': [['B_Neck', 0.8, -0.05, 0.76, 0.12], ['B_Head', 0.8, -0.05, 0.76, 0.12]],
                 # AttackMelee: 0.7 over 0.1-1.2 s with 0.15 s ramps (0.2-0.9 sin^2 left 4.2 mm at 0.71 s, rd6)
                 'Xith_AttackMelee': [['B_Neck', 0.7, 0.1, 1.2, 0.15], ['B_Head', 0.7, 0.1, 1.2, 0.15]]},
        # (the corpse head turn is in local_bump below)
        # court9: the corpse arms (no free arm in Dead/Death): the L upper arm 30 deg out (local z; Death L forearm in
        # the L thigh 40 -> 0), the R upper arm 40 deg about local y and 15 deg forward (local -x): the R fingers out
        # of the R thigh (Dead 50, Death 47 -> 0) and the rifle off the L forearm/thigh (18 / 44 -> 0); the same in
        # both so Death ends in Dead's pose
        'local_bump': {c: [['B_Head', -5.0, 5.0, [0, 0, 1], -22, 0.2], ['B_Neck', -5.0, 5.0, [1, 0, 0], -15, 0.2],
                           ['B_Wing_L_Finger3', -5.0, 5.0, [0, 0, 1], 30, 0.2],
                           ['B_L_UpperArm', -5.0, 5.0, [0, 0, 1], 30, 0.2],
                           ['B_R_UpperArm', -5.0, 5.0, [0, 1, 0], 40, 0.2],
                           ['B_R_UpperArm', -5.0, 5.0, [1, 0, 0], -15, 0.2]] for c in ('Xith_Dead', 'Xith_Death')},
        # court9: after the free-arm rebuild (motion_fix_court local_bump_after; scanned on the rebuilt arms):
        # AttackRanged: the rifle in the R foot at 0.0 s (13.8): R upper arm local y+20 over the first 0.35 s;
        # Cast: the L hand on the rifle (21.7) and the R fingers in the R thigh: R upper arm y+30, L upper arm z+30
        # over the clip (all 0); ChargedShot: L fingers on the rifle / L arm 5.7: L upper arm z+30 (0)
        'local_bump_after': {
            'Xith_AttackRanged': [['B_R_UpperArm', -0.5, 0.35, [0, 1, 0], 20, 0.2]],
            'Xith_Cast': [['B_R_UpperArm', -5.0, 5.0, [0, 1, 0], 30, 0.2], ['B_L_UpperArm', -5.0, 5.0, [0, 0, 1], 30, 0.2]],
            'Xith_ChargedShot': [['B_L_UpperArm', -5.0, 5.0, [0, 0, 1], 30, 0.2]],
            # AttackMelee: the rifle's overhead chop passes through the chest at 0.54 s (65 mm at 24 Hz). c25/c26 used
            # roll-type turns (upper arm x-30, wrist y+30, forearm y-30 / z+30, clavicle z+20: rifle 0 but elbow plane
            # 22 and the R upper-arm roll 157 / wrist roll 58 after elbow_plane_fix); court9 tools/armfit.py (xc9/fit3,
            # p8 at 24 Hz, flexion-type axes only): upper arm z+25 (out), clavicle z+20 (shoulder up), wrist x-40, eased
            # over 0.25-1.0 s: rifle 0, R arm 0
            'Xith_AttackMelee': [['B_R_UpperArm', 0.25, 1.0, [0, 0, 1], 25], ['B_R_Clavicle', 0.25, 1.0, [0, 0, 1], 20],
                                 ['B_R_Hand', 0.25, 1.0, [1, 0, 0], -40]]},
    },
    'gk': {
        'clips': ['GK_AttackMelee', 'GK_AttackRanged', 'GK_Cast', 'GK_Dead', 'GK_Death', 'GK_Flight', 'GK_Hit'],
        'props': [prop('gk_halberd', [held('gk_halberd', 'R')])],
        # head: the Noble_* solve's neck/head channels are copied (scripts/copy_channels.py), same bones
        # court5: L forearm 5.85 mm in the L wing's leading edge (0.4-0.6 s); body_margin 0.008 / 6 rounds on the L
        # made it 10.5 with a 36.5 deg twist step (c12): default L kept (5.85 open)
        'free_arm': {'GK_AttackMelee': [fa('L'), fa('R', body_margin=0.008, body_rounds=6)],
                     'GK_AttackRanged': [fa('L', cfg={'phi': 25, 'phi_step': 2.5, 'w_phi': 0.2}),
                                            fa('R', body_margin=0.008, body_rounds=6)],
                     'GK_Cast': [fa('R')]},          # court3: Cast L rebuilt flipped the forearm twist (as Noble c5)
        'swivel_after': {'GK_AttackRanged': [['R', 0.15, 0.45, 30]]},   # court3: the Noble c5 choice (arm R 12.9)
        'head_fix': {'GK_Cast': {'window': WHOLE, 'target_mm': 5.0, 'rounds': 5}},
        # the 2 m halberd swings through the cloak wings: the wings fold back out of its way (right wing axes [x,-y,-z])
        # court5: the 45-50 deg wrist turn (B_R_Hand local z+) takes the halberd out of the head in AttackMelee
        # (tools/propscan.py: 10.5 -> 0) and off the R wing's leading edge in Cast (plateau 0.25-1.25 s: 10.0 -> 0)
        'local_bump': {'GK_Cast': [['B_Wing_R_Arm', 0.25, 0.85, [0, -1, 0], 25],
                                   ['B_R_Hand', 0.25, 1.25, [0, 0, 1], 50, 0.15]],
                       'GK_AttackMelee': [['B_Wing_R_Arm', 0.5, 1.0, [0, -1, 0], 25],
                                          ['B_Wing_L_Arm', 0.5, 0.85, [0, 1, 0], 20],
                                          # court5: an L wing lift x+15 over 0.3-0.75 s (README court4 proxy 4.4)
                                          # made the L arm row 8.2 in the gate (c13): not used
                                          ['B_R_Hand', 0.45, 1.0, [0, 0, 1], 45],
                                          # court6: the L wing turns 25 deg about its local -x over 0.25-0.75 s so
                                          # its leading edge leaves the L forearm (tools/armscan.py on c14: 9.7 ->
                                          # 0; 20 and 30 deg and 0.2-0.8 s also 0)
                                          ['B_Wing_L_Arm', 0.25, 0.75, [-1, 0, 0], 25]],
                       # court5: halberd shaft 3.0 mm into the head at 0.65 s (small wrist turn, as the melee one)
                       'GK_Flight': [['B_R_Hand', 0.45, 0.85, [0, 0, 1], 8]]},
        # court7 (ruling 14): the 0.45 m horns (hv7/s45_r25_y145_z10) clear only with the cloak wings held lower in
        # AttackMelee, Cast and Hit: each wing turns down about the chest's forward axis (Spine2 x; root 30, arm 20
        # deg, the left negative), plateau over the whole clip with 0.2 s / 0.12 s sin^2 ramps so the clip ends match;
        # Cast also folds the R wing root 15 deg about the chest's lateral axis over 0.25-0.8 s (R finger3 behind the
        # head at 0.5 s); the head snap is damped toward the first frame (Hit 0.8 plateau, AttackMelee 0.7 over
        # 0.4-1.3 s). tools/wingdrop.py on c15: AttackMelee 7.6 -> 0, Cast 11.4 -> 0, Hit 11.6 -> 0.
        'bone_bump': {c: [['B_Wing_L_Root', t0, t1, 0, -30, rp], ['B_Wing_L_Arm', t0, t1, 0, -20, rp],
                          ['B_Wing_R_Root', t0, t1, 0, 30, rp], ['B_Wing_R_Arm', t0, t1, 0, 20, rp]] + extra
                      for c, t0, t1, rp, extra in (
                          ('GK_AttackMelee', -0.01, 1.72, 0.2, []),
                          # court7 c18 gate: R finger3 13.7 mm into the horns at 0.50 s: the R wing root folds a
                          # further 25 deg (Spine2 z) and 15 deg down (Spine2 x) over 0.1-1.0 s (wingdrop on c18
                          # at 48 Hz: 13.7 -> 1.1)
                          ('GK_Cast', -0.01, 1.59, 0.2, [['B_Wing_R_Root', 0.25, 0.8, 2, 15],
                                                         ['B_Wing_R_Root', 0.1, 1.0, 2, 25, 0.25],
                                                         ['B_Wing_R_Root', 0.1, 1.0, 0, 15, 0.25]]),
                          ('GK_Hit', -0.05, 0.76, 0.12, []))},
        'damp': {'GK_AttackMelee': [['B_Neck', 0.7, 0.4, 1.3], ['B_Head', 0.7, 0.4, 1.3]],
                 'GK_Hit': [['B_Neck', 0.8, -0.05, 0.8, 0.12], ['B_Head', 0.8, -0.05, 0.8, 0.12]]},
    },
}

if __name__ == '__main__':
    only = sys.argv[2].split(',') if len(sys.argv) > 2 else list(GROUPS)
    for g in only:
        spec = dict(GROUPS[g])
        spec = dict({'body': 'work/pre_motionfix/hh_noble.glb', 'out': f'court/motion_fix_{g}.npz', 'min_hz': {'*': 48}},
                    **spec)
        for p in spec['props']:
            for h in p['hands']:
                h['ref'] = [spec['clips'][-1] if g != 'mraal' else 'Mraal_Standing', 0.0]
        (P / f'motion_fix_court_{g}.json').write_text(json.dumps(spec, indent=1))
        print('WROTE', P / f'motion_fix_court_{g}.json')
