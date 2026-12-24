"""Standing: weight on the right leg, the crossbow upright beside the right shoulder in the right hand alone, the gloved left hand hanging. Imported by every clip."""
import sys, os
from anim import *
DC = json.loads((P / 'work/donor_clips.json').read_text()); T0 = ('B_Pelvis', 'B_Spine', 'B_Spine1')
def turn(R, b, M): R[:, ix[b]] = M @ R[:, ix[b]]; return R
n = 91; t = np.linspace(0, 3, n); br = np.sin(2 * math.pi * t / 3); sway = np.sin(2 * math.pi * t / 3 - .7)
R0, _, _ = don(DC['stand'][0]).get(DC['stand'][1]); R = np.repeat(R0[:1], n, 0)
for x, k in (('B_Pelvis', .8), ('B_Spine', .65), ('B_Spine1', .65), ('B_Neck', .7), ('B_Head', .8), ('B_L_Clavicle', .7), ('B_R_Clavicle', .7)): R[:, ix[x]] = mix(R[:, ix[x]], BR[ix[x]], k)
turn(R, 'B_Pelvis', ry(.100)); turn(R, 'B_Spine', rx(.005 * br) @ ry(-.020)); turn(R, 'B_Spine1', rx(.016 * br - .01) @ ry(-.070)); turn(R, 'B_Neck', rx(.006 * br)); turn(R, 'B_Head', rz(.04) @ ry(.03) @ rx(-.004 * br))
for s, k in (('L', 1), ('R', -1)): turn(R, f'B_{s}_Clavicle', ry(k * (.02 - .028 * br)))
root = Bp[0] + np.stack([-.036 + .004 * sway, .004 + 0 * t, -.0035 - .0012 * (1 + br)], 1)
for s, k, pos, yaw, kn in (('L', 1, (.165, .045), 20, .36), ('R', -1, (-.095, -.020), -13, .25)):
    a = math.radians(yaw); f = np.array([math.sin(a), -math.cos(a), 0]); FOOT[s] = [np.array([*pos, Bp[ix[f'B_{s}_Foot']][2]]), {'Foot': np.c_[(0, 0, 1), np.cross(f, (0, 0, 1)), f], 'Toe0': np.c_[-f, np.cross(f, (0, 0, 1)), (0, 0, 1)]}, kn]
R = plant(R, root); X = r.skin(R[:1], r.fk(R, root)[:1])[0]
for s in 'LR': FOOT[s][0][2] -= X[SOLE & np.char.endswith(PT, '.' + s)][:, 2].min() - .0008
R = plant(R, root)
# right arm: the crossbow upright beside the shoulder, muzzle up, leaning forward and a little outward
CARRY = dict(elev=50., yaw=27., roll=-13., at=np.array([-.320, -.210, 1.310])); PL = (-.45, .5, -.8)
LD = np.array([.80, -.45, .10]); LCURL = np.array([[4, 6], [6, 8], [10, 10], [14, 12], [17, 14.]])      # left hand: back of the hand outward, loose fingers
R = carry(R, root, bow(CARRY['elev'] + .5 * br, CARRY['yaw'], CARRY['roll']), CARRY['at'] + np.outer(br, [0, .001, .004]) + np.outer(sway, [.003, 0, 0]), PL)
def restL(R): R = hand(R, 'L', LD, 4, 3); return fingers(R, 'L', LCURL)
p = r.fk(R, root); T_L = p[:, ix['B_L_UpperArm']] + np.array([.150, -.050, -.440]) + np.outer(br, [0, 0, .002]) + np.outer(sway, [.003, .002, 0]); R = follow(twists(restL(arm(R, root, 'L', T_L, [.40, .9, 0]))))
o = np.zeros(3)
for _ in range(14):
    Q = twists(restL(arm(R[:1].copy(), root[:1], 'L', T_L[:1] + o, [.40, .9, 0]))); dd = max(depth(Q, root[:1], 'L', HV['L'], CORE, .010)[0][0], depth(Q, root[:1], 'L', FORE['L'], CORE, .008)[0][0])
    if dd < .0004: break
    o += np.array([1, -.10, 0]) * dd * .8
R = follow(twists(restL(arm(R, root, 'L', T_L + o, [.40, .9, 0])))); ST = dict(R=R, root=root, t=t); R0s, r0s = R[0].copy(), root[0].copy()
if __name__ == '__main__':
    print('left hand moved out mm', (o * 1000).round(1)); print('wrist back, side, roll: L', [np.round(x[0], 1) for x in bend_of(R, 'L')], 'R', [np.round(x[0], 1) for x in bend_of(R, 'R')])
    np.savez(P / 'work/standtest.npz', **{'Standing|R': R, 'Standing|p': r.fk(R, root)})
