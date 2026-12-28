"""Head turned as the game does it (ActorModelAim: neck and head share the turn; 35 deg to the side, 20 deg up and down), all four corners in Standing, Walk, Attack and Fidget -> work/look/fin_Look.npz (16 poses, 4 clips x corners
right-up, right-down, left-up, left-down) and distances of skull and hood from hands, bow, string and arrow -> review/stopA/gates/look.txt. GLB: FIN=work/look glb_grey.py work/look.glb"""
import sys
sys.argv = sys.argv[:1]
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/final.npz'); NM = [str(x) for x in g['names']]; IX = {n: i for i, n in enumerate(NM)}; PAR = g['parent']; V, F, W, BR, B = g['v'], g['f'], g['w'], g['R'], g['pos']; PN = np.array([str(x) for x in g['parts']])[g['part']]
kids = lambda r: [j for j in range(len(NM)) if any(k == r for k in chain(j))]
def chain(j):
    o = [j]
    while PAR[o[-1]] >= 0: o.append(PAR[o[-1]])
    return o
def skin(R, p): return np.einsum('vj,jva->va', W, np.einsum('jab,jvb->jva', np.einsum('jab,jcb->jac', R, BR), V[None] - B[:, None]) + p[:, None])
def pts(names, v): f = F[np.array([n.startswith(names) for n in PN])]; a = v[f]; return np.concatenate([a.reshape(-1, 3), a.mean(1), (a[:, 0] + a[:, 1]) / 2, (a[:, 1] + a[:, 2]) / 2, (a[:, 2] + a[:, 0]) / 2])
RR, PP, SS, out = [], [], [], ['Nearest distance in mm, head at rest and at the corners (side 35 deg, up or down 20 deg)', f'{"":22s}{"":12s}' + ''.join(f'{x:>12s}' for x in ('hand R', 'arm L', 'bow', 'string', 'arrow'))]
for clip, f in (('Standing', 0), ('Walk', 5), ('Attack', 25), ('Fidget', 40)):
    d = np.load(P / f'work/fin_{clip}.npz')
    for nm, yaw, pit in (('rest', 0, 0), ('his right, up', -35, -20), ('his right, down', -35, 20), ('his left, up', 35, -20), ('his left, down', 35, 20)):
        R, p = d['R'][f].copy(), d['p'][f].copy()
        for b in ('B_Neck', 'B_Head'):
            i = IX[b]; T = (Ro.from_rotvec([0, 0, np.radians(yaw / 2)]) * Ro.from_rotvec([np.radians(pit / 2), 0, 0])).as_matrix(); o = p[i].copy()
            for j in kids(i): R[j] = T @ R[j]; p[j] = o + T @ (p[j] - o)
        v = skin(R, p); H = cKDTree(pts(('Skull', 'Jaw', 'Mail.coif'), v)); row = [H.query(pts(k, v))[0].min() * 1000 for k in ('Glove.', ('Bone.humerus.L', 'Bone.ulna.L'), ('Bow.Riser', 'Bow.Limb', 'Bow.Plate', 'Bow.Claw', 'Bow.Wheel'), 'Bow.String', 'Bow.Arrow')]; row = [x if k < 4 or d['s'][f] > .5 else np.nan for k, x in enumerate(row)]
        jaw, mail = pts(('Jaw',), v), cKDTree(pts(('Mail.coif',), v)); out.append(f'{clip + " " + str(f):12s}{nm:22s}' + ''.join(f'{x:12.0f}' for x in row) + f'   jaw to mail {mail.query(jaw)[0].min() * 1000:.0f}')
        if yaw: RR.append(R); PP.append(p); SS.append(d['s'][f])
(P / 'work/look').mkdir(exist_ok=True); np.savez(P / 'work/look/fin_Look.npz', R=np.array(RR), p=np.array(PP), s=np.array(SS)); (P / 'review/stopA/gates/look.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
