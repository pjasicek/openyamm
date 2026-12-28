"""Last step after build, attack, others and carry: her legs as long as on the native bitmap (lengths.py: knee and crown stood 1.6 % of her height too low): shin +8 mm, thigh +2 mm. Mesh and
joints are stretched between ankle and hip, everything above moves up in one piece; in the clips the feet keep their places, the body with bow, arrow and hands goes up by up to 10 mm (nothing when
she lies), hips to feet are solved again. Keeps the shorter state in work/cr/rig_base.npz and clips_base.npz (attack.py, others.py and carry.py work on that one: anim.sh)."""
import sys
import reik; from reik import *
f1, f2 = P / 'work/rig.npz', P / 'work/cr/clips.npz'; g, c = dict(np.load(f1, allow_pickle=True)), dict(np.load(f2)); assert 'tall' not in g and '_tall' not in c, 'already stretched: run anim.sh or build.py first'
np.savez(P / 'work/cr/rig_base.npz', **g); np.savez(P / 'work/cr/clips_base.npz', **c)
an, kn, hp = (pos[ix[f'B_L_{n}']][2] for n in ('Foot', 'Calf', 'Thigh')); G1, G2 = .008, .010
lift = lambda z: np.interp(z, [an, kn, hp], [0, G1, G2]); arm = np.isin(np.array([str(x) for x in g['parts']])[g['part']], ['Hand.L', 'Hand.R', 'Mail.L', 'Mail.R', 'Arm.L', 'Arm.R', 'Bow', 'String', 'Arrow.live', 'Arrows', 'Fletching', 'Feather', 'Quiver', 'Chest'])
g['v'] = g['v'].copy(); g['v'][:, 2] += np.where(arm, G2, lift(g['v'][:, 2])); low = [i for i, n in enumerate(NM) if n.startswith(('B_L_Calf', 'B_R_Calf', 'B_L_Foot', 'B_R_Foot', 'B_L_Toe', 'B_R_Toe'))]; q = g['pos'].copy(); up = np.full(len(q), G2); up[low] = lift(q[low, 2]); q[:, 2] += up; old_ = pos.copy(); g['pos'] = q; g['eye'] = g['eye'] + [0, 0, G2]; g['lip4'] = g['lip4'] + [0, 0, G2]
R_ = g['R'].copy()
for s in 'LR':
    for a, b in (('Thigh', 'Calf'), ('Calf', 'Foot')):
        i, j = ix[f'B_{s}_{a}'], ix[f'B_{s}_{b}']; x = unit(q[i] - q[j]); y = R_[i][:, 1]; y = unit(y - x * (y @ x)); R_[i] = np.c_[x, y, np.cross(x, y)]
print('bones of the leg turned in the bind, degrees', [round(float(np.degrees(np.arccos(np.clip(R_[ix[n]][:, 0] @ g['R'][ix[n]][:, 0], -1, 1)))), 2) for n in ('B_L_Thigh', 'B_L_Calf')], 'moved below the hip', [NM[i] for i in low]); g['R'] = R_; reik.pos = q
for k in sorted({n.split('|')[0] for n in c}):
    R, p = c[k + '|R'].copy(), c[k + '|p'].copy(); h = .5 * (p[:, ix['B_L_Thigh'], 2] + p[:, ix['B_R_Thigh'], 2]); r = G2 * np.clip((h - .30) / .45, 0, 1); keep = p[:, low].copy(); p[:, :, 2] += r[:, None]; p[:, low] = keep; far = [limb(R, p, s, 'leg', .9995).max() for s in 'LR']
    L = max(abs(np.linalg.norm(p[:, i] - p[:, PAR[i]], axis=1) - np.linalg.norm(q[i] - q[PAR[i]])).max() for i in range(len(NM)) if PAR[i] >= 0 and not NM[i].startswith(('Bow', 'Arrow', 'Socket'))); print(f'{k:9s} up mm {1000 * r.min():.0f} to {1000 * r.max():.0f}, leg straight but for mm {-1000 * far[0]:.1f} {-1000 * far[1]:.1f}, bone error mm {1000 * L:.2f}'); c |= {k + '|R': R, k + '|p': p}
g['tall'] = np.array(1); np.savez(f1, **g); np.savez(f2, **c, _tall=np.array(1))
