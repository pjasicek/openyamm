"""The skeleton (3ds Max Biped axes, so donor world rotations fit) from work/body_rig.npz and the webbing's spines (work/web.npz)."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
X, Y, Z = np.eye(3)
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
# hanging pieces of the vest: name -> x of the column; joints down each column at these heights
VEST = {'A': .115, 'B': 0., 'C': -.115}; VEST_Z = (1.430, 1.275, 1.085); FLAP = {'L': .105, 'R': -.105}; FLAP_Z = (1.330, 1.115)
def body():
    g = np.load(P / 'work/body_rig.npz'); J = {str(n): (a, b) for n, a, b in zip(g['bn'], g['J'], g['JT'])}; j = lambda n: J[n][0]; JT = []; web = np.load(P / 'work/web.npz')
    def add(n, p, pos, R, d=''): JT.append((n, p, np.asarray(pos, float), R, d))
    up = np.c_[-Z, X, -Y]; add('B_Pelvis', None, j('spine05'), up, 'Bip01 Pelvis')
    add('B_Spine', 'B_Pelvis', [0, .014, 1.090], up, 'Bip01 Spine'); add('B_Spine1', 'B_Spine', [0, .022, 1.245], up, 'Bip01 Spine1'); add('B_Spine2', 'B_Spine1', [0, .032, 1.400], up, 'Bip01 Spine2')
    a, b = j('neck01'), j('head'); m = a * .48 + b * .52 + [0, .004, 0]; add('B_Neck', 'B_Spine2', a, bone(m - a, -Y), 'Bip01 Neck'); add('B_Neck1', 'B_Neck', m, bone(b - m, -Y)); add('B_Head', 'B_Neck1', b, up, 'Bip01 Head'); add('B_Jaw', 'B_Head', [0, -.118, 1.706], up)
    for s, k in (('L', 1), ('R', -1)):
        m = '.' + s; q = f'B_{s}_'; D = f'Bip01 {s} '
        add(q + 'Clavicle', 'B_Spine2', j('clavicle' + m), bone((k * .95, 0, -.22), Y), D + 'Clavicle'); add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), limb(j('lowerarm01' + m) - j('upperarm01' + m), X), D + 'UpperArm'); add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), JT[-1][3])
        add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), limb(j('wrist' + m) - j('lowerarm01' + m), X), D + 'Forearm'); add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, JT[-1][3])
        K = [j(f'finger{f}-1' + m) for f in range(2, 6)]; F = un(np.mean(K, 0) - j('wrist' + m)); T = K[0] - K[3]; T = un(T - F * (T @ F)); y = T * -k; add(q + 'Hand', q + 'Forearm', j('wrist' + m), np.c_[-F, y, np.cross(-F, y)], D + 'Hand')      # z out of the palm
        for f in range(1, 6):
            a, b = (f'finger{f}-1' + m, f'finger{f}-2' + m) if f > 1 else ('finger1-2' + m, 'finger1-3' + m); tip = J[f'finger{f}-3' + m][1]; pn = np.cross(F, T); pn = pn if pn @ (J['finger1-3' + m][1] - j('wrist' + m)) > 0 else -pn
            for i, (p0, p1) in enumerate(((j(a), j(b)), (j(b), j(f'finger{f}-3' + m)), (j(f'finger{f}-3' + m), tip)) if f > 1 else ((j(a), j(b)), (j(b), tip))): h = np.cross(p1 - p0, pn) if f > 1 else np.cross(p1 - p0, pn + F * .3); add(q + f'Finger{f}{i + 1}', q + 'Hand' if i == 0 else q + f'Finger{f}{i}', p0, limb(p1 - p0, un(h)))      # a positive turn about y closes the finger
        for w in (1, 2, 3):                                                        # each spine of the webbing: root and middle
            c = web[f'spine{w}.{s}']; pa = q + {1: 'UpperArmTwist', 2: 'UpperArm', 3: 'ForearmTwist'}[w]; ref = Z
            add(q + f'Web{w}1', pa, c[0], bone(c[2] - c[0], ref)); add(q + f'Web{w}2', q + f'Web{w}1', c[2], bone(c[4] - c[2], ref))
        add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X), D + 'Calf')
        fw = un((j('toe2-1' + m) - j('foot' + m)) * [.55, 1, 0]); t = j('toe3-1' + m); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', j('foot' + m) * [1, 1, 0] + fw * ((t - j('foot' + m)) @ fw - .004) + [0, 0, .020], np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
    for n, x in VEST.items():
        p = [np.array([x, y_ - .20 * x * x, z]) for z, y_ in zip(VEST_Z, (.110, .118, .150))]
        for i in range(2): add(f'B_Vest{n}{i + 1}', 'B_Spine2' if i == 0 else f'B_Vest{n}{i}', p[i], bone(p[i + 1] - p[i], Y))
    for n, x in FLAP.items(): a, b = np.array([x, -.152, FLAP_Z[0]]), np.array([x, -.150, FLAP_Z[1]]); add(f'B_Flap{n}1', 'B_Spine2', a, bone(b - a, -Y))
    return J, JT
if __name__ == '__main__': J, JT = body(); print(len(JT), [x[0] for x in JT])
