"""The skeleton with the sprite's bone lengths and a stand-in body of simple pieces, plus the finished bow (bow.py), all skinned -> work/rig.npz (v, f, m, mats, w, names, parent, pos, R).
Blender axes: he looks to -y, his left is +x. Limb joints: x points back along the bone, y is the hinge (+ closes). Trunk, head, feet and bow keep plain axes. The rest pose carries the bow in front of his left hand."""
import numpy as np
from bow import P, JN as BJ, JP as BP, PAR as BPAR, loft
HIP, SH, UA, FA, TH, CA = .085, .172, .275, .264, .432, .447; ANK = .112; H0 = ANK + TH + CA; S0 = H0 + .530      # metres; limb_table.txt
NAMES, PARENT, POS, AX = [], [], [], []
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def joint(n, p, pos, d=None, hinge=None):
    NAMES.append(n); PARENT.append(NAMES.index(p) if p else -1); POS.append(np.array(pos, float))
    if d is None: AX.append(np.eye(3)); return
    x = -unit(d); y = np.array(hinge, float); y = unit(y - (y @ x) * x); AX.append(np.stack([x, y, np.cross(x, y)], 1))
joint('B_Pelvis', None, (0, .01, H0 + .035)); joint('B_Spine', 'B_Pelvis', (0, .015, H0 + .13)); joint('B_Spine1', 'B_Spine', (0, .025, H0 + .26)); joint('B_Spine2', 'B_Spine1', (0, .03, H0 + .39)); joint('B_Neck', 'B_Spine2', (0, .025, S0 + .035)); joint('B_Head', 'B_Neck', (0, .005, S0 + .105)); joint('Jaw', 'B_Head', (0, -.025, S0 + .135))
for s, k in (('L', 1), ('R', -1)):
    a = unit([.62 * k, 0, -.785]); f = unit([.55 * k, -.16, -.82]); sh = np.array([SH * k, .02, S0]); el = sh + a * UA; wr = el + f * FA; hz = np.array([0, k, 0]) if 0 else np.array([k * .785, 0, .62]); hinge = np.cross(f, [0, -1, 0]) * 1
    hinge = unit(np.cross(a, [0, -1, 0]))                  # + about y brings the forearm forwards
    joint(f'B_{s}_Clavicle', 'B_Spine2', (.03 * k, .015, S0 + .005), (k, 0, 0), (0, 0, -k)); joint(f'B_{s}_UpperArm', f'B_{s}_Clavicle', sh, a, hinge); joint(f'B_{s}_Forearm', f'B_{s}_UpperArm', el, f, hinge); joint(f'B_{s}_Hand', f'B_{s}_Forearm', wr, f, hinge)
    palm = unit([-k * .785, 0, -.62]); thumb = -palm if s == 'L' else palm; cx = -f; cz = AX[-1][:, 2]; cy = np.cross(cz, cx); fj = wr + f * .088; joint(f'B_{s}_Finger1', f'B_{s}_Hand', fj, f, AX[-1][:, 1]); AX[-1] = AX[NAMES.index(f'B_{s}_Hand')]; joint(f'B_{s}_Finger11', f'B_{s}_Finger1', fj + f * .046, f, hinge); AX[-1] = AX[NAMES.index(f'B_{s}_Hand')]
    joint(f'B_{s}_Thigh', 'B_Pelvis', (HIP * k, 0, H0), (0, 0, -1), (-1, 0, 0)); joint(f'B_{s}_Calf', f'B_{s}_Thigh', (HIP * k, -.004, H0 - TH), (0, .008, -1), (1, 0, 0)); joint(f'B_{s}_Foot', f'B_{s}_Calf', (HIP * k, .006, ANK)); joint(f'B_{s}_Toe0', f'B_{s}_Foot', (HIP * k, -.125, .03))
