"""Motion gate on the real meshes, every frame of every clip: sword, hands, arms, hanging parts and legs against the rest of the body and the
floor; wrist angles; jumps; start and end pose. gate.py [clip ...]"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from geo import *
from scipy.spatial.transform import Rotation as Ro
c = np.load(P / 'work/clips.npz'); clips = [a for a in sys.argv[1:]] or sorted({k.split('|')[0] for k in c.files}); w = lambda *n: W[:, [ix[x] for x in n]].sum(1); starts = lambda *p: np.array([x.startswith(p) for x in PF]); fw = lambda a: a[T].min(1)
lowR = w(*[n for n in NM if n.startswith('B_R_') and any(k in n for k in ('Forearm', 'Hand', '_F1', '_F2', '_F3', '_F4', '_F5'))]); upR = w('B_R_UpperArm', 'B_R_UpperArmTwist', 'B_R_Clavicle'); lowL = w(*[n for n in NM if n.startswith('B_L_') and any(k in n for k in ('Forearm', 'Hand', '_F1', '_F2', '_F3', '_F4', '_F5'))]); upL = w('B_L_UpperArm', 'B_L_UpperArmTwist', 'B_L_Clavicle', 'Pauldron'); lg = {s: w(f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', f'B_{s}_Toe0') for s in 'LR'}; hR = w('B_R_Hand', *[n for n in NM if n.startswith('B_R_F') and n[5:].isdigit()])
hang = starts('Scabbard', 'Plume', 'Hair', 'Frog'); fine = np.maximum.reduce([lowR[T].max(1)]) < .02
G = {   # name: (moving faces, what they must not enter)
 'sword': (None, (lowR[T].max(1) < .02) & ~starts('Bracer.R', 'Bracer_')), 'sword/own arm': (None, starts('Bracer.R') | ((fw(lowR) > .9) & (hR[T].max(1) < .02) & (PF == 'Skin'))),
 'right hand+bracer': ((fw(lowR) > .97), (lowR[T].max(1) < .02) & (upR[T].max(1) < .25)), 'left hand+arm': ((fw(lowL) > .97), (lowL[T].max(1) < .02) & (upL[T].max(1) < .25)),
 'scabbard': (starts('Scabbard'), ~starts('Scabbard', 'Frog', 'Belt', 'Buckle')), 'plume': (starts('Plume'), ~starts('Plume', 'Knob')), 'hair': (starts('Hair'), starts('Pauldron') | ((PF == 'Skin') & (upR[T].min(1) > .5))),
 'left leg/right leg': ((fw(lg['L']) > .97), (fw(lg['R']) > .97)), 'greave/thigh': (starts('Greave'), (PF == 'Trousers') & ((lg['L'] + lg['R'])[T].min(1) > .5) & (w('B_L_Calf', 'B_R_Calf')[T].max(1) < .5)), 'lames+pauldron': (starts('Pauldron', 'Lame'), starts('Helmet', 'Cheek', 'Goatee', 'Hair') | ((PF == 'Skin') & (w('B_Head')[T].min(1) > .5)))}
q = np.einsum('ij,jk->ik', BR[ix['B_R_Forearm']].T, BR[ix['B_R_Hand']]); step = lambda M: np.degrees(np.arccos(np.clip((np.einsum('fab,fab->f', M[1:], M[:-1]) - 1) / 2, -1, 1))); S0 = c['Standing|R'][0]; bad = 0
for k in clips:
    R, p = c[k + '|R'], c[k + '|p']; B, S = skin(R, p); res = {}
    for f in range(len(R)):
        for n, (m, o) in G.items():
            X, F = (S[f], SF) if m is None else (B[f], T[m]); cnt, a, b = overlap(X, F, B[f], T[o])
            if cnt: vi = np.unique(F); d, j = sdist(X[vi], B[f], T[o], .04); d = np.where(j >= 0, d, 1); i = d.argmin(); res.setdefault(n, []).append((f, cnt, max(0, -d[i]) * 1000, sorted(set(PF[o][b]))))
        for n, z in (('floor: sword', S[f][:, 2].min()), ('floor: body', B[f][:, 2].min())):
            if z < -.006: res.setdefault(n, []).append((f, 0, -z * 1000, [str(PV[B[f][:, 2].argmin()])] if 'body' in n else []))
    hd = [hair_depth(b) * 1000 for b in B]
    if max(hd) > 5: res['hair in vest, rim or strap'] = [(f, 1, x, []) for f, x in enumerate(hd) if x > 5]
    rel = R[:, ix['B_R_Forearm']].transpose(0, 2, 1) @ R[:, ix['B_R_Hand']]; e = R[:, ix['B_R_Forearm']][:, :, 0]; bl = R[:, ix['Sword']][:, :, 1]; tip = np.degrees(np.arcsin(np.clip((bl * e).sum(1), -1, 1))); side = np.degrees(np.arcsin(np.clip(np.einsum('fi,fi->f', R[:, ix['B_R_Hand']][:, :, 2], e), -1, 1))); jump = {x: step(R[:, ix[x]]) for x in ('B_R_Hand', 'B_R_Forearm', 'B_R_UpperArm', 'B_Head', 'B_L_Hand', 'B_Spine1')} if len(R) > 1 else {}
    ends = [np.degrees(Ro.from_matrix(R[i, :39].transpose(0, 2, 1) @ S0[:39]).magnitude()).max() for i in (0, -1)]
    print(f'== {k} {len(R)}f | wrist tips blade {tip.min():.0f}..{tip.max():.0f}, sideways {np.abs(side).max():.0f} | fastest deg/frame ' + ' '.join(f'{n[2:]} {j.max():.0f}@{j.argmax()}' for n, j in jump.items()) + f' | start/end off the stand {ends[0]:.0f}/{ends[1]:.0f} deg')
    for n, L_ in res.items():
        x = max(L_, key=lambda z: z[2]); print(f'   {n}: {len(L_)} frames {L_[0][0]}..{L_[-1][0]}, worst f{x[0]} {x[2]:.0f} mm, {sorted(set(sum((z[3] for z in L_), [])))[:7]}')
