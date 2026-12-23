"""weights.py <glb> <mode lod0|lod1|own1|shadow> <out.npz>: per triangle of LOD0 the weight, lock and never-seen flags for qem.py, by part name. own1: for the installed LOD1 reduced itself: head, crown, hands, neck and gems do not move."""
import re, sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1]))
from glbio import *
mode, out = sys.argv[2], sys.argv[3]; w, lock, drop, name, free = [], [], [], [], []; hide = shell.inner(); tr = cKDTree(shell.CEN)
for p in M['Lich_LOD1' if mode in ('own1', 'shadow') else 'Lich']['primitives']:
    X_ = acc(p['attributes']['POSITION']); F = acc(p['indices']).reshape(-1, 3).astype(int); i = tr.query(X_[F].mean(1))[1]; n = shell.PN[i]; name.append(n); free.append(hide[i])
    face = np.array([x.startswith(('Skull', 'Jaw', 'Teeth', 'Eye', 'Arch', 'Gem', 'Crown', 'Tine')) for x in n]); hand = np.array([x.startswith('Hand') for x in n])
    if mode == 'lod0':
        face |= np.array([x.startswith(('Buckle', 'Disc', 'Belt', 'Sleeve', 'Neck', 'Niche', 'Sinew.jaw', 'Sinew.neck', 'Sinew.hand', 'Red', 'Lip', 'Rim', 'Hem', 'Inner', 'Rib')) for x in n]); q = np.ones(len(n))
        for part, v in (('Bracer', 3.), ('Bone', 2.), ('Sinew', 2.), ('Sole', 3.), ('Boot', 1.5), ('Wing', 2.), ('Cuff', 1.5)): q[np.array([x.startswith(part) for x in n]) & (q == 1)] = v
        w.append(np.where(face, 4., np.where(hand, 4., q)) * np.where(hide[i], .3, 1)); lock.append(hand | (face & ~(np.array([x == 'Skull' for x in n]) & (X_[F].mean(1)[:, 2] < 0)))); drop.append(np.zeros(len(F), bool))
    elif mode == 'shadow':                    # outline only: what lies inside counts little
        q = np.ones(len(n))
        for part, v in (('Hand', 4.), ('Tine', 4.), ('Bracer', 2.), ('Bone', 2.), ('Wing', 2.), ('Boot', 2.), ('Sole', 2.), ('Teeth', .1), ('Gem', .05), ('Eye', .05), ('Niche', .05), ('Rim', .3), ('Red', .05), ('Plug', .1), ('Inner', .1), ('Rib', .1), ('Buckle', .3), ('Disc', .1), ('Hem', .3)): q[np.array([x.startswith(part) for x in n]) & (q == 1)] = v
        w.append(q * np.where(hide[i], .1, 1)); lock.append(np.zeros(len(F), bool)); drop.append(np.zeros(len(F), bool))
    elif mode == 'own1':
        q = np.ones(len(n))
        for part, v in (('Bracer', 3.), ('Bone', 2.), ('Sinew', 2.), ('Boot', 2.), ('Sole', 3.), ('Wing', 3.), ('Cuff', 2.), ('Cuirass', 1.5)): q[np.array([x.startswith(part) for x in n]) & (q == 1)] = v
        w.append(q * np.where(hide[i], .2, 1)); lock.append(np.array([x.startswith(('Skull', 'Jaw', 'Teeth', 'Eye', 'Arch', 'Gem', 'Crown', 'Tine', 'Hand', 'Neck', 'Niche', 'Sinew.jaw', 'Sinew.neck', 'Sinew.hand', 'Red', 'Lip', 'Rim', 'Hem', 'Inner', 'Rib')) for x in n])); drop.append(np.zeros(len(F), bool))
    else:
        q = np.ones(len(n))                  # outline first: what a first run lost (quick.py --parts) weighs more
        for part, v in (('Hand', 8.), ('Bracer', 4.), ('Bone.patella', 4.), ('Bone', 2.), ('Sinew', 1.6), ('Boot', 2.), ('Sole', 3.), ('Wing', 2.), ('Cuff', 2.), ('Skull', 4.), ('Jaw', 4.), ('Teeth', 3.), ('Arch', 3.), ('Tine', 4.), ('Crown', 4.)):
            q[np.array([x.startswith(part) for x in n]) & (q == 1)] = v
        w.append(q * np.where(hide[i], .2, 1)); lock.append(np.array([x.startswith('Eye') for x in n])); drop.append(np.zeros(len(F), bool))
np.savez(out, free=np.concatenate(free), w=np.concatenate(w), lock=np.concatenate(lock), drop=np.concatenate(drop), name=np.concatenate(name).astype(str)); print(mode, 'locked', int(np.concatenate(lock).sum()), 'of', len(np.concatenate(w)))