NB = len(NAMES); hl = NAMES.index('B_L_Hand'); GRIP = .078; gp = POS[hl] - AX[hl][:, 0] * GRIP; ORG = gp + [0, 0, 0]
for n, p, b in zip(BJ, BPAR, BP): NAMES.append(n); PARENT.append(hl if p < 0 else NB + p); POS.append(ORG + b); AX.append(np.eye(3))
POS, AX, PARENT = np.array(POS), np.array(AX), np.array(PARENT); IX = {n: i for i, n in enumerate(NAMES)}
if __name__ == '__main__':
    B = dict(np.load(P / 'work/bow.npz')); mats = [str(x) for x in B['mats']] + ['bone', 'mail', 'coat', 'belt', 'cloth', 'glove', 'hole']; V, F, M, W, PC, PN = [], [], [], [], [], []
    def add(v, f, m, w, nm=None):
        v, f = np.asarray(v, float), np.asarray(f, int); t = v[f]; f = f[:, ::-1] if np.einsum('ij,ij->i', t[:, 0] - v.mean(0), np.cross(t[:, 1] - v.mean(0), t[:, 2] - v.mean(0))).sum() < 0 else f; b = sum(map(len, V)); X = np.zeros((len(v), len(NAMES)))
        if isinstance(w, str): X[:, IX[w]] = 1
        else:
            for k, x in w.items(): X[:, IX[k]] = x
        V.append(v); F.append(f + b); M.append(np.full(len(f), mats.index(m))); W.append(X); PC.append(np.full(len(v), len(PN))); PN.append(f'{m}:{w}')
    def limb(a, b, prof, m, j, up=(0, -1, 0), n=10):       # prof: (share of the way, width, depth)
        a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); y = np.array(up, float); y = unit(y - (y @ d) * d); x = np.cross(y, d); th = (np.arange(n) + .5) * 2 * np.pi / n; v, f, _ = loft([a + (b - a) * q + np.outer(np.cos(th) * wd / 2, x) + np.outer(np.sin(th) * dp / 2, y) for q, wd, dp in prof]); add(v, f, m, j)
    p = lambda n: POS[IX[n]]
    limb([0, .02, H0 - .16], [0, .02, H0 + .17], [(0, .40, .27), (.4, .36, .25), (1, .31, .22)], 'coat', 'B_Pelvis'); limb([0, .02, H0 + .165], [0, .02, H0 + .225], [(0, .325, .235), (1, .325, .235)], 'belt', 'B_Spine'); limb([0, .02, H0 + .22], [0, .03, H0 + .40], [(0, .31, .22), (1, .32, .235)], 'coat', 'B_Spine1'); limb([0, .03, H0 + .40], [0, .03, S0 + .03], [(0, .32, .235), (.55, .33, .24), (1, .24, .20)], 'coat', 'B_Spine2')
    limb([0, .03, S0 - .06], [0, .03, S0 + .09], [(0, .37, .25), (.5, .32, .24), (1, .21, .22)], 'mail', 'B_Spine2'); h = p('B_Head'); limb([0, .03, S0 + .06], [0, .035, S0 + .322], [(0, .225, .22), (.4, .205, .24), (.75, .19, .245), (.93, .14, .19), (1, .05, .08)], 'mail', 'B_Head'); limb([0, .13, S0 + .30], [0, .185, S0 + .20], [(0, .10, .05), (1, .13, .03)], 'mail', 'B_Head')
    limb([0, -.055, S0 + .09], [0, -.065, S0 + .27], [(0, .075, .10), (.3, .095, .12), (.6, .125, .12), (1, .12, .09)], 'bone', 'B_Head')
    for k in (-1, 1): limb([.027 * k, -.115, S0 + .20], [.027 * k, -.130, S0 + .20], [(0, .036, .034), (1, .034, .032)], 'hole', 'B_Head', up=(0, 0, 1), n=6)
    limb([0, -.112, S0 + .125], [0, -.122, S0 + .125], [(0, .075, .007), (1, .075, .007)], 'hole', 'B_Head', up=(0, 0, 1), n=6)
    for s, k in (('L', 1), ('R', -1)):
        sh, el, wr = p(f'B_{s}_UpperArm'), p(f'B_{s}_Forearm'), p(f'B_{s}_Hand'); d = unit(wr - el); e = wr + d * .09; hd = f'B_{s}_Hand'; limb(sh, el, [(0, .045, .045), (.12, .028, .028), (.85, .028, .028), (1, .045, .035)], 'bone', f'B_{s}_UpperArm')
        if s == 'L':
            for o in (-.013, .013): limb(el + [0, o, 0], wr + [0, o, 0], [(0, .024, .024), (.5, .015, .015), (1, .022, .022)], 'bone', f'B_{s}_Forearm')
        else: limb(el + (sh - el) * .22, el, [(0, .078, .078), (1, .080, .080)], 'glove', f'B_{s}_UpperArm'); limb(el, wr, [(0, .082, .082), (.4, .078, .078), (1, .062, .062)], 'glove', f'B_{s}_Forearm')
        m = 'bone' if s == 'L' else 'glove'; hz = AX[IX[hd]][:, 1]; limb(wr, e, [(0, .05, .036), (.5, .078, .040), (1, .080, .034)], m, hd, up=hz, n=8); f1, f2 = f'B_{s}_Finger1', f'B_{s}_Finger11'; limb(p(f1), p(f2), [(0, .078, .028), (1, .072, .024)], m, f1, up=hz, n=8); limb(p(f2), p(f2) + d * .042, [(0, .070, .024), (1, .056, .016)], m, f2, up=hz, n=8); th = AX[IX[hd]][:, 2]; limb(wr + d * .035 + th * .030, wr + d * .075 + th * .062 + hz * (.012 if s == 'L' else -.012), [(0, .030, .030), (1, .020, .020)], m, hd, up=hz, n=6)
        hp, kn, an = p(f'B_{s}_Thigh'), p(f'B_{s}_Calf'), p(f'B_{s}_Foot'); limb(hp + [0, 0, .05], kn + [0, 0, -.02], [(0, .17, .19), (.5, .155, .165), (1, .13, .135)], 'cloth', f'B_{s}_Thigh')
        if s == 'L':
            limb(kn, an, [(0, .06, .07), (.15, .045, .05), (.85, .035, .04), (1, .06, .06)], 'bone', f'B_{s}_Calf'); limb(an + [0, .03, -.06], an + [0, -.13, -.095], [(0, .05, .09), (.4, .06, .07), (1, .08, .028)], 'bone', f'B_{s}_Foot', up=(0, 0, 1)); limb(an + [0, -.125, -.097], an + [0, -.20, -.10], [(0, .08, .026), (1, .06, .018)], 'bone', f'B_{s}_Toe0', up=(0, 0, 1))
        else:
            for q in (.35, .62): limb(hp + (kn - hp) * q, hp + (kn - hp) * (q + .07), [(0, .168, .172), (1, .165, .17)], 'steel', f'B_{s}_Thigh')
            limb(kn + [0, 0, .035], an, [(0, .205, .16), (.05, .13, .135), (.45, .125, .13), (.9, .085, .09), (1, .09, .095)], 'glove', f'B_{s}_Calf'); limb(an + [0, .055, -.055], an + [0, -.13, -.068], [(0, .075, .10), (.4, .095, .10), (1, .105, .07)], 'glove', f'B_{s}_Foot', up=(0, 0, 1)); limb(an + [0, -.125, -.069], an + [0, -.20, -.085], [(0, .10, .07), (1, .06, .04)], 'glove', f'B_{s}_Toe0', up=(0, 0, 1))
    b = sum(map(len, V)); X = np.zeros((len(B['v']), len(NAMES))); X[:, NB:] = B['w']; V.append(B['v'] + ORG); F.append(B['f'] + b); M.append(B['m']); W.append(X); PC.append(np.full(len(B['v']), -1))
    np.savez(P / 'work/rig.npz', v=np.concatenate(V), f=np.concatenate(F), m=np.concatenate(M), mats=mats, w=np.concatenate(W), names=NAMES, parent=PARENT, pos=POS, R=AX, clip=B['clip'], piece=np.concatenate(PC), pieces=PN, bowpart=B['part']); print(len(NAMES), 'joints; hips', H0, 'shoulders', S0, 'hood', S0 + .322, sum(map(len, F)), 'triangles')
