"""One before and one after JPEG for each fault of CLAUDE_FIXES.md, same camera: the clay model as taken over (work/before_export) and export/. fix_pics.py"""
import sys
from stage import *
O = P / 'review/claude/fixes'; ALL = ['LeafShield', 'ForearmBlade']
def load(d): return Stage(P / d / 'mm6_natf.glb', {'LeafShield': P / d / 'mm6_natf_shield_astra.glb', 'ForearmBlade': P / d / 'mm6_natf_blade_astra.glb'})
S = {'before': load('work/before_export'), 'after': load('export')}
# name: clip, frames, cameras (az, el), at (bone or point) with offset, size, props
E = {'F01_attack_return': ('Attack', [17, 19, 21, 23, 24, 25], [(90, 0)], (0, -.35, 1.), 2.3, ALL), 'F02_attack_shield_hides': ('Attack', [5, 7, 9, 11], [(0, 0)], (0, -.2, 1.), 2.3, ALL),
     'F03_shield_corner_hair': ('Attack', [18, 19, 21], [(-35, 10)], (0, -.3, 1.1), 1.6, ALL), 'F04_sprint_cloth': ('Sprint', [1, 4, 7, 10, 13], [(90, 0)], (0, -.1, .7), 1.4, []),
     'F05_face': ('Standing', [0], [(0, 0), (-35, 0), (-90, 0)], ('B_Head', (0, -.03, .05)), .30, []), 'F06_hair': ('Standing', [0], [(0, 0), (-90, 0), (180, 0)], ('B_Head', (0, 0, .07)), .46, []),
     'F07_headband': ('Standing', [0], [(0, 0), (-50, 0), (50, 10)], ('B_Head', (0, -.04, .13)), .24, []), 'F08_torc_and_bones': ('Standing', [0], [(0, 8), (-50, 8), (180, 8)], (0, 0, 1.32), .46, []),
     'F09_shoulder_feathers': ('Standing', [0], [(-20, 5), (-90, 5), (-150, 5)], ('B_R_UpperArm', (0, 0, -.02)), .5, []), 'F10_forearm_feathers': ('Standing', [0], [(0, 5), (-90, 5), (180, 5)], ('B_R_Forearm', (-.03, -.02, -.12)), .42, ['ForearmBlade']),
     'F11_hip_pelt': ('Standing', [0], [(0, 0), (-60, 0), (180, 0)], (0, 0, .90), .55, []), 'F12_thigh_cords_and_side_cloth': ('Standing', [0], [(-60, 0), (150, 0), (60, 0)], (0, 0, .80), .6, []),
     'F13_loin_cloth': ('Standing', [0], [(0, 0), (-50, 0), (180, 0)], (0, -.05, .66), .75, []), 'F14_legs': ('Standing', [0], [(0, 0), (-90, 0), (180, 0)], (0, 0, .40), .95, []),
     'F15_shield_tips': ('Standing', [0], [(-90, 0), (90, 0), (0, 0)], (0, 0, .95), 1.75, ALL), 'F16_wrist_and_fingers': ('Standing', [0], [(0, 5), (-60, 5), (120, 5)], ('B_R_Hand', (0, -.02, -.05)), .26, ['ForearmBlade']),
     'F18_idle_arm_tic': ('Standing', [0, 3, 6, 12, 84, 87], [(0, 0)], (-.1, 0, .95), 1.4, ALL), 'F17_waist_cords': ('Standing', [0], [(0, 0), (-60, 0), (180, 0)], (0, 0, 1.0), .5, []),
     'F19_corpse_pelt_and_cloth': ('Dead', [3], [(121, 6), (100, 45), (30, 35)], ('B_Pelvis', (0, 0, 0)), .75, []), 'F20_band_armpit': ('Dead', [3], [(121, 6), (90, 20)], ('B_Spine1', (0, 0, 0)), .6, []),
     'F21_skin_through_torc': ('Attack', [6, 9], [(90, 20), (180, 20)], ('B_Neck', (0, 0, 0)), .42, [])}
