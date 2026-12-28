"""The skeleton (3ds Max Biped axes, so donor world rotations fit) from work/skin.npz joints and the tail path."""
import json, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
X, Y, Z = np.eye(3); NT = 9
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
def tail_axis():
    from geo import spline
    ax = spline(json.loads((P / 'scripts/tune.json').read_text())['tail']['path'], 400); return ax, np.r_[0, np.cumsum(np.linalg.norm(np.diff(ax, axis=0), axis=1))]
def tail_s(L): u = np.linspace(0, 1, NT + 1); return .035 + (L - .035) * (u * 1.06 - .06 * u ** 2)      # places of the tail joints along the tail, the last one at the root of the arrow
def body():
    g = np.load(P / 'work/skin.npz'); J = {str(n): (a, b) for n, a, b in zip(g['bn'], g['J'], g['JT'])}; j = lambda n: J[n][0]; JT = []
    def add(n, p, pos, R, d=''): JT.append((n, p, np.asarray(pos, float), R, d))
    up = np.c_[-Z, X, -Y]; add('B_Pelvis', None, j('spine05') * [0, 1, 1] + [0, .01, .01], up, 'pelvis'); add('B_Spine', 'B_Pelvis', j('spine04') * [0, .6, 1], up, 'spine1'); add('B_Spine1', 'B_Spine', j('spine03') * [0, .6, 1] + [0, .012, .05], up, 'spinehalf'); add('B_Spine2', 'B_Spine1', j('spine02') * [0, .8, 1] + [0, 0, .02], up, 'spine2')
    add('B_Neck', 'B_Spine2', j('neck01'), bone(j('head') - j('neck01'), -Y), 'Bip01 Neck'); add('B_Head', 'B_Neck', j('head'), up, 'Bip01 Head'); add('B_Jaw', 'B_Head', j('jaw') * [0, 1, 1], up)
    gp = np.array(json.loads((P / 'scripts/parts.json').read_text())['goatee']['p']) / 100; gq = [gp[1] * .7 + gp[0] * .3, gp[2] * .8 + gp[3] * .2, gp[4]]
    for i in range(3): add(f'B_Goatee{i + 1}', 'B_Jaw' if i == 0 else f'B_Goatee{i}', gq[i], bone((gp[5] if i == 2 else gq[i + 1]) - gq[i], Y))
    ax, s = tail_axis(); ts = tail_s(s[-1]); tp = [np.array([np.interp(x, s, ax[:, k]) for k in range(3)]) for x in ts]
    for i in range(NT): add(f'B_Tail{i + 1}', 'B_Pelvis' if i == 0 else f'B_Tail{i}', tp[i], bone(tp[i + 1] - tp[i], Y + Z))
    add(f'B_Tail{NT + 1}', f'B_Tail{NT}', tp[NT], bone(ax[-1] - ax[-8], Y + Z))
    for s_, k in (('L', 1), ('R', -1)):
        m = '.' + s_; q = f'B_{s_}_'; D = f'Bip01 {s_} '
        add(q + 'Clavicle', 'B_Spine2', j('clavicle' + m), bone(j('upperarm01' + m) - j('clavicle' + m), Y), D + 'Clavicle'); add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), limb(j('lowerarm01' + m) - j('upperarm01' + m), X), D + 'UpperArm'); add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), JT[-1][3])
        add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), limb(j('wrist' + m) - j('lowerarm01' + m), X), D + 'Forearm'); add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, JT[-1][3])
        K = [j(f'finger{f}-1' + m) for f in range(2, 6)]; F = un(np.mean(K, 0) - j('wrist' + m)); T = K[0] - K[3]; T = un(T - F * (T @ F)); y = T * -k; add(q + 'Hand', q + 'Forearm', j('wrist' + m), np.c_[-F, y, np.cross(-F, y)], D + 'Hand')      # z out of the palm
        for f in range(1, 6):
            a, b = f'finger{f}-1' + m, f'finger{f}-2' + m; tip = J[f'finger{f}-3' + m][1]; pn = np.cross(F, T); pn = pn if pn @ (J['finger1-3' + m][1] - j('wrist' + m)) > 0 else -pn
            for i, (p0, p1) in enumerate(((j(a), j(b)), (j(b), j(f'finger{f}-3' + m)), (j(f'finger{f}-3' + m), tip))): h = np.cross(p1 - p0, pn) if f > 1 else np.cross(p1 - p0, pn + F * .3); add(q + f'Finger{f}{i + 1}', q + 'Hand' if i == 0 else q + f'Finger{f}{i}', p0, limb(p1 - p0, un(h)))      # a positive turn about y closes the finger
        ank = lambda m: j('foot' + m) * [1, 1, 0] + Z * .088 - [0, -.004, 0]      # hinge low in the heel: the raised heel keeps one line with the shin
        hip = j('upperleg01' + m) * [1, 1, 0] + [k * .004, -.004, 0] + Z * (j('upperleg01' + m)[2] - .035); add(q + 'Thigh', 'B_Pelvis', hip, limb(j('lowerleg01' + m) - hip, -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(ank(m) - j('lowerleg01' + m), -X), D + 'Calf')
        import foot; a, R = foot.frame({'foot.L': j('foot.L')}); fw = R[0] * [k, 1, 1]; an = a * [k, 1, 1]; add(q + 'Foot', q + 'Calf', ank(m), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', an + fw * .122 + [0, 0, .038], np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
    return J, JT
