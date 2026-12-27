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
        fw = un((j('toe2-1' + m) - j('foot' + m)) * [.55, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', j('foot' + m) * [1, 1, 0] + fw * .110 + [0, 0, .018], np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
    for n, par, pts in chains():                                                   # skirt, braid, earrings: joints down each chain
        for i in range(len(pts) - 1): add(f'{n}{i + 1}', par if i == 0 else f'{n}{i}', pts[i], bone(pts[i + 1] - pts[i], pts[i] - [0, -.024, pts[i][2]] if 'Skirt' in n else np.array([0, 1., 0])))
    add('Knife', 'B_Spine', KNIFE_AT, np.eye(3))                                   # the knife's own node; its axes are those of the knife mesh, keyed in every clip
    return J, JT
UC = [0, .5, 1.05, 1.7, 2.4, 3.1, 3.8, 4.5, 5.2, 5.85, 6.4, 7.35]; ZJ = [.905, .74, .58, .42]; BRZ = [1.413, 1.327, 1.2005, 1.0765, .9695, .869]; KNIFE_AT = [-.146, -.05, .99]      # braid joints: middle of a bubble or a ring, never inside one
_ch = []
def chains():
    """name, parent, points from the root to the free end"""
    if not _ch:
        import sari as SA, hair as HR, jewel as JW
        for i, u in enumerate(UC): z = np.r_[ZJ, float(SA.hem(np.array(u)))]; _ch.append((f'B_Skirt{"ABCDEFGHIJKL"[i]}', 'B_Pelvis', SA.skirt(np.full(5, u), z, 0., 0.)))
        _ch.append(('B_Braid', 'B_Head', HR.mid(np.array(BRZ)))); [_ch.append((f'B_Ear{k}', 'B_Head', np.array([JW.lobe(k), JW.lobe(k) - [0, 0, .069]]))) for k in 'LR']
    return _ch