# Second round, after the review of STOP A: before = the state shown at STOP A.
E2 = {'G01_shoulder_plumes': ('Standing', [0], [(-20, 5), (-90, 5), (-150, 5)], ('B_R_UpperArm', (0, 0, -.02)), .55, []), 'G02_forearm_plumes_and_ring': ('Standing', [0], [(0, 5), (-90, 5), (180, 5)], ('B_R_Hand', (0, 0, .07)), .42, ['ForearmBlade']),
      'G03_band_at_the_armpit': ('Attack', [9, 16], [(90, 5), (-90, 5)], ('B_Spine1', (0, 0, .06)), .55, []), 'G04_hip_lining': ('Standing', [0], [(0, 0), (180, 0), (180, -45)], (0, -.02, .86), .42, 'body'),
      'G05_side_cloth': ('Standing', [0], [(20, 0), (60, 0), (110, 0)], (.08, 0, .78), .55, []), 'G06_pelt': ('Standing', [0], [(0, 0), (-90, 0), (180, 0)], (0, 0, .88), .6, []),
      'G07_face_outline_and_hair': ('Standing', [0], [(0, 0), (-45, 0), (-90, 0), (180, 0)], ('B_Head', (0, 0, .05)), .46, []), 'G08_shield_clear_of_the_face': ('Attack', [6, 7, 8, 9, 10, 11], [(0, 0)], (0, -.2, 1.), 2.1, ALL),
      'G09_fingers': ('Standing', [0], [(0, 5), (-60, 5), (120, 5)], ('B_R_Hand', (0, -.02, -.05)), .26, []), 'G10_shoulder_arm_and_bust_height': ('Standing', [0], [(0, 0), (-90, 0), (180, 0)], (0, 0, .82), 1.75, ALL),
      'G11_bone_rods_and_cups': ('Standing', [0], [(0, 5), (-45, 5), (60, 5)], (0, 0, 1.27), .46, [])}
# Third round, after the review of STOP A2: before = the state shown at STOP A2.
E3 = {'H01_blade_length': ('Standing', [0], [(0, 0), (-90, 0), (180, 0)], (0, 0, .82), 1.75, ALL), 'H02_shield_length': ('Standing', [0], [(0, 0), (90, 0), (180, 0)], (0, 0, .82), 1.75, ALL),
      'H03_hair': ('Standing', [0], [(0, 0), (-45, 0), (-90, 0), (180, 0)], ('B_Head', (0, 0, .06)), .46, []), 'H04_hip_pelt': ('Standing', [0], [(0, 0), (-60, 0), (180, 0)], (0, 0, .88), .6, []),
      'H05_forearm_feathers': ('Standing', [0], [(0, 5), (-90, 5), (180, 5)], ('B_R_Forearm', (0, 0, -.09)), .42, ['ForearmBlade']), 'H06_corpse': ('Dead', [3], [(0, 10), (90, 10), (180, 10), (0, 88)], ('B_Pelvis', (.05, 0, -.02)), .9, []),
      'H07_attack_shield_above_the_floor': ('Attack', [8, 12, 13, 14, 16, 25], [(90, 0)], (0, -.35, 1.), 2.4, ALL)}
only = sys.argv[1] if len(sys.argv) > 1 else ''; todo = [(n, q, S) for n, q in E.items()] + [(n, q, {'before': None, 'after': S['after']}) for n, q in E2.items()] + [(n, q, {'before': None, 'after': S['after']}) for n, q in E3.items()]; keep = None
def scene(s, j, props):
    if props != 'body': return *s.scene(j, keep=props), s.shade(j, props)
    m = np.isin(s.labels[s.f[:, 0]], ['Skin', 'Lining', 'Back', 'Armour']); return s.pose(j), s.f[m], s.c[m], s.normals(j)
for n, (clip, fr, cams, at, size, props), S in todo:
    if only and not n.startswith(only): continue
    if S['before'] is None: d = 'work/stop_a2_keep/export' if n[0] == 'H' else 'work/stop_a_keep/export'; keep = keep or {}; keep[d] = keep.get(d) or load(d); S['before'] = keep[d]
    for w, s in S.items():
        s.load(clip); x = []; lab = []
        for i in fr:
            j = min(i, len(s.t) - 1); a0 = tuple(s.point(at[0], j) + np.array(at[1])) if isinstance(at[0], str) else at
            for a, e in cams: x.append((lambda q: photo(view(*q[:3], n=q[3], az=a, el=e, at=a0, size=size, res=460, wh=1, ss=2, cull=True)))(scene(s, j, props))); lab.append(f'{w}  {clip} {s.t[j]:.3f} s  {a} deg')
        board(x, len(x) if len(x) < 5 else 3, O / '_t.png', lab); Image.open(O / '_t.png').save(O / f'{n}_{w}.jpg', quality=88)
    print(n, flush=True)
