"""Limb table of the final mesh against the native bitmap: heights and thicknesses in Standing frame 0 and at full draw (Attack frame 25), measured like the sprite: the picture of the parts across the axis.
-> review/stopA/limb_table.txt. model_table.py"""
import json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; T = json.load(open(P / 'work/targets.json')); PX = T['px']; g = np.load(P / 'work/final.npz'); NM = [str(x) for x in g['names']]; IX = {n: i for i, n in enumerate(NM)}; PN = [str(x) for x in g['parts']]; V, F, W = g['v'], g['f'], g['w']; c = np.sqrt(.5)
U = {0: (1, 0), 1: (c, c), 2: (0, 1), 3: (-c, c), 4: (-1, 0)}
def pose(clip, f):
    d = np.load(P / f'work/fin_{clip}.npz'); R, p = d['R'][f], d['p'][f]; M = np.einsum('jab,jcb->jac', R, g['R']); return (np.einsum('vj,jva->va', W, np.einsum('jab,jvb->jva', M, V[None] - g['pos'][:, None]) + p[:, None]) * [1, -1, 1] / PX, p * [1, -1, 1] / PX)
PO = {'sa': pose('Standing', 0), 'af': pose('Attack', 25)}
def tri(names): k = [i for i, n in enumerate(PN) if any(n.startswith(q) for q in names.split())]; return F[np.isin(g['part'], k)]
def view(q, v): return np.stack([q[:, 0] * U[v][0] + q[:, 1] * U[v][1], q[:, 2]], 1)
def width(pic, names, at, ang, band=1.):
    """extent of the parts across the axis (ang degrees from upright, leaning right at the top) inside a band around the point `at` (px in the view)"""
    v = view(PO[pic[:2]][0], int(pic[2])); t = np.radians(ang); al, ac = np.array([np.sin(t), np.cos(t)]), np.array([np.cos(t), -np.sin(t)]); f = tri(names); a = (v[f] - at) @ al; b = (v[f] - at) @ ac; out = []
    for q in (-band, 0, band):
        for i in range(3):
            j = (i + 1) % 3; s = (a[:, i] - q) * (a[:, j] - q) < 0; u = (q - a[s, i]) / (a[s, j] - a[s, i]); out.append(b[s, i] + u * (b[s, j] - b[s, i]))
    out = np.concatenate(out); return out.max() - out.min()
