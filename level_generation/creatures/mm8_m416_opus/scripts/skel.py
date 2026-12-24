"""The skeleton (3ds Max Biped axes, so donor world rotations fit) from work/body_rig.npz."""
import json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
X, Y, Z = np.eye(3)
TAILR = [(-.009, -.146, 1.020), (-.046, -.130, .925), (-.078, -.124, .800), (-.110, -.112, .655)]; TAILL = [(.009, -.146, 1.020), (.028, -.132, .940), (.048, -.112, .840)]      # down the middle of the sash ends
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
def body():
    g = np.load(P / 'work/body_rig.npz'); J = {str(n): (a, b) for n, a, b in zip(g['bn'], g['J'], g['JT'])}; j = lambda n: J[n][0]; JT = []; from warp import warp
    def add(n, p, pos, R, d=''): JT.append((n, p, np.asarray(pos, float), R, d))
    up = np.c_[-Z, X, -Y]; add('B_Pelvis', None, j('spine05'), up, 'Bip01 Spine'); add('B_Spine', 'B_Pelvis', j('spine04') * [1, .6, 1], up, 'Bip01 Spine1'); add('B_Spine1', 'B_Spine', j('spine02') * [1, .8, 1], up, 'Bip01 Spine2')
    add('B_Neck', 'B_Spine1', j('neck01'), bone(j('head') - j('neck01'), -Y), 'Bip01 Neck'); add('B_Head', 'B_Neck', j('head'), up, 'Bip01 Head')
    for s, k in (('L', 1), ('R', -1)):
        m = '.' + s; q = f'B_{s}_'; D = f'Bip01 {s} '
        add(q + 'Clavicle', 'B_Spine1', j('clavicle' + m), bone((k * .95, 0, -.22), Y), D + 'Clavicle'); add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), limb(j('lowerarm01' + m) - j('upperarm01' + m), X), D + 'UpperArm'); add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), JT[-1][3])
        add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), limb(j('wrist' + m) - j('lowerarm01' + m), X), D + 'Forearm'); add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, JT[-1][3])
        K = [j(f'finger{f}-1' + m) for f in range(2, 6)]; F = un(np.mean(K, 0) - j('wrist' + m)); T = K[0] - K[3]; T = un(T - F * (T @ F)); y = T * -k; add(q + 'Hand', q + 'Forearm', j('wrist' + m), np.c_[-F, y, np.cross(-F, y)], D + 'Hand')      # z out of the palm
        for f in range(1, 6):
            a, b = (f'finger{f}-1' + m, f'finger{f}-2' + m) if f > 1 else ('finger1-2' + m, 'finger1-3' + m); tip = J[f'finger{f}-3' + m][1]; pn = np.cross(F, T); pn = pn if pn @ (J['finger1-3' + m][1] - j('wrist' + m)) > 0 else -pn
            c3 = j(f'finger{f}-3' + m)
            for i, (p0, p1) in enumerate(((j(a), j(b)), (j(b), tip)) if f == 1 else ((j(a), j(b)), (j(b), c3), (c3, tip))): h = np.cross(p1 - p0, pn) if f > 1 else np.cross(p1 - p0, pn + F * .3); add(q + f'Finger{f}{i + 1}', q + 'Hand' if i == 0 else q + f'Finger{f}{i}', p0, limb(p1 - p0, un(h)))      # a positive turn about y closes the finger
        hp, kn = (warp(j(x + m)[None])[0] for x in ('upperleg01', 'lowerleg01')); add(q + 'Thigh', 'B_Pelvis', hp, limb(kn - hp, -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', kn, limb(j('foot' + m) - kn, -X), D + 'Calf')
        fw = un((j('toe2-1' + m) - j('foot' + m)) * [.55, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', j('foot' + m) * [1, 1, 0] + fw * .128 + [0, 0, .018], np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
    # cloth and hair (no donor): scarf ends, hair, sash ends; then the carried things: the crossbow sits in the right fist (grip.json, solved by grip.py), the quiver on the belt
    ch = lambda a, b, back=(0, 1., 0): bone(np.asarray(b, float) - a, np.asarray(back, float))
    for s, k in (('L', 1), ('R', -1)): a = np.array([k * .010, .076, 1.594]); add('B_Scarf_' + s, 'B_Head', a, ch(a, [k * .024, .116, 1.515]))
    for s, k in (('L', 1), ('R', -1)): a = np.array([k * .078, .006, 1.530]); add('B_Hair_' + s, 'B_Head', a, ch(a, [k * .092, .018, 1.430]))
    a = np.array([0, .066, 1.535]); add('B_Hair_M', 'B_Head', a, ch(a, [0, .092, 1.400]))
    for n, pts in (('R', TAILR), ('L', TAILL)):
        for i in range(len(pts) - 1): add(f'B_Sash_{n}{i + 1}', 'B_Pelvis' if i == 0 else f'B_Sash_{n}{i}', pts[i], ch(np.asarray(pts[i], float), pts[i + 1], (0, -1., 0)))
    f = P / 'scripts/grip.json'
    if f.exists():
        q = json.loads(f.read_text())['R']; i = [x[0] for x in JT].index('B_R_Hand'); R = JT[i][3]; add('Crossbow', 'B_R_Hand', JT[i][2] + R @ np.array(q['p']), R @ np.array(q['R']))
    add('Quiver', 'B_Pelvis', tuple(warp([[-.175, -.01, 1.09]])[0]), np.eye(3)); return J, JT
