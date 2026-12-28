"""The fall in numbers, per frame of Death: hips height and drop, how far the seat, back, head, hands and heels are above the floor (mm), pitch of pelvis, chest and head. fall.py [clips=file]"""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); a = dict(x.split('=') for x in sys.argv[1:] if '=' in x); c = np.load(a.get('clips', P / 'work/clips.npz')); NM = [str(x) for x in g['names']]; PN = np.array([str(x) for x in g['parts']])[g['part']]; V, W, BR, Bp = g['v'], g['w'], g['R'], g['pos']; dom = np.array(NM)[W.argmax(1)]
sk = np.char.startswith(PN, 'Skirt'); st = np.char.startswith(PN, 'Staff'); GR = dict(seat=sk & (V[:, 2] > .62), hipbone=(dom == 'B_Pelvis') & ~sk & ~st, back=np.isin(dom, ['B_Spine', 'B_Spine1', 'B_L_Wing', 'B_R_Wing', 'B_L_Clavicle', 'B_R_Clavicle']) & ~st, head=np.isin(dom, ['B_Head', 'B_Jaw', 'B_Neck']) & ~st, handL=np.char.startswith(PN, 'Hand') & (V[:, 0] > 0), handR=np.char.startswith(PN, 'Hand') & (V[:, 0] < 0), feetL=np.isin(dom, ['B_L_Foot', 'B_L_Toe0']), feetR=np.isin(dom, ['B_R_Foot', 'B_R_Toe0']), staff=st)
GR = {k: i for k, i in GR.items() if i.any()}
R, p = c['Death|R'], c['Death|p']; M = np.einsum('njab,jcb->njac', R, BR); T = p - np.einsum('njab,jb->nja', M, Bp); L = {k: (np.einsum('vj,njab,vb->nva', W[i], M, V[i], optimize=True) + np.einsum('vj,nja->nva', W[i], T, optimize=True))[..., 2].min(1) * 1000 for k, i in GR.items()}
j = NM.index('B_Pelvis'); z = p[:, j, 2] * 1000; pit = lambda n: np.degrees(np.arctan2(M[:, NM.index(n)][:, 1, 2], M[:, NM.index(n)][:, 2, 2]))
print('  f  hips  drop | ' + ' '.join(f'{k:>7s}' for k in GR) + ' | pitch pelvis chest head')
for f in range(len(R)): print(f'{f:3d} {z[f]:5.0f} {(z[f - 1] - z[f]) if f else 0:5.0f} | ' + ' '.join(f'{L[k][f]:7.0f}' for k in GR) + f' | {pit("B_Pelvis")[f]:5.0f} {pit("B_Spine1")[f]:5.0f} {pit("B_Head")[f]:5.0f}')