def jt(pic, a, b, u): p = PO[pic[:2]][1]; q = view(p[[IX[a], IX[b]]], int(pic[2])); d = q[0] - q[1]; d = d if d[1] > 0 else -d; return q[0] + (q[1] - q[0]) * u, np.degrees(np.arctan2(d[0], d[1]))
def seg(pic, names, a, b, u, ang=None): q, t = jt(pic, a, b, u); return width(pic, names, q, t if ang is None else ang)
def flat(pic, names, h, band=.5): return width(pic, names, np.array([0, h]), 0, band)
def ext(pic, names, ax=0): v = view(PO[pic[:2]][0], int(pic[2]))[np.unique(tri(names))]; return np.ptp(v[:, ax])
L, RR = 'B_L_', 'B_R_'; TB = 'Bone.tibia.L Bone.fibula.L'
M = {'skull, cheekbones': flat('sa0', 'Skull', 184), 'hood at the eyes': flat('sa0', 'Mail.coif', 187), 'hood at the chin': flat('sa0', 'Mail.coif', 172), 'hood depth at the eyes': flat('sa2', 'Mail.coif Skull', 187), 'collar and coat at 158': flat('sa4', 'Mail.coif Coat Bone.humerus', 158),
 'coat at the breast, 142': flat('sa0', 'Coat', 142), 'coat depth at 142': flat('sa2', 'Coat', 131), 'belt': flat('sa0', 'Belt.band', 119), 'belt from behind': flat('sa4', 'Belt.band', 119), 'hem of the coat, 95': flat('sa4', 'Coat', 96),
 'L upper arm bone, middle': seg('sa0', 'Bone.humerus.L', L + 'UpperArm', L + 'Forearm', .55), 'L upper arm bone, back view': seg('sa4', 'Bone.humerus.L', L + 'UpperArm', L + 'Forearm', .55), 'R upper arm bone': seg('sa4', 'Bone.humerus.R', RR + 'UpperArm', RR + 'Forearm', .3),
 'L forearm bones, both': seg('af2', 'Bone.ulna.L Bone.radius.L', L + 'Forearm', L + 'Hand', .5), 'L elbow': seg('af2', 'Bone.ulna.L Bone.radius.L Bone.humerus.L Sinew.elbow', L + 'Forearm', L + 'Hand', .02), 'R glove, upper edge': seg('sa4', 'Glove.arm', RR + 'UpperArm', RR + 'Forearm', .78),
 'R glove, forearm': seg('sa4', 'Glove.arm', RR + 'Forearm', RR + 'Hand', .5), 'R glove, wrist': seg('sa4', 'Glove', RR + 'Forearm', RR + 'Hand', .97), 'R fist, width': ext('sa0', 'Glove.hand Glove.finger'), 'R thigh, upper band': flat('sa1', 'Breeches.R Band', 80), 'R thigh between bands': flat('sa0', 'Breeches.R', 72),
 'L breeches, middle': seg('sa1', 'Breeches.L', L + 'Thigh', L + 'Calf', .55), 'L breeches, hem': seg('sa1', 'Breeches.L', L + 'Thigh', L + 'Calf', .9), 'R boot, cuff': ext('sa0', 'Boot.shaft'), 'R boot, below the cuff': flat('sa0', 'Boot.shaft', 46), 'R boot, calf': flat('sa4', 'Boot.shaft', 38),
 'R boot, calf from the side': seg('sa2', 'Boot.shaft', RR + 'Calf', RR + 'Foot', .35), 'R boot, ankle': flat('sa0', 'Boot.shaft', 19), 'R shoe, length': ext('sa2', 'Shoe.R'), 'L shin, below the knee': flat('sa0', TB, 48), 'L shin bones, middle': flat('sa0', TB, 35), 'L shin bones, side': seg('sa2', TB, L + 'Calf', L + 'Foot', .5),
 'L ankle': flat('sa0', TB + ' Bone.tarsus Sinew.ankle', 15), 'L foot, length': ext('sa2', 'Bone.tarsus Bone.instep Bone.toe')}
out = ['Thickness across the axis (mm)           sprite   model   difference   (1 px of the sprite = 8.5 mm)']; bad = 0
for n, p, w in T['thick']:
    if n in M: a, b = w * PX * 1000, M[n] * PX * 1000; k = abs(b / a - 1) > .10; far = k and abs(b - a) > 8.6; bad += far; out.append(f'  {n:30s}{p}  {a:6.0f}  {b:6.0f}   {b / a * 100 - 100:+5.0f} %   {"OVER" if far else "within one pixel" if k else ""}')
q = PO['sa'][1]; v = PO['sa'][0]; top = v[np.unique(tri('Mail.coif'))][:, 2].max(); chin = v[np.unique(tri('Jaw'))][:, 2].min(); H = {'L_Ankle': 'B_L_Foot', 'L_Knee': 'B_L_Calf', 'R_Knee': 'B_R_Calf', 'L_Hip': 'B_L_Thigh', 'R_Wrist': 'B_R_Hand', 'L_Wrist': 'B_L_Hand', 'R_Elbow': 'B_R_Forearm', 'L_Elbow': 'B_L_Forearm', 'R_Shoulder': 'B_R_UpperArm'}
fin = v[np.unique(tri('Glove.finger'))][:, 2].min(); S = T['joints']['sa']; h = {k: q[IX[j]][2] for k, j in H.items()} | {'Chin': chin, 'BowTop': v[np.unique(tri('Bow.Wheel'))][:, 2].max()}
out += ['', f'Heights in the stand, share of the hood top (sprite 199.5 px, model {top:.1f} px)          sprite   model   difference']
for k, x in h.items(): a, b = S[k][2] / 199.5 * 100, x / top * 100; k_ = abs(a - b) > 1.5; bad += k_; out.append(f'  {k:12s}{a:6.1f} %  {b:6.1f} %  {b - a:+5.1f}  {"OVER" if k_ else ""}')
out.append(f'  lowest finger of the right glove, model {fin / top * 100:.1f} % (sprite: fist ends at {(256 - 166) / 199.5 * 100:.1f} %)'); out.append(f'{bad} over the limit')
(P / 'review/stopA/limb_table.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
