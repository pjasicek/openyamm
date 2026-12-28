"""sections_move.py: carries the cuts of the limb table (sections.json, laid on the stand of STOP A) over to another stand: each cut keeps its share along its bone, its offset from it and its angle to it"""
import json, math
from solve import *
from kit import clips
O_, N_ = [[x[0] for x in clips(f)['Standing']][1] for f in (P / 'work/stop_a_state/clips.npz', P / 'work/claude/clips1.npz')]
S0 = json.loads((P / 'work/stop_a_state/scripts/sections.json').read_text()); BONE = {'Neck': ('B_Neck', 'B_Head'), 'Upper arm': ('UpperArm', 'Forearm'), 'Forearm': ('Forearm', 'Hand'), 'Wrist': ('Forearm', 'Hand'), 'Thigh': ('Thigh', 'Calf'), 'Knee': ('Thigh', 'Calf'), 'Below': ('Calf', 'Foot'), 'Calf': ('Calf', 'Foot'), 'Ankle': ('Calf', 'Foot')}
def flat(p, view): q = p - (p[IX['SoleL']] + p[IX['SoleR']]) / 2 if 'SoleL' in IX else p - (p[IX['B_L_Foot']] + p[IX['B_R_Foot']] + p[IX['B_L_Toe0']] + p[IX['B_R_Toe0']]) / 4 * [1, 1, 0]; return np.stack([q[:, 0] if view == 'front' else -q[:, 1], p[:, 2]], 1)
for s in S0:
    if s[0] == 'Thigh, upper' and s[1] == 'side': pr = ('B_Pelvis', 'B_Spine')
    else: pr = next(v for k, v in BONE.items() if s[0].startswith(k))
    if not pr[0].startswith('B_'): side = 'R' if s[1] == 'side' and ('arm' in s[0].lower() or 'Wrist' in s[0]) else 'L'; pr = tuple(f'B_{side}_{q}' for q in pr)
    a, b = [flat(q, s[1]) for q in (O_, N_)]; A0, A1, B0, B1 = a[IX[pr[0]]], a[IX[pr[1]]], b[IX[pr[0]]], b[IX[pr[1]]]; x = A([s[3][0], s[3][1]]); u, w = A1 - A0, B1 - B0; t = (x - A0) @ u / (u @ u); off = x - A0 - u * t; turn = math.atan2(w[1], w[0]) - math.atan2(u[1], u[0]); c, n = math.cos(turn), math.sin(turn); y = B0 + w * t + A([c * off[0] - n * off[1], n * off[0] + c * off[1]]); s[3][0], s[3][1], s[3][2] = round(float(y[0]), 4), round(float(y[1]), 4), round(s[3][2] + math.degrees(turn), 1)
    print(s[0], s[1], 'moved', (y - x).round(3), 'turned', round(math.degrees(turn), 1))
Path(__file__).with_name('sections.json').write_text('[' + ',\n '.join(json.dumps(s) for s in S0) + ']\n')
