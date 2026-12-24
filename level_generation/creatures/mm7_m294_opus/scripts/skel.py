"""The skeleton (3ds Max Biped axes, so donor world rotations fit) from work/body_rig.npz."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
X, Y, Z = np.eye(3)
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
def body():
    g = np.load(P / 'work/body_rig.npz'); J = {str(n): (a, b) for n, a, b in zip(g['bn'], g['J'], g['JT'])}; j = lambda n: J[n][0]; JT = []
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
            for i, (p0, p1) in enumerate(((j(a), j(b)), (j(b), tip))): h = np.cross(p1 - p0, pn) if f > 1 else np.cross(p1 - p0, pn + F * .3); add(q + f'Finger{f}{i + 1}', q + 'Hand' if i == 0 else q + f'Finger{f}1', p0, limb(p1 - p0, un(h)))      # a positive turn about y closes the finger
        add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X), D + 'Calf')
        fw = un((j('toe2-1' + m) - j('foot' + m)) * [.55, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', j('foot' + m) * [1, 1, 0] + fw * .128 + [0, 0, .018], np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
    for n, par, pts in chains():                                                   # cape, hair and the point of the tunic: joints down each chain
        for i in range(len(pts) - 1): add(f'{n}{i + 1}', par if i == 0 else f'{n}{i}', pts[i], bone(pts[i + 1] - pts[i], np.array([0, 1., 0]) if not n.startswith('B_Flap') else -Y))
    return J, JT
CAPE_S = [-.88, -.46, 0., .46, .88]; CAPE_Z = [1.27, 1.05, .84, .63, .42, .22, .05]; HAIR_Q = [-.52, 0., .52]; HAIR_Z = [1.44, 1.30, 1.17, 1.05, .93]
_ch = []
def chains():
    """name, parent, points from the root to the free end"""
    if not _ch:
        import cape as CP, hair as HR
        for i, s in enumerate(CAPE_S): z = np.array(CAPE_Z); q = CP.sheet_pt(np.full(len(z), s), z); q[0, 1] = CP.capy(q[:1, 0], z[:1])[0] - .010; _ch.append((f'B_Cape{"ABCDE"[i]}', 'B_Spine1', q))
        for i, q_ in enumerate(HAIR_Q): z = np.array(HAIR_Z); z = z if i == 1 else np.array([1.44, 1.31, 1.20, 1.10, 1.00]); q = HR.surf(np.full(len(z), -q_), z); _ch.append((f'B_Hair{"RCL"[i]}', 'B_Spine1', q))
        import suit as G
        for x in (0,): z = np.array([.862, .790, .720]); q = G.SK.pt(np.zeros(3), z, G.SKOFF(z)); _ch.append(('B_Flap', 'B_Pelvis', q))
    return _ch
