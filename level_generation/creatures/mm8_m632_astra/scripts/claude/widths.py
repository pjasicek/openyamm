"""Standing 0.30 s against the reviewer's cuts (px at 664 px from horn tip to sole): shoulder span with thorns, leg above the cuff, ankle, toe span, braid, upper arm in profile. widths.py"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from pose import *
from rast import view
nm = N[F[:, 0]]; v = skin_pose(pose('Standing', .3)); x = np.c_[v[:, 0], -v[:, 1], v[:, 2]]; top, low = x[:, 2].max(), x[np.isin(N, ['BootL', 'BootR']), 2].min(); s = (top - low) / 664
def mask(az, keep): f = F[keep][:, ::-1]; t = view(x, f, az=az, at=(0, 0, (top + low) / 2), size=664 * 1.2 * s, res=797, ss=1, buffers=True)[1]; return t >= 0
def row(m, y, side=0): q = np.flatnonzero(m[int(round(66.4 + y))]); q = q[q < 398] if side < 0 else q[q > 398] if side > 0 else q; return (q.max() - q.min() + 1) if len(q) else 0
isn = lambda *k: np.isin(nm, k); f = mask(0, isn('Bark', 'Spike')); c = np.flatnonzero(f.any(0)); print('shoulders with thorns', np.ptp(c) + 1, 'native 356 | shells alone', np.ptp(np.flatnonzero(mask(0, isn('Bark')).any(0))) + 1)
print('leg above the cuff right/left', row(mask(0, isn('LegR')), 510, -1), row(mask(0, isn('LegL')), 510, 1), 'native 84 80')
b = mask(0, isn('BootR', 'BootL')); print('ankle right/left', row(b, 596, -1), row(b, 596, 1), 'native 72 60 | toes', row(b, 656, -1), row(b, 656, 1), 'native 132 104')
p = mask(180, isn('Plait')); print('braid at 197 and 277', row(p, 197), row(p, 277), 'native 28-32, 24-28')
for S, az in (('R', -90), ('L', 90)):
    m = pose('Standing', .3); a0, b0 = m[f'B_{S}_UpperArm'][:3, 3], m[f'B_{S}_Forearm'][:3, 3]; d = unit(b0 - a0); q = V[N == 'Arm' + S]; z = v[N == 'Arm' + S] - a0; u = z @ d / norm(b0 - a0); k = np.abs(u - .6) < .09; e = np.cross(d, [1, 0, 0]); e /= norm(e); w = np.cross(d, e); print('upper arm', S, 'front/profile px %.0f %.0f' % (np.ptp(z[k] @ w) / s, np.ptp(z[k] @ e) / s), 'native 76 80')
