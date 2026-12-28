"""pole_scan.py <first:last>: how far the blade must miss its key direction (degrees) for elbow directions round the shoulder-to-hand line: 0 = up, 90 = out to his right, 180 = down. Same limits as clips.swing. Prints one row per frame."""
import sys; SPAN_ = sys.argv[1]; sys.argv = ['clips.py', 'Attack', 'out=work/tmp/scan.npz']
import contextlib, io
from pathlib import Path
with contextlib.redirect_stdout(io.StringIO()): exec(compile((Path(__file__).parent / 'clips.py').read_text().replace("L1 = (STAND['L'][0] + .012", "K_ = (R.copy(), root.copy()); L1 = (STAND['L'][0] + .012"), 'clips', 'exec'))
R, root = K_; p = fk(R, root); a, b = (int(x) for x in SPAN_.split(':')); q0 = BR[ix['B_R_Forearm']].T @ BR[SWD][:, 1]; r0 = math.atan2(q0[2], q0[1]); G = np.radians(np.arange(-95, 96, 2.)); BB = B * RM; an = np.arange(-40, 200, 20); o = p[:, ix['B_R_UpperArm']]; h = p[:, HR]; el = p[:, ix['B_R_Forearm']]; w = unit(h - o); up, ri = armframe(R, w)
print('frame  now |' + ''.join(f'{x:5d}' for x in an)); c = unit(el - o - ((el - o) * w).sum(1)[:, None] * w); now = np.degrees(np.arctan2((c * ri).sum(1), (c * up).sum(1)))
res = []
for x in an:
    Q = R.copy(); two(Q, p, 'R', 'arm', h, up * np.cos(np.radians(x)) + ri * np.sin(np.radians(x))); F = Q[:, ix['B_R_Forearm']]; pr = np.einsum('nij,gj->ngi', F, np.stack([0 * G, np.cos(G + r0), np.sin(G + r0)], 1)); s_ = np.einsum('ngi,ni->ng', pr, BB); c_ = (F[:, :, 0] * BB).sum(1); d = np.clip(np.arctan2(c_[:, None], s_) + TILT, -.72, .55) - TILT; dot = np.cos(d) * s_ + np.sin(d) * c_[:, None]; res.append((np.degrees(np.arccos(np.clip(dot.max(1), -1, 1))), np.degrees(G[dot.argmax(1)])))
for i in range(a, b): print(f'{i:3d} {now[i]:6.0f} |' + ''.join(f'{r[0][i]:5.0f}' for r in res) + ' | roll' + ''.join(f'{r[1][i]:5.0f}' for r in res))
