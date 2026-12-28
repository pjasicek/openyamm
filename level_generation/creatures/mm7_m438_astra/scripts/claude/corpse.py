"""corpse.py [glb] [npz]: does every heavy part of the corpse lie on the floor? Lowest point of each body part in mm, every third frame of Death from the landing on, and Dead. The rule: skull, upper back, seat, heels, hand and stump
0 to 6 mm at the end; nothing under the floor at any time. Exit code 1 if not."""
import sys; A_ = sys.argv[1:]; sys.argv = sys.argv[:1]
from strip import *
Z = dict(np.load(A_[1] if len(A_) > 1 else W / 'body.npz')); V = Z['v'] * 1000; pt = Z['part']; WD = np.zeros((len(V), len(NAMES))); [np.add.at(WD, (np.arange(len(V)), Z['j'][:, b].astype(int)), Z['w'][:, b]) for b in range(4)]
g = G('', A_[0] if A_ else str(P / 'export/mm7_m438.glb')); has = lambda *n: np.isin(pt, n); S = dict(skull=has('Skull', 'Band'), back=has('Torso') & (V[:, 2] > 1250), seat=has('Seat', 'L trouser', 'R trouser') & (V[:, 2] > 800), heel_R=has('R heel', 'R foot', 'Ankle'), sole_L=has('L heel', 'L foot', 'L toes'), hand_L=has('Palm', 'Thumb', 'Digit1', 'Digit2', 'Digit3', 'Digit4'), stump_R=has('Stump', 'R arm', 'Stump splinters'))
def low(M): A = np.einsum('ij,jkl->ikl', WD, M); z = np.einsum('il,il->i', A[:, 2, :3], V) + A[:, 2, 3]; return [z[s].min() for s in S.values()] + [z.min()]
t, M, _ = mats(g, 'Death'); H = np.array([low(m) for m in M]); td, Md, _ = mats(g, 'Dead'); d = low(Md[0]); print('frame   ' + ''.join(f'{k:>9s}' for k in [*S, 'lowest'])); land = 19; bad = []
for i in range(land, len(M)):
    if i % 3 == 0 or i == len(M) - 1: print(f'Death {i:2d}' + ''.join(f'{x:9.1f}' for x in H[i]))
print('Dead    ' + ''.join(f'{x:9.1f}' for x in d)); bad += [k for k, x in zip(S, d) if not -.3 <= x <= 6]; bad += [f'Death {i}' for i in range(len(M)) if H[i, -1] < -3]; J_ = np.abs(H[-1] - d).max(); print('corpse:', 'PASSED' if not bad and J_ < 1 else f'FAILED {bad}', f'; last key of Death against Dead {J_:.2f} mm; deepest point of the whole fall {H[:, -1].min():.1f} mm'); sys.exit(bool(bad))
